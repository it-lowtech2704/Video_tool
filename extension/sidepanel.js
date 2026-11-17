// ==============================================================================
// AI VIDEO CREATOR - SIDEPANEL CONTROLLER
// ==============================================================================

const API_BASE = "http://127.0.0.1:8000";

let state = {
  serverOnline: false,
  currentStep: 1,
  aspectRatio: "9:16",
  videoTitle: "Video Mới",
  scenes: [],
  activeTaskId: null,
  pollTimer: null,
  currentVideoUrl: null
};

// ==============================================================================
// KHỞI ĐỘNG & KIỂM TRA KẾT NỐI
// ==============================================================================

document.addEventListener("DOMContentLoaded", async () => {
  initUIEvents();
  await checkServerHealth();
  await checkPendingSelection();
});

// Lắng nghe tin nhắn từ background script khi người dùng bôi đen chữ
chrome.runtime.onMessage.addListener((message) => {
  if (message.action === "SELECTION_RECEIVED" && message.text) {
    const rawInput = document.getElementById("rawTextInput");
    if (rawInput) {
      rawInput.value = message.text;
      showToast("✨ Đã nạp đoạn văn bạn vừa bôi đen!");
      switchStep(1);
    }
  }
});

async function checkPendingSelection() {
  try {
    const data = await chrome.storage.local.get(["pendingSelection", "selectionTimestamp"]);
    if (data.pendingSelection) {
      // Nếu văn bản bôi đen trong vòng 10 phút gần đây
      const rawInput = document.getElementById("rawTextInput");
      if (rawInput && !rawInput.value) {
        rawInput.value = data.pendingSelection;
        showToast("✨ Đã nạp văn bản từ chuột phải!");
      }
      await chrome.storage.local.remove(["pendingSelection", "selectionTimestamp"]);
    }
  } catch (e) {
    console.warn("Storage check failed:", e);
  }
}

async function checkServerHealth() {
  const pill = document.getElementById("serverStatusPill");
  pill.className = "status-pill status-checking";
  pill.querySelector(".status-text").textContent = "Đang kết nối...";

  try {
    const res = await fetch(`${API_BASE}/api/health`, { method: "GET" });
    if (res.ok) {
      const data = await res.json();
      state.serverOnline = true;
      pill.className = "status-pill status-online";
      pill.querySelector(".status-text").textContent = "Local Server Sẵn Sàng";
      return true;
    }
  } catch (err) {
    // Không kết nối được
  }

  state.serverOnline = false;
  pill.className = "status-pill status-offline";
  pill.querySelector(".status-text").textContent = "Server Chưa Bật (Click thử lại)";
  return false;
}

// ==============================================================================
// GẮN SỰ KIỆN GIAO DIỆN (UI EVENTS)
// ==============================================================================

function initUIEvents() {
  // Click status pill để check lại
  document.getElementById("serverStatusPill").addEventListener("click", async () => {
    const ok = await checkServerHealth();
    if (!ok) {
      showToast("⚠️ Hãy chạy file CHAY_EXTENSION_SERVER.bat trên máy tính!", true);
    } else {
      showToast("✅ Kết nối máy tính thành công!");
    }
  });

  // Chọn tỉ lệ 9:16 hoặc 16:9
  const radioCards = document.querySelectorAll(".radio-card");
  radioCards.forEach(card => {
    card.addEventListener("click", () => {
      radioCards.forEach(c => c.classList.remove("active"));
      card.classList.add("active");
      const input = card.querySelector('input[type="radio"]');
      input.checked = true;
      state.aspectRatio = input.value;
    });
  });

  // Nút lấy nhanh nội dung trang web hiện tại
  document.getElementById("btnGrabCurrentPage").addEventListener("click", async () => {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (!tab || !tab.id) {
        showToast("Không tìm thấy tab hiện tại.", true);
        return;
      }

      // Thử lấy title và url trước
      let pageText = `Chủ đề: ${tab.title || "Trang web"}\nNguồn: ${tab.url || ""}`;
      
      // Thử inject script để lấy văn bản nổi bật nếu được cấp quyền
      try {
        const results = await chrome.scripting.executeScript({
          target: { tabId: tab.id },
          func: () => {
            const sel = window.getSelection().toString();
            if (sel && sel.trim().length > 10) return sel.trim();
            const h1 = document.querySelector("h1")?.innerText || "";
            const mainP = Array.from(document.querySelectorAll("article p, main p, p"))
              .slice(0, 4)
              .map(p => p.innerText.trim())
              .filter(t => t.length > 20)
              .join("\n");
            return `${h1}\n${mainP}`.trim();
          }
        });
        if (results && results[0] && results[0].result) {
          pageText = results[0].result;
        }
      } catch (scriptErr) {
        // Bỏ qua lỗi hạn chế quyền với các trang chrome://
      }

      document.getElementById("rawTextInput").value = pageText;
      showToast("📄 Đã trích xuất nội dung từ trang web!");
    } catch (e) {
      showToast("Không thể đọc tab: " + e.message, true);
    }
  });

  // Nút phân tích & lên kịch bản (Step 1 -> Step 2)
  document.getElementById("btnPlanScript").addEventListener("click", handlePlanScript);

  // Nút quay lại từ Step 2 về Step 1
  document.getElementById("btnBackToStep1").addEventListener("click", () => switchStep(1));

  // Nút thêm phân cảnh thủ công
  document.getElementById("btnAddScene").addEventListener("click", handleAddEmptyScene);

  // Nút bắt đầu dựng video (Step 2 -> Step 3)
  document.getElementById("btnStartRender").addEventListener("click", handleStartRender);

  // Nút mở thư mục chứa video
  document.getElementById("btnOpenFolder").addEventListener("click", async () => {
    try {
      await fetch(`${API_BASE}/api/open-folder`, { method: "POST" });
      showToast("📂 Đã mở thư mục output trên máy tính!");
    } catch (e) {
      showToast("Lỗi mở thư mục: " + e.message, true);
    }
  });

  // Nút tạo video khác (Reset)
  document.getElementById("btnResetAll").addEventListener("click", () => {
    clearInterval(state.pollTimer);
    state.activeTaskId = null;
    document.getElementById("renderProgressCard").classList.remove("hidden");
    document.getElementById("renderResultCard").classList.add("hidden");
    const video = document.getElementById("videoPlayer");
    video.pause();
    video.src = "";
    switchStep(1);
  });
}

// ==============================================================================
// CHUYỂN BƯỚC (STEPPING LOGIC)
// ==============================================================================

function switchStep(stepNum) {
  state.currentStep = stepNum;

  // Cập nhật Stepper nav
  document.querySelectorAll(".step-item").forEach(item => {
    const step = parseInt(item.getAttribute("data-step"), 10);
    if (step <= stepNum) {
      item.classList.add("active");
    } else {
      item.classList.remove("active");
    }
  });

  // Cập nhật Views
  document.querySelectorAll(".step-view").forEach(v => v.classList.remove("active"));
  const activeView = document.getElementById(`step${stepNum}View`);
  if (activeView) activeView.classList.add("active");

  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ==============================================================================
// BƯỚC 1: GỌI GEMINI LÊN KỊCH BẢN
// ==============================================================================

async function handlePlanScript() {
  const rawText = document.getElementById("rawTextInput").value.trim();
  if (!rawText) {
    showToast("⚠️ Vui lòng nhập nội dung hoặc bôi đen văn bản trước!", true);
    return;
  }

  if (!state.serverOnline) {
    const isReady = await checkServerHealth();
    if (!isReady) {
      showToast("❌ Server chưa bật. Hãy chạy CHAY_EXTENSION_SERVER.bat!", true);
      return;
    }
  }

  const btn = document.getElementById("btnPlanScript");
  const originalHtml = btn.innerHTML;
  btn.innerHTML = `<span class="video-render-spinner" style="width:16px;height:16px;border-width:2px;display:inline-block;vertical-align:middle;"></span> Đang viết kịch bản...`;
  btn.disabled = true;

  const style = document.getElementById("styleSelect").value;
  const voice = document.getElementById("voiceSelect").value;
  const lang = voice.startsWith("vi") ? "vi" : "en";
  const gender = voice.includes("NamMinh") || voice.includes("Christopher") ? "male" : "female";

  try {
    const res = await fetch(`${API_BASE}/api/plan-script`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        raw_text: rawText,
        aspect_ratio: state.aspectRatio,
        style: style,
        language: lang,
        voice_gender: gender
      })
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || "Không thể tạo kịch bản từ server");
    }

    const data = await res.json();
    state.videoTitle = data.title || "Video Mới";
    state.scenes = data.scenes || [];

    // Render kịch bản sang Step 2
    renderReviewScenes();
    switchStep(2);
    showToast("🎉 Kịch bản phân cảnh đã sẵn sàng để bạn duyệt!");

  } catch (err) {
    showToast("Lỗi: " + err.message, true);
  } finally {
    btn.innerHTML = originalHtml;
    btn.disabled = false;
  }
}

// ==============================================================================
// BƯỚC 2: HIỂN THỊ & CHỈNH SỬA PHÂN CẢNH (REVIEW)
// ==============================================================================

function renderReviewScenes() {
  const titleInput = document.getElementById("videoTitleInput");
  titleInput.value = state.videoTitle;

  document.getElementById("reviewRatioBadge").textContent = state.aspectRatio;
  document.getElementById("reviewSceneCountBadge").textContent = `${state.scenes.length} Cảnh`;

  const container = document.getElementById("scenesContainer");
  container.innerHTML = "";

  state.scenes.forEach((sc, idx) => {
    const card = document.createElement("div");
    card.className = "scene-card";
    card.dataset.index = idx;

    card.innerHTML = `
      <div class="scene-header">
        <span class="scene-title-badge">🎬 Phân Cảnh #${idx + 1}</span>
        <div class="scene-actions">
          <button class="btn-icon-tiny btn-del-scene" title="Xóa cảnh này">✕</button>
        </div>
      </div>
      <div class="scene-body">
        <div>
          <label class="field-label">Tiêu đề phụ đề hiển thị:</label>
          <input type="text" class="form-input sc-display-title" value="${escapeHtml(sc.display_title || '')}" placeholder="Tiêu đề cảnh...">
        </div>
        <div>
          <label class="field-label">Lời đọc thuyết minh (Voiceover):</label>
          <textarea class="form-input sc-voiceover" rows="2" placeholder="Lời bình của cảnh...">${escapeHtml(sc.voiceover || '')}</textarea>
        </div>
        <div>
          <label class="field-label">
            <span>Prompt vẽ ảnh AI (English):</span>
            <button class="btn-subtle btn-generate-preview-img" style="width:auto;padding:2px 8px;font-size:10.5px;">🎨 Vẽ thử ảnh AI</button>
          </label>
          <textarea class="form-input sc-image-prompt" rows="2" placeholder="Mô tả hình ảnh cho Imagen 3...">${escapeHtml(sc.image_prompt || '')}</textarea>
        </div>
        <div class="scene-preview-box ${sc.image_base64 ? '' : 'hidden'}">
          <img class="sc-img-preview" src="${sc.image_base64 || ''}" alt="Scene Preview">
        </div>
      </div>
    `;

    // Sự kiện nút xóa cảnh
    card.querySelector(".btn-del-scene").addEventListener("click", () => {
      if (state.scenes.length <= 1) {
        showToast("Video cần tối thiểu 1 phân cảnh!", true);
        return;
      }
      state.scenes.splice(idx, 1);
      renderReviewScenes();
    });

    // Sự kiện nút vẽ thử ảnh
    const btnGen = card.querySelector(".btn-generate-preview-img");
    btnGen.addEventListener("click", async () => {
      const promptVal = card.querySelector(".sc-image-prompt").value.trim();
      if (!promptVal) {
        showToast("Vui lòng điền Prompt vẽ ảnh trước!", true);
        return;
      }
      btnGen.textContent = "⏳ Đang vẽ...";
      btnGen.disabled = true;

      try {
        const res = await fetch(`${API_BASE}/api/generate-scene-image`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            prompt: promptVal,
            aspect_ratio: state.aspectRatio,
            scene_index: idx + 1
          })
        });

        if (!res.ok) throw new Error("Server vẽ ảnh thất bại");
        const imgData = await res.json();
        
        sc.image_path = imgData.image_path;
        sc.image_base64 = imgData.image_base64;

        const previewBox = card.querySelector(".scene-preview-box");
        const imgEl = card.querySelector(".sc-img-preview");
        imgEl.src = imgData.image_base64;
        previewBox.classList.remove("hidden");
        showToast(`✅ Đã vẽ thành công ảnh phân cảnh #${idx + 1}!`);

      } catch (e) {
        showToast("Lỗi vẽ ảnh: " + e.message, true);
      } finally {
        btnGen.textContent = "🎨 Vẽ lại ảnh";
        btnGen.disabled = false;
      }
    });

    container.appendChild(card);
  });
}

function handleAddEmptyScene() {
  const newIdx = state.scenes.length + 1;
  state.scenes.push({
    scene_index: newIdx,
    display_title: `Điểm Nhấn ${newIdx}`,
    voiceover: "Nội dung thuyết minh cho phân cảnh mới này.",
    image_prompt: "Cute 3D Pixar style character smiling with friendly expression, vibrant pastel background",
    image_path: null,
    image_base64: null,
    estimated_duration: 5.0
  });
  renderReviewScenes();
}

function syncScenesFromInputs() {
  state.videoTitle = document.getElementById("videoTitleInput").value.trim() || "Video";
  const cards = document.querySelectorAll(".scene-card");
  cards.forEach((card, i) => {
    if (state.scenes[i]) {
      state.scenes[i].display_title = card.querySelector(".sc-display-title").value.trim();
      state.scenes[i].voiceover = card.querySelector(".sc-voiceover").value.trim();
      state.scenes[i].image_prompt = card.querySelector(".sc-image-prompt").value.trim();
    }
  });
}

// ==============================================================================
// BƯỚC 3: DỰNG VIDEO & THEO DÕI TIẾN ĐỘ
// ==============================================================================

async function handleStartRender() {
  syncScenesFromInputs();

  if (state.scenes.length === 0) {
    showToast("Không có phân cảnh nào để dựng!", true);
    return;
  }

  const voiceId = document.getElementById("voiceSelect").value;
  switchStep(3);

  // Reset giao diện Step 3
  document.getElementById("renderProgressCard").classList.remove("hidden");
  document.getElementById("renderResultCard").classList.add("hidden");
  updateProgressUI(5, "Đang gửi kịch bản đến bộ dựng video local...");

  try {
    const res = await fetch(`${API_BASE}/api/render-video`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: state.videoTitle,
        aspect_ratio: state.aspectRatio,
        voice_id: voiceId,
        scenes: state.scenes
      })
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || "Không thể khởi động render");
    }

    const data = await res.json();
    state.activeTaskId = data.task_id;
    startProgressPolling(data.task_id);

  } catch (err) {
    updateProgressUI(0, "Lỗi: " + err.message);
    showToast("Render thất bại: " + err.message, true);
  }
}

function startProgressPolling(taskId) {
  clearInterval(state.pollTimer);
  let failCount = 0;
  state.pollTimer = setInterval(async () => {
    try {
      const res = await fetch(`${API_BASE}/api/tasks/${taskId}/progress`);
      if (!res.ok) {
        failCount++;
        if (failCount > 25) {
          clearInterval(state.pollTimer);
          showToast("Mất kết nối với Local Server. Vui lòng kiểm tra lại server!", true);
        }
        return;
      }

      failCount = 0;
      const task = await res.json();
      updateProgressUI(task.progress, task.message);

      if (task.status === "done") {
        clearInterval(state.pollTimer);
        onRenderComplete(task);
      } else if (task.status === "error") {
        clearInterval(state.pollTimer);
        showToast("Lỗi trong quá trình dựng: " + task.message, true);
        document.getElementById("renderStatusTitle").textContent = "❌ Dựng Video Thất Bại";
        document.getElementById("renderStatusMessage").textContent = task.message;
      }
    } catch (e) {
      failCount++;
      if (failCount > 25) {
        clearInterval(state.pollTimer);
        showToast("Không thể kết nối đến Local Server. Hãy kiểm tra terminal!", true);
      }
      console.warn("Polling error:", e);
    }
  }, 1000);
}

function updateProgressUI(pct, msg) {
  const bar = document.getElementById("progressBarFill");
  const text = document.getElementById("progressPercentText");
  const msgEl = document.getElementById("renderStatusMessage");

  if (bar) bar.style.width = `${pct}%`;
  if (text) text.textContent = `${pct}%`;
  if (msgEl && msg) msgEl.textContent = msg;
}

function onRenderComplete(task) {
  showToast("🎉 Video đã xuất thành công!");
  document.getElementById("renderProgressCard").classList.add("hidden");
  const resultCard = document.getElementById("renderResultCard");
  resultCard.classList.remove("hidden");

  state.currentVideoUrl = task.video_url;
  const videoPlayer = document.getElementById("videoPlayer");
  videoPlayer.src = task.video_url;
  videoPlayer.load();
}

// ==============================================================================
// TIỆN ÍCH HỖ TRỢ
// ==============================================================================

function showToast(message, isError = false) {
  const toast = document.getElementById("toastMessage");
  toast.textContent = message;
  toast.style.borderColor = isError ? "var(--accent-red)" : "var(--primary)";
  toast.classList.remove("hidden");

  clearTimeout(toast._timeout);
  toast._timeout = setTimeout(() => {
    toast.classList.add("hidden");
  }, 3500);
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

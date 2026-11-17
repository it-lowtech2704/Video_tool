// ==============================================================================
// BACKGROUND SERVICE WORKER (MANIFEST V3)
// ==============================================================================

chrome.runtime.onInstalled.addListener(() => {
  // Cho phép bấm icon extension trên thanh công cụ để mở Side Panel
  if (chrome.sidePanel && chrome.sidePanel.setPanelBehavior) {
    chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch((err) => {
      console.warn("sidePanel.setPanelBehavior warning:", err);
    });
  }

  // Tạo Context Menu an toàn (xóa sạch context menu cũ trước để tránh lỗi duplicate ID khi reload)
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: "create-video-from-selection",
      title: "🎬 Tạo Video AI từ nội dung này",
      contexts: ["selection"]
    });
  });

  console.log("AI Video Creator Extension installed successfully!");
});

// Xử lý sự kiện click chuột phải
chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "create-video-from-selection" && info.selectionText) {
    const selectedText = info.selectionText.trim();
    if (!selectedText) return;

    // Lưu văn bản bôi đen vào storage
    await chrome.storage.local.set({
      pendingSelection: selectedText,
      selectionTimestamp: Date.now()
    });

    // Mở Side Panel cho cửa sổ hiện tại
    if (tab && tab.windowId && chrome.sidePanel && chrome.sidePanel.open) {
      chrome.sidePanel.open({ windowId: tab.windowId }).catch((e) => {
        console.warn("Could not open side panel automatically:", e);
      });
    }

    // Bắn tin nhắn trực tiếp đến Side Panel (nếu đã mở sẵn)
    chrome.runtime.sendMessage({
      action: "SELECTION_RECEIVED",
      text: selectedText
    }).catch(() => {
      // Bỏ qua lỗi nếu side panel chưa mở
    });
  }
});

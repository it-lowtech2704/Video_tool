# -*- coding: utf-8 -*-
"""
CORE MOTION GRAPHICS & PHYSICS ENGINE
=====================================
Inspired by top open-source motion frameworks on GitHub:
- Remotion (Analytical Damped Spring Physics & Interpolate Curves)
- Manim (Path Drawing & Camera Transforms)
- Motion Canvas (Procedural Layout & Signals)
- Framer Motion (Squash & Stretch, Easing Curves)

Provides a unified Python animation toolkit for high-retention Shorts, Reels & TikTok.
"""

import math
import random
from typing import List, Tuple, Optional, Callable, Dict, Any
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter


# ==============================================================================
# 1. REMOTION-GRADE SPRING PHYSICS & EASING
# ==============================================================================

class Spring:
    """
    Analytical differential equation solution for damped harmonic oscillator.
    Matches remotion-dev/remotion and framer-motion spring behavior.
    """
    @staticmethod
    def calculate(
        t: float,
        mass: float = 1.0,
        stiffness: float = 100.0,
        damping: float = 10.0,
        initial_velocity: float = 0.0
    ) -> float:
        """
        Calculates normalized spring position [0.0 -> ~1.0 with natural overshoot]
        at local time t (in seconds).
        """
        if t <= 0.0:
            return 0.0
        
        omega0 = math.sqrt(stiffness / mass)
        zeta = damping / (2.0 * math.sqrt(stiffness * mass))

        if zeta < 1.0:  # Under-damped (elastic, bouncy overshoot)
            omega_d = omega0 * math.sqrt(1.0 - zeta ** 2)
            decay = math.exp(-zeta * omega0 * t)
            A = 1.0
            B = (zeta * omega0 - initial_velocity) / omega_d
            return 1.0 - decay * (A * math.cos(omega_d * t) + B * math.sin(omega_d * t))
        else:  # Critically damped or over-damped
            decay = math.exp(-omega0 * t)
            return 1.0 - decay * (1.0 + (omega0 - initial_velocity) * t)


class Easing:
    """Robert Penner's complete easing equations suite."""

    @staticmethod
    def linear(t: float) -> float:
        return max(0.0, min(1.0, t))

    @staticmethod
    def ease_in_quad(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * t

    @staticmethod
    def ease_out_quad(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return t * (2.0 - t)

    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return 4.0 * t * t * t if t < 0.5 else 1.0 - math.pow(-2.0 * t + 2.0, 3) / 2.0

    @staticmethod
    def ease_out_cubic(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return 1.0 - math.pow(1.0 - t, 3)

    @staticmethod
    def ease_out_expo(t: float) -> float:
        t = max(0.0, min(1.0, t))
        return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -10.0 * t)

    @staticmethod
    def ease_out_back(t: float, overshoot: float = 1.70158) -> float:
        """Pulls back, shoots forward with snappy overshoot (Ideal for UI cards/pills)."""
        t = max(0.0, min(1.0, t))
        c1 = overshoot
        c3 = c1 + 1.0
        return 1.0 + c3 * math.pow(t - 1.0, 3) + c1 * math.pow(t - 1.0, 2)

    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """Bouncy spring impact."""
        t = max(0.0, min(1.0, t))
        if t == 0.0 or t == 1.0:
            return t
        c4 = (2.0 * math.pi) / 3.0
        return math.pow(2.0, -10.0 * t) * math.sin((t * 10.0 - 0.75) * c4) + 1.0


def interpolate(
    val: float,
    in_range: Tuple[float, float],
    out_range: Tuple[float, float],
    easing_fn: Optional[Callable[[float], float]] = None,
    clamp: bool = True
) -> float:
    """Remotion-style interpolation between two ranges with optional easing and clamping."""
    in_min, in_max = in_range
    out_min, out_max = out_range
    if in_max == in_min:
        return out_min
    
    t = (val - in_min) / (in_max - in_min)
    if clamp:
        t = max(0.0, min(1.0, t))
    
    if easing_fn:
        t = easing_fn(t)
        
    return out_min + t * (out_max - out_min)


# ==============================================================================
# 2. VIRTUAL CAMERA 2D (Pan, Zoom, Tilt, Shake)
# ==============================================================================

class Camera2D:
    """Simulates a cinematic 2D virtual camera over a larger high-res canvas."""
    
    def __init__(self, viewport_w: int = 1080, viewport_h: int = 1920):
        self.w = viewport_w
        self.h = viewport_h
        
    def render_view(
        self,
        canvas: Image.Image,
        pan_x: float = 0.5,
        pan_y: float = 0.5,
        zoom: float = 1.0,
        shake_px: float = 0.0,
        rotation_deg: float = 0.0
    ) -> Image.Image:
        """
        Crops and renders the camera view from the canvas.
        pan_x, pan_y: Normalized center point (0.0 to 1.0).
        zoom: Magnification (1.0 = native, >1.0 = zoom in).
        shake_px: Camera impact shake amplitude.
        rotation_deg: Camera tilt angle.
        """
        cw, ch = canvas.size
        view_w = self.w / max(0.01, zoom)
        view_h = self.h / max(0.01, zoom)
        
        # Shake offset
        shake_dx = shake_px * (random.random() * 2.0 - 1.0) if shake_px > 0 else 0.0
        shake_dy = shake_px * (random.random() * 2.0 - 1.0) if shake_px > 0 else 0.0
        
        cx = cw * pan_x + shake_dx
        cy = ch * pan_y + shake_dy
        
        x1 = int(max(0, min(cw - view_w, cx - view_w / 2.0)))
        y1 = int(max(0, min(ch - view_h, cy - view_h / 2.0)))
        x2 = int(x1 + view_w)
        y2 = int(y1 + view_h)
        
        cropped = canvas.crop((x1, y1, x2, y2)).resize((self.w, self.h), Image.Resampling.LANCZOS)
        
        if rotation_deg != 0.0:
            cropped = cropped.rotate(rotation_deg, resample=Image.Resampling.BICUBIC)
            
        return cropped


# ==============================================================================
# 3. SPATIAL LAYOUT & ANTI-COLLISION ENGINE
# ==============================================================================

class BoundingBox:
    """Represents a 2D rectangular bounding box for collision detection."""
    def __init__(self, x1: int, y1: int, x2: int, y2: int):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2

    def overlaps(self, other: 'BoundingBox', margin: int = 20) -> bool:
        return not (
            self.x2 + margin < other.x1 or
            self.x1 - margin > other.x2 or
            self.y2 + margin < other.y1 or
            self.y1 - margin > other.y2
        )


class SmartLayoutManager:
    """
    Enforces clean, non-overlapping visual zones for Shorts:
    - Left Zone: Character & Gestures
    - Right Zone: Data Cards, Charts & Gauges
    - Top Zone: Title capsule & breadcrumb tag
    - Bottom Safe Zone: Kinetic Subtitles (>160px from left/right edges)
    """
    def __init__(self, width: int = 1080, height: int = 1920):
        self.w = width
        self.h = height
        self.left_zone = (60, 480)    # x min, max
        self.right_zone = (520, 1020)  # x min, max
        self.top_zone = (40, 180)     # y min, max
        self.bottom_zone = (1500, 1720) # y min, max for subtitles
        self.occupied_boxes: List[BoundingBox] = []

    def reset_frame(self):
        self.occupied_boxes.clear()

    def register_element(self, x1: int, y1: int, x2: int, y2: int):
        self.occupied_boxes.append(BoundingBox(x1, y1, x2, y2))

    def is_safe(self, x1: int, y1: int, x2: int, y2: int, margin: int = 30) -> bool:
        target = BoundingBox(x1, y1, x2, y2)
        return not any(target.overlaps(b, margin=margin) for b in self.occupied_boxes)


# ==============================================================================
# 4. PARTICLE & AMBIENT EMITTER (Dust, Confetti, Sparkles)
# ==============================================================================

class Particle:
    def __init__(self, x: float, y: float, vx: float, vy: float, size: float, color: Tuple[int, int, int, int], life: float):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.size = size
        self.color = color
        self.life = life
        self.max_life = life


class ParticleSystem:
    """Lightweight 2D particle emitter for ambient sparkle, cash bursts, and energy motes."""
    
    def __init__(self):
        self.particles: List[Particle] = []

    def emit_burst(self, cx: float, cy: float, count: int = 20, color=(255, 215, 0, 220), speed: float = 180.0):
        for _ in range(count):
            angle = random.random() * 2.0 * math.pi
            spd = speed * (0.4 + 0.6 * random.random())
            vx = math.cos(angle) * spd
            vy = math.sin(angle) * spd
            life = 0.5 + 0.5 * random.random()
            size = 4.0 + 5.0 * random.random()
            self.particles.append(Particle(cx, cy, vx, vy, size, color, life))

    def update_and_draw(self, draw: ImageDraw.Draw, dt: float = 0.04):
        surviving: List[Particle] = []
        for p in self.particles:
            p.life -= dt
            if p.life > 0:
                p.x += p.vx * dt
                p.y += p.vy * dt
                # Fade out alpha
                alpha_pct = p.life / p.max_life
                r, g, b, a = p.color
                cur_color = (r, g, b, int(a * alpha_pct))
                s2 = p.size / 2.0
                draw.ellipse([p.x - s2, p.y - s2, p.x + s2, p.y + s2], fill=cur_color)
                surviving.append(p)
        self.particles = surviving

"""Canvas-based heart drawing, glow, particle, and multilingual text animation."""

import math
import random
import time
import tkinter as tk
from dataclasses import dataclass
from typing import List, Optional, Tuple

from config import AppConfig
from messages import RomanticMessage, get_display_messages


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert a #RRGGBB hex string into an (R, G, B) tuple."""
    cleaned = hex_color.lstrip("#")
    if len(cleaned) != 6:
        return (255, 215, 0)
    return (
        int(cleaned[0:2], 16),
        int(cleaned[2:4], 16),
        int(cleaned[4:6], 16),
    )


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Convert an (R, G, B) tuple into a #RRGGBB hex string."""
    r = max(0, min(255, int(rgb[0])))
    g = max(0, min(255, int(rgb[1])))
    b = max(0, min(255, int(rgb[2])))
    return f"#{r:02x}{g:02x}{b:02x}"


def blend_hex(c1: str, c2: str, t: float) -> str:
    """Linearly interpolate between two hex colors with t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return rgb_to_hex((
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    ))


def ease_out_cubic(t: float) -> float:
    """Smooth cubic ease-out curve."""
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def heart_point(t: float) -> Tuple[float, float]:
    """Return normalized (x, y) on the classic parametric heart curve.

    t = 0 corresponds to the top center cleft; t = pi is the bottom tip.
    """
    x = 16.0 * (math.sin(t) ** 3)
    y = -(
        13.0 * math.cos(t)
        - 5.0 * math.cos(2.0 * t)
        - 2.0 * math.cos(3.0 * t)
        - math.cos(4.0 * t)
    )
    # Center vertically around 0 and normalize to roughly [-1, 1]
    return x / 16.5, (y - 2.0) / 16.5


@dataclass
class Star:
    """Background twinkling star."""

    nx: float
    ny: float
    radius: float
    phase: float
    speed: float
    color: str


@dataclass
class FloatingParticle:
    """Rising romantic golden/rose-gold ember particle."""

    x: float
    y: float
    vx: float
    vy: float
    size: float
    life: float
    max_life: float
    sway_phase: float
    color: str


@dataclass
class Sparkle:
    """4-point diamond sparkle along the heart or drawing tip."""

    x: float
    y: float
    size: float
    life: float
    max_life: float
    color: str


class HeartAnimationEngine:
    """Drives all canvas visuals: stars, particles, glowing heart, and messages."""

    def __init__(self, canvas: tk.Canvas, config: AppConfig) -> None:
        self.canvas = canvas
        self.config = config
        self.width = max(config.default_width, 1)
        self.height = max(config.default_height, 1)

        self._running = False
        self._after_id: Optional[str] = None
        self._start_time = time.perf_counter()
        self._last_time = self._start_time

        self._stars: List[Star] = []
        self._particles: List[FloatingParticle] = []
        self._sparkles: List[Sparkle] = []
        self._messages: List[RomanticMessage] = []

        # Precompute dense parametric samples for smooth curves
        self._half_steps = 160
        self._right_curve = [
            heart_point(math.pi * i / self._half_steps)
            for i in range(self._half_steps + 1)
        ]
        self._left_curve = [
            heart_point(-math.pi * i / self._half_steps)
            for i in range(self._half_steps + 1)
        ]

        self._init_scene_state()

    def _init_scene_state(self) -> None:
        """Initialize stars, particles, sparkles, and message list."""
        rng = random.Random()
        self._stars = [
            Star(
                nx=rng.random(),
                ny=rng.random(),
                radius=rng.uniform(0.8, 2.2),
                phase=rng.uniform(0.0, math.tau),
                speed=rng.uniform(1.2, 3.4),
                color=rng.choice([
                    self.config.secondary_text_color,
                    self.config.gold_accent_color,
                    "#FFE4E1",
                ]),
            )
            for _ in range(self.config.star_count)
        ]

        self._particles = [
            self._spawn_floating_particle(initial=True)
            for _ in range(self.config.floating_particle_count)
        ]
        self._sparkles = []
        self._messages = get_display_messages(
            self.config.custom_messages if self.config.allow_custom_messages else None
        )

    def _spawn_floating_particle(self, initial: bool = False) -> FloatingParticle:
        w = max(self.width, 400)
        h = max(self.height, 400)
        y = random.uniform(0, h) if initial else random.uniform(h * 0.65, h + 20)
        return FloatingParticle(
            x=random.uniform(0, w),
            y=y,
            vx=random.uniform(-8.0, 8.0),
            vy=random.uniform(-34.0, -14.0),
            size=random.uniform(1.4, 3.6),
            life=random.uniform(0.0, 2.5) if initial else 0.0,
            max_life=random.uniform(4.0, 8.0),
            sway_phase=random.uniform(0.0, math.tau),
            color=random.choice([
                self.config.heart_primary_color,
                self.config.secondary_text_color,
                self.config.primary_text_color,
            ]),
        )

    def _spawn_sparkle(self, x: float, y: float, size: float = 7.0) -> None:
        if len(self._sparkles) >= self.config.sparkle_count * 2:
            return
        self._sparkles.append(
            Sparkle(
                x=x,
                y=y,
                size=size,
                life=0.0,
                max_life=random.uniform(0.45, 1.05),
                color=random.choice([
                    self.config.heart_core_color,
                    self.config.heart_primary_color,
                    self.config.secondary_text_color,
                ]),
            )
        )

    def resize(self, width: int, height: int) -> None:
        """Update canvas dimensions for responsive scaling."""
        self.width = max(width, 200)
        self.height = max(height, 200)

    def apply_config(self, config: AppConfig, restart: bool = False) -> None:
        """Apply updated colors/messages and optionally restart the animation."""
        self.config = config
        self.canvas.configure(bg=self.config.background_color)
        self._messages = get_display_messages(
            self.config.custom_messages if self.config.allow_custom_messages else None
        )
        if restart:
            self.restart()

    def start(self) -> None:
        """Start the non-blocking Tkinter animation loop."""
        if self._running:
            return
        self._running = True
        self._start_time = time.perf_counter()
        self._last_time = self._start_time
        self._tick()

    def restart(self) -> None:
        """Restart the heart drawing and progressive message reveal."""
        self._start_time = time.perf_counter()
        self._last_time = self._start_time
        self._init_scene_state()

    def stop(self) -> None:
        """Stop the animation loop cleanly."""
        self._running = False
        if self._after_id is not None:
            try:
                self.canvas.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None

    def _tick(self) -> None:
        if not self._running:
            return
        try:
            now = time.perf_counter()
            dt = min(0.05, max(0.001, now - self._last_time))
            self._last_time = now
            elapsed = now - self._start_time

            self._update_particles(dt, elapsed)
            self._render_frame(elapsed)
        except tk.TclError:
            # Widget destroyed during shutdown
            self._running = False
            return

        if self._running:
            self._after_id = self.canvas.after(self.config.frame_delay_ms, self._tick)

    def _heart_geometry(self, elapsed: float) -> Tuple[float, float, float]:
        """Compute heart center (cx, cy) and radius scale including pulse."""
        cx = self.width * 0.5
        cy = self.height * 0.45
        base_scale = min(self.width * 0.34, self.height * 0.34)

        draw_done = elapsed >= self.config.draw_duration_sec
        if draw_done:
            pulse_t = (elapsed - self.config.draw_duration_sec) * self.config.pulse_speed
            heartbeat = 0.65 * math.sin(pulse_t) + 0.35 * math.sin(2.0 * pulse_t - 0.6)
            scale = base_scale * (1.0 + self.config.pulse_amplitude * heartbeat)
        else:
            scale = base_scale
        return cx, cy, scale

    def _update_particles(self, dt: float, elapsed: float) -> None:
        """Advance floating particles and sparkles."""
        for i, p in enumerate(self._particles):
            p.life += dt
            p.x += (p.vx + math.sin(elapsed * 1.6 + p.sway_phase) * 10.0) * dt
            p.y += p.vy * dt
            if p.life >= p.max_life or p.y < -20:
                self._particles[i] = self._spawn_floating_particle(initial=False)

        alive_sparkles: List[Sparkle] = []
        for s in self._sparkles:
            s.life += dt
            if s.life < s.max_life:
                alive_sparkles.append(s)
        self._sparkles = alive_sparkles

        # Ambient sparkles along the completed heart outline
        if elapsed >= self.config.draw_duration_sec and len(self._sparkles) < self.config.sparkle_count:
            if random.random() < 0.35:
                cx, cy, scale = self._heart_geometry(elapsed)
                t = random.uniform(0, math.tau)
                hx, hy = heart_point(t)
                self._spawn_sparkle(
                    cx + hx * scale + random.uniform(-6, 6),
                    cy + hy * scale + random.uniform(-6, 6),
                    size=random.uniform(4.5, 9.0),
                )

    def _render_frame(self, elapsed: float) -> None:
        """Render the complete frame onto the Tkinter Canvas."""
        self.canvas.delete("all")
        bg = self.config.background_color

        # 1. Twinkling stars
        for star in self._stars:
            twinkle = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(elapsed * star.speed + star.phase))
            color = blend_hex(bg, star.color, twinkle)
            sx = star.nx * self.width
            sy = star.ny * self.height
            r = star.radius
            self.canvas.create_oval(sx - r, sy - r, sx + r, sy + r, fill=color, outline="")

        # 2. Floating particles
        for p in self._particles:
            ratio = p.life / p.max_life
            alpha = math.sin(ratio * math.pi)
            color = blend_hex(bg, p.color, alpha * 0.85)
            r = p.size * (0.7 + 0.3 * alpha)
            self.canvas.create_oval(p.x - r, p.y - r, p.x + r, p.y + r, fill=color, outline="")

        # 3. Animated glowing golden heart
        cx, cy, scale = self._heart_geometry(elapsed)
        draw_progress = min(1.0, elapsed / max(0.2, self.config.draw_duration_sec))
        eased_progress = ease_out_cubic(draw_progress)
        step_count = max(2, int(eased_progress * self._half_steps) + 1)

        right_pts: List[float] = []
        left_pts: List[float] = []
        for hx, hy in self._right_curve[:step_count]:
            right_pts.extend((cx + hx * scale, cy + hy * scale))
        for hx, hy in self._left_curve[:step_count]:
            left_pts.extend((cx + hx * scale, cy + hy * scale))

        # Subtle glow intensity modulation while pulsing
        glow_boost = 1.0
        if draw_progress >= 1.0:
            glow_boost = 0.88 + 0.12 * math.sin(elapsed * self.config.pulse_speed)

        layers = [
            (13, blend_hex(bg, self.config.heart_outer_glow_color, 0.75 * glow_boost)),
            (7, blend_hex(bg, self.config.heart_mid_glow_color, 0.85 * glow_boost)),
            (3.5, self.config.heart_primary_color),
            (1.4, self.config.heart_core_color),
        ]

        for line_width, line_color in layers:
            if len(right_pts) >= 4:
                self.canvas.create_line(
                    *right_pts,
                    fill=line_color,
                    width=line_width,
                    capstyle=tk.ROUND,
                    joinstyle=tk.ROUND,
                    smooth=True,
                )
            if len(left_pts) >= 4:
                self.canvas.create_line(
                    *left_pts,
                    fill=line_color,
                    width=line_width,
                    capstyle=tk.ROUND,
                    joinstyle=tk.ROUND,
                    smooth=True,
                )

        # Glowing comet tips during drawing phase
        if draw_progress < 1.0 and len(right_pts) >= 2 and len(left_pts) >= 2:
            for tx, ty in ((right_pts[-2], right_pts[-1]), (left_pts[-2], left_pts[-1])):
                self.canvas.create_oval(
                    tx - 7, ty - 7, tx + 7, ty + 7,
                    fill=self.config.heart_mid_glow_color, outline="",
                )
                self.canvas.create_oval(
                    tx - 3.5, ty - 3.5, tx + 3.5, ty + 3.5,
                    fill=self.config.heart_core_color, outline="",
                )
                if random.random() < 0.45:
                    self._spawn_sparkle(tx, ty, size=random.uniform(5.0, 10.0))

        # 4. Sparkles (4-point diamond stars)
        for s in self._sparkles:
            alpha = math.sin((s.life / s.max_life) * math.pi)
            color = blend_hex(bg, s.color, alpha)
            d = s.size * alpha
            if d > 0.6:
                self.canvas.create_line(s.x - d, s.y, s.x + d, s.y, fill=color, width=1.4)
                self.canvas.create_line(s.x, s.y - d, s.x, s.y + d, fill=color, width=1.4)

        # 5. Multilingual romantic messages inside the heart
        msg_start = self.config.draw_duration_sec * 0.55
        if elapsed > msg_start:
            self._render_messages(elapsed, msg_start, cx, cy, scale, bg)

        # 6. Center message & Footer message
        self._render_center_and_footer(elapsed, cx, cy, scale, bg)

    def _render_messages(
        self,
        elapsed: float,
        msg_start: float,
        cx: float,
        cy: float,
        scale: float,
        bg: str,
    ) -> None:
        """Render progressive multilingual messages inside the heart."""
        font_scale = max(0.75, min(1.35, scale / 265.0))
        interval = self.config.message_reveal_interval_sec

        for idx, msg in enumerate(self._messages):
            appear_at = msg_start + idx * interval
            if elapsed < appear_at:
                continue

            fade = min(1.0, (elapsed - appear_at) / 0.85)
            shimmer = 0.88 + 0.12 * math.sin(elapsed * 2.0 + idx * 0.9)
            intensity = ease_out_cubic(fade) * shimmer

            # Alternate between Neon Red and Golden White for rich visual contrast
            target_color = (
                self.config.primary_text_color
                if idx % 2 == 0
                else self.config.secondary_text_color
            )
            glow_base = (
                self.config.primary_text_glow
                if idx % 2 == 0
                else self.config.gold_glow_color
            )

            fg_color = blend_hex(bg, target_color, intensity)
            glow_color = blend_hex(bg, glow_base, intensity * 0.8)

            mx = cx + msg.rel_x * scale * 0.78
            my = cy + msg.rel_y * scale * 0.76 + math.sin(elapsed * 1.4 + idx) * 2.5
            fsize = max(9, int(msg.font_size * font_scale))
            font = ("Georgia", fsize, "bold" if idx % 2 == 0 else "italic")

            # Soft glow offset layer
            self.canvas.create_text(mx + 1, my + 1, text=msg.text, fill=glow_color, font=font)
            self.canvas.create_text(mx, my, text=msg.text, fill=fg_color, font=font)

    def _render_center_and_footer(
        self,
        elapsed: float,
        cx: float,
        cy: float,
        scale: float,
        bg: str,
    ) -> None:
        """Render the golden serif center message, dedication, and italic footer."""
        center_start = self.config.draw_duration_sec * 0.72
        if elapsed > center_start:
            fade = ease_out_cubic(min(1.0, (elapsed - center_start) / 1.0))
            glow_pulse = 0.85 + 0.15 * math.sin(elapsed * self.config.pulse_speed)
            font_size = max(18, int(28 * (scale / 265.0)))
            center_font = ("Georgia", font_size, "bold")

            glow_color = blend_hex(bg, self.config.gold_glow_color, fade * 0.85 * glow_pulse)
            main_color = blend_hex(bg, self.config.gold_accent_color, fade)
            core_color = blend_hex(bg, self.config.secondary_text_color, fade * 0.9)

            # Soft multi-offset golden glow around center message
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                self.canvas.create_text(
                    cx + dx, cy + dy,
                    text=self.config.center_message,
                    fill=glow_color,
                    font=center_font,
                )
            self.canvas.create_text(
                cx, cy,
                text=self.config.center_message,
                fill=main_color,
                font=center_font,
            )
            self.canvas.create_text(
                cx, cy - 0.5,
                text=self.config.center_message,
                fill=core_color,
                font=center_font,
            )

            # Dedication line if sender/receiver names are provided
            if self.config.show_dedication():
                dedication = f"{self.config.sender_name}  ♥  {self.config.receiver_name}"
                ded_size = max(9, int(11 * (scale / 265.0)))
                ded_color = blend_hex(bg, self.config.secondary_text_color, fade * 0.88)
                self.canvas.create_text(
                    cx, cy + font_size * 1.15,
                    text=dedication,
                    fill=ded_color,
                    font=("Georgia", ded_size, "italic"),
                )

        # Footer message at bottom center
        footer_start = self.config.draw_duration_sec * 0.95
        if elapsed > footer_start:
            fade = ease_out_cubic(min(1.0, (elapsed - footer_start) / 1.0))
            fy = self.height - 46
            footer_font = ("Georgia", max(13, int(16 * (scale / 265.0))), "italic")
            f_glow = blend_hex(bg, self.config.gold_glow_color, fade * 0.75)
            f_text = blend_hex(bg, self.config.gold_accent_color, fade)

            self.canvas.create_text(
                cx + 1, fy + 1,
                text=self.config.footer_message,
                fill=f_glow,
                font=footer_font,
            )
            self.canvas.create_text(
                cx, fy,
                text=self.config.footer_message,
                fill=f_text,
                font=footer_font,
            )

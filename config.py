"""Configuration and theme definitions for Eternal Animated Love Heart."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class AppConfig:
    """Runtime configuration supporting customization of messages and colors."""

    # Window settings
    app_title: str = "Eternal Animated Love Heart"
    default_width: int = 1120
    default_height: int = 820
    min_width: int = 760
    min_height: int = 600

    # Dark Romantic Luxury color palette
    background_color: str = "#050008"
    heart_core_color: str = "#FFF6CC"
    heart_primary_color: str = "#FFD700"
    heart_mid_glow_color: str = "#D48817"
    heart_outer_glow_color: str = "#4A2705"

    primary_text_color: str = "#FF1E4D"      # Neon Red
    primary_text_glow: str = "#6B001B"       # Deep Neon Red glow
    secondary_text_color: str = "#FFF4D2"    # Golden White
    gold_accent_color: str = "#FFD700"       # Classic Gold
    gold_glow_color: str = "#7A5200"         # Soft Gold glow

    # Customization text
    sender_name: str = "YOUR_NAME"
    receiver_name: str = "SPECIAL_PERSON"
    center_message: str = "I LOVE YOU"
    footer_message: str = "Forever Yours"
    allow_custom_messages: bool = True
    allow_custom_colors: bool = True
    custom_messages: List[str] = field(default_factory=list)

    # Animation timing
    fps: int = 60
    draw_duration_sec: float = 3.2
    message_reveal_interval_sec: float = 0.35
    pulse_speed: float = 2.4
    pulse_amplitude: float = 0.026

    # Particle counts
    star_count: int = 65
    floating_particle_count: int = 42
    sparkle_count: int = 24

    @property
    def frame_delay_ms(self) -> int:
        return max(10, int(1000 / self.fps))

    def show_dedication(self) -> bool:
        """Return True when sender or receiver has been personalized or set."""
        return bool(self.sender_name.strip() or self.receiver_name.strip())

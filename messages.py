"""Multilingual romantic messages displayed inside the animated heart."""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class RomanticMessage:
    """Represents a single romantic message in a specific language."""

    language: str
    text: str
    # Normalized coordinates inside the heart (-1..1 horizontal, -1..1 vertical)
    rel_x: float
    rel_y: float
    font_size: int = 13


# 10 required languages arranged harmoniously inside the heart silhouette,
# leaving the central region clear for the primary "I LOVE YOU" focal text.
MULTILINGUAL_MESSAGES: List[RomanticMessage] = [
    RomanticMessage("English", "I Love You", -0.40, -0.40, 13),
    RomanticMessage("French", "Je t'aime", 0.40, -0.40, 13),
    RomanticMessage("Tamil", "நான் உன்னை காதலிக்கிறேன்", 0.0, -0.26, 12),
    RomanticMessage("Spanish", "Te amo", -0.58, -0.16, 13),
    RomanticMessage("Italian", "Ti amo", 0.58, -0.16, 13),
    RomanticMessage("German", "Ich liebe dich", -0.46, 0.30, 12),
    RomanticMessage("Japanese", "愛してる", 0.46, 0.30, 13),
    RomanticMessage("Chinese", "我爱你", -0.25, 0.48, 13),
    RomanticMessage("Korean", "사랑해", 0.25, 0.48, 13),
    RomanticMessage("Russian", "Я тебя люблю", 0.0, 0.65, 13),
]


def get_display_messages(custom_messages: List[str] | None = None) -> List[RomanticMessage]:
    """Return the multilingual messages, optionally appending custom ones."""
    messages = list(MULTILINGUAL_MESSAGES)
    if not custom_messages:
        return messages

    # Place up to 4 custom messages in balanced inner-heart positions
    extra_slots: List[Tuple[float, float]] = [
        (-0.34, -0.52),
        (0.34, -0.52),
        (-0.22, 0.28),
        (0.22, 0.28),
    ]
    for idx, text in enumerate(custom_messages[: len(extra_slots)]):
        cleaned = text.strip()
        if cleaned:
            rx, ry = extra_slots[idx]
            messages.append(RomanticMessage("Custom", cleaned, rx, ry, 12))
    return messages

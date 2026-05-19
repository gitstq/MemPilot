"""Color themes and ANSI escape code helpers for MemPilot TUI.

Provides color definitions, text styling, and terminal rendering utilities
using ANSI escape codes. No external dependencies required.
"""

import os
import sys
from typing import Dict, Optional, Tuple


# ANSI escape code constants
ESC = "\033["
RESET = f"{ESC}0m"
BOLD = f"{ESC}1m"
DIM = f"{ESC}2m"
ITALIC = f"{ESC}3m"
UNDERLINE = f"{ESC}4m"
BLINK = f"{ESC}5m"
REVERSE = f"{ESC}7m"
HIDDEN = f"{ESC}8m"
STRIKETHROUGH = f"{ESC}9m"

# Foreground colors
BLACK = f"{ESC}30m"
RED = f"{ESC}31m"
GREEN = f"{ESC}32m"
YELLOW = f"{ESC}33m"
BLUE = f"{ESC}34m"
MAGENTA = f"{ESC}35m"
CYAN = f"{ESC}36m"
WHITE = f"{ESC}37m"
BRIGHT_BLACK = f"{ESC}90m"
BRIGHT_RED = f"{ESC}91m"
BRIGHT_GREEN = f"{ESC}92m"
BRIGHT_YELLOW = f"{ESC}93m"
BRIGHT_BLUE = f"{ESC}94m"
BRIGHT_MAGENTA = f"{ESC}95m"
BRIGHT_CYAN = f"{ESC}96m"
BRIGHT_WHITE = f"{ESC}97m"

# Background colors
BG_BLACK = f"{ESC}40m"
BG_RED = f"{ESC}41m"
BG_GREEN = f"{ESC}42m"
BG_YELLOW = f"{ESC}43m"
BG_BLUE = f"{ESC}44m"
BG_MAGENTA = f"{ESC}45m"
BG_CYAN = f"{ESC}46m"
BG_WHITE = f"{ESC}47m"
BG_BRIGHT_BLACK = f"{ESC}100m"
BG_BRIGHT_RED = f"{ESC}101m"
BG_BRIGHT_GREEN = f"{ESC}102m"
BG_BRIGHT_YELLOW = f"{ESC}103m"
BG_BRIGHT_BLUE = f"{ESC}104m"
BG_BRIGHT_MAGENTA = f"{ESC}105m"
BG_BRIGHT_CYAN = f"{ESC}106m"
BG_BRIGHT_WHITE = f"{ESC}107m"


def supports_color() -> bool:
    """Check if the terminal supports color output.

    Returns:
        True if color output is supported.
    """
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("MEMPILOT_NO_COLOR"):
        return False
    if sys.platform == "win32":
        return (
            os.environ.get("ANSICON") is not None
            or "256color" in os.environ.get("TERM", "")
            or os.environ.get("WT_SESSION") is not None  # Windows Terminal
        )
    if not sys.stdout.isatty():
        return False
    term = os.environ.get("TERM", "")
    return bool(
        "xterm" in term or "vt100" in term or "ansi" in term or "color" in term
    )


# Global flag for color support
_COLOR_ENABLED = supports_color()


def style(text: str, *styles: str) -> str:
    """Apply ANSI styles to text.

    Args:
        text: Text to style.
        *styles: ANSI style codes to apply.

    Returns:
        Styled text string, or plain text if color is disabled.
    """
    if not _COLOR_ENABLED:
        return text
    return "".join(styles) + text + RESET


def bold(text: str) -> str:
    """Apply bold styling to text.

    Args:
        text: Text to style.

    Returns:
        Bold text string.
    """
    return style(text, BOLD)


def dim(text: str) -> str:
    """Apply dim styling to text.

    Args:
        text: Text to style.

    Returns:
        Dim text string.
    """
    return style(text, DIM)


def italic(text: str) -> str:
    """Apply italic styling to text.

    Args:
        text: Text to style.

    Returns:
        Italic text string.
    """
    return style(text, ITALIC)


def underline(text: str) -> str:
    """Apply underline styling to text.

    Args:
        text: Text to style.

    Returns:
        Underlined text string.
    """
    return style(text, UNDERLINE)


def colored(text: str, fg: str, bg: str = "") -> str:
    """Apply foreground and background colors to text.

    Args:
        text: Text to color.
        fg: Foreground color ANSI code.
        bg: Background color ANSI code (optional).

    Returns:
        Colored text string.
    """
    codes = fg
    if bg:
        codes = bg + fg
    return style(text, codes)


# Predefined color shortcuts
def red(text: str) -> str:
    """Red text."""
    return colored(text, RED)


def green(text: str) -> str:
    """Green text."""
    return colored(text, GREEN)


def yellow(text: str) -> str:
    """Yellow text."""
    return colored(text, YELLOW)


def blue(text: str) -> str:
    """Blue text."""
    return colored(text, BLUE)


def magenta(text: str) -> str:
    """Magenta text."""
    return colored(text, MAGENTA)


def cyan(text: str) -> str:
    """Cyan text."""
    return colored(text, CYAN)


def white(text: str) -> str:
    """White text."""
    return colored(text, WHITE)


def bright_red(text: str) -> str:
    """Bright red text."""
    return colored(text, BRIGHT_RED)


def bright_green(text: str) -> str:
    """Bright green text."""
    return colored(text, BRIGHT_GREEN)


def bright_yellow(text: str) -> str:
    """Bright yellow text."""
    return colored(text, BRIGHT_YELLOW)


def bright_blue(text: str) -> str:
    """Bright blue text."""
    return colored(text, BRIGHT_BLUE)


def bright_cyan(text: str) -> str:
    """Bright cyan text."""
    return colored(text, BRIGHT_CYAN)


def bright_white(text: str) -> str:
    """Bright white text."""
    return colored(text, BRIGHT_WHITE)


# Theme definitions
THEMES: Dict[str, Dict[str, str]] = {
    "default": {
        "title": BRIGHT_CYAN + BOLD,
        "header": BRIGHT_BLUE + BOLD,
        "key": BRIGHT_GREEN,
        "value": WHITE,
        "accent": YELLOW,
        "success": GREEN,
        "error": RED,
        "warning": YELLOW,
        "info": CYAN,
        "dim": DIM,
        "border": BRIGHT_BLACK,
        "highlight": BRIGHT_WHITE + BG_BLUE,
        "tag": MAGENTA,
        "session": CYAN,
        "importance_high": BRIGHT_RED,
        "importance_mid": YELLOW,
        "importance_low": GREEN,
    },
    "dark": {
        "title": BRIGHT_CYAN + BOLD,
        "header": BRIGHT_WHITE + BOLD,
        "key": BRIGHT_GREEN,
        "value": BRIGHT_WHITE,
        "accent": BRIGHT_YELLOW,
        "success": BRIGHT_GREEN,
        "error": BRIGHT_RED,
        "warning": BRIGHT_YELLOW,
        "info": BRIGHT_CYAN,
        "dim": DIM,
        "border": WHITE,
        "highlight": BRIGHT_WHITE + BG_BLUE,
        "tag": BRIGHT_MAGENTA,
        "session": BRIGHT_CYAN,
        "importance_high": BRIGHT_RED,
        "importance_mid": BRIGHT_YELLOW,
        "importance_low": BRIGHT_GREEN,
    },
    "minimal": {
        "title": BOLD,
        "header": BOLD,
        "key": BOLD,
        "value": "",
        "accent": BOLD,
        "success": BOLD,
        "error": BOLD,
        "warning": BOLD,
        "info": BOLD,
        "dim": DIM,
        "border": "",
        "highlight": REVERSE,
        "tag": BOLD,
        "session": BOLD,
        "importance_high": BOLD,
        "importance_mid": "",
        "importance_low": DIM,
    },
}


class Theme:
    """Manages color themes for the TUI.

    Provides themed styling methods that apply the current theme's
    color scheme to text.

    Attributes:
        name: Current theme name.
        colors: Current theme color definitions.
    """

    def __init__(self, theme_name: str = "default") -> None:
        """Initialize Theme.

        Args:
            theme_name: Name of the theme to use.
        """
        self.name = theme_name
        self.colors = THEMES.get(theme_name, THEMES["default"])

    def set_theme(self, theme_name: str) -> None:
        """Switch to a different theme.

        Args:
            theme_name: Name of the theme to switch to.
        """
        if theme_name in THEMES:
            self.name = theme_name
            self.colors = THEMES[theme_name]

    def title(self, text: str) -> str:
        """Style text as a title.

        Args:
            text: Text to style.

        Returns:
            Themed title text.
        """
        return style(text, self.colors["title"])

    def header(self, text: str) -> str:
        """Style text as a header.

        Args:
            text: Text to style.

        Returns:
            Themed header text.
        """
        return style(text, self.colors["header"])

    def key(self, text: str) -> str:
        """Style text as a key/label.

        Args:
            text: Text to style.

        Returns:
            Themed key text.
        """
        return style(text, self.colors["key"])

    def value(self, text: str) -> str:
        """Style text as a value.

        Args:
            text: Text to style.

        Returns:
            Themed value text.
        """
        return style(text, self.colors["value"])

    def accent(self, text: str) -> str:
        """Style text with accent color.

        Args:
            text: Text to style.

        Returns:
            Themed accent text.
        """
        return style(text, self.colors["accent"])

    def success(self, text: str) -> str:
        """Style text as success.

        Args:
            text: Text to style.

        Returns:
            Themed success text.
        """
        return style(text, self.colors["success"])

    def error(self, text: str) -> str:
        """Style text as error.

        Args:
            text: Text to style.

        Returns:
            Themed error text.
        """
        return style(text, self.colors["error"])

    def warning(self, text: str) -> str:
        """Style text as warning.

        Args:
            text: Text to style.

        Returns:
            Themed warning text.
        """
        return style(text, self.colors["warning"])

    def info(self, text: str) -> str:
        """Style text as info.

        Args:
            text: Text to style.

        Returns:
            Themed info text.
        """
        return style(text, self.colors["info"])

    def dim_text(self, text: str) -> str:
        """Style text as dimmed.

        Args:
            text: Text to style.

        Returns:
            Themed dim text.
        """
        return style(text, self.colors["dim"])

    def border(self, text: str) -> str:
        """Style text as a border.

        Args:
            text: Text to style.

        Returns:
            Themed border text.
        """
        return style(text, self.colors["border"])

    def highlight(self, text: str) -> str:
        """Style text as highlighted.

        Args:
            text: Text to style.

        Returns:
            Themed highlighted text.
        """
        return style(text, self.colors["highlight"])

    def tag_style(self, text: str) -> str:
        """Style text as a tag.

        Args:
            text: Text to style.

        Returns:
            Themed tag text.
        """
        return style(text, self.colors["tag"])

    def session_style(self, text: str) -> str:
        """Style text as a session name.

        Args:
            text: Text to style.

        Returns:
            Themed session text.
        """
        return style(text, self.colors["session"])

    def importance(self, text: str, level: int) -> str:
        """Style text based on importance level.

        Args:
            text: Text to style.
            level: Importance level (1-10).

        Returns:
            Themed importance text.
        """
        if level >= 7:
            return style(text, self.colors["importance_high"])
        elif level >= 4:
            return style(text, self.colors["importance_mid"])
        else:
            return style(text, self.colors["importance_low"])

    def progress_bar(
        self, current: int, total: int, width: int = 30, fill_char: str = "="
    ) -> str:
        """Create a themed progress bar.

        Args:
            current: Current value.
            total: Total value.
            width: Width of the progress bar in characters.
            fill_char: Character used for the filled portion.

        Returns:
            Themed progress bar string.
        """
        if total == 0:
            ratio = 0.0
        else:
            ratio = current / total

        filled = int(width * ratio)
        empty = width - filled
        bar = fill_char * filled + " " * empty

        return self.success(f"[{bar}]") + f" {current}/{total}"


def clear_screen() -> None:
    """Clear the terminal screen."""
    print(f"{ESC}2J{ESC}H", end="", flush=True)


def move_cursor(row: int, col: int) -> None:
    """Move the cursor to a specific position.

    Args:
        row: Row number (0-indexed).
        col: Column number (0-indexed).
    """
    print(f"{ESC}{row + 1};{col + 1}H", end="", flush=True)


def hide_cursor() -> None:
    """Hide the terminal cursor."""
    print(f"{ESC}?25l", end="", flush=True)


def show_cursor() -> None:
    """Show the terminal cursor."""
    print(f"{ESC}?25h", end="", flush=True)


def get_terminal_size() -> Tuple[int, int]:
    """Get terminal size with fallback defaults.

    Returns:
        Tuple of (width, height).
    """
    try:
        size = os.get_terminal_size()
        return (size.columns, size.lines)
    except OSError:
        return (80, 24)

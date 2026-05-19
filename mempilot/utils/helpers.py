"""Utility helper functions for MemPilot.

Provides common utility functions used across the project including
text processing, hashing, formatting, and validation.
"""

import hashlib
import math
import os
import re
import sys
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple


def generate_id(content: str = "", prefix: str = "") -> str:
    """Generate a unique ID based on content hash and timestamp.

    Args:
        content: Content to hash for the ID.
        prefix: Optional prefix for the ID.

    Returns:
        A unique identifier string.
    """
    timestamp = str(time.time()).encode("utf-8")
    content_bytes = content.encode("utf-8") if content else b""
    hash_input = timestamp + content_bytes + os.urandom(8)
    hash_hex = hashlib.sha256(hash_input).hexdigest()[:12]
    if prefix:
        return f"{prefix}_{hash_hex}"
    return hash_hex


def truncate_text(text: str, max_length: int = 80, suffix: str = "...") -> str:
    """Truncate text to a maximum length with suffix.

    Args:
        text: Text to truncate.
        max_length: Maximum length of the output.
        suffix: Suffix to append when truncated.

    Returns:
        Truncated text string.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def format_datetime(dt: Optional[datetime] = None, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format a datetime object or current time as a string.

    Args:
        dt: Datetime to format. Defaults to now.
        fmt: Format string.

    Returns:
        Formatted datetime string.
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime(fmt)


def parse_datetime(date_str: str, fmt: Optional[str] = None) -> Optional[datetime]:
    """Parse a datetime string into a datetime object.

    Tries multiple common formats if fmt is not specified.

    Args:
        date_str: String to parse.
        fmt: Optional format string.

    Returns:
        Parsed datetime, or None if parsing fails.
    """
    if fmt:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            return None

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y",
    ]
    for f in formats:
        try:
            return datetime.strptime(date_str, f)
        except ValueError:
            continue
    return None


def tokenize(text: str) -> List[str]:
    """Tokenize text into lowercase words, removing punctuation and stopwords.

    Args:
        text: Text to tokenize.

    Returns:
        List of token strings.
    """
    # Convert to lowercase
    text = text.lower()
    # Remove punctuation (keep alphanumeric and spaces)
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff\s]", " ", text)
    # Split into tokens
    tokens = text.split()
    # Remove very short tokens (single characters except CJK)
    tokens = [t for t in tokens if len(t) > 1 or is_cjk(t)]
    return tokens


def is_cjk(char: str) -> bool:
    """Check if a character is CJK (Chinese, Japanese, Korean).

    Args:
        char: Single character to check.

    Returns:
        True if the character is CJK.
    """
    if len(char) != 1:
        return False
    cp = ord(char)
    return (
        (0x4E00 <= cp <= 0x9FFF)
        or (0x3400 <= cp <= 0x4DBF)
        or (0x20000 <= cp <= 0x2A6DF)
        or (0x2A700 <= cp <= 0x2B73F)
        or (0x2B740 <= cp <= 0x2B81F)
        or (0x2B820 <= cp <= 0x2CEAF)
        or (0xF900 <= cp <= 0xFAFF)
        or (0x2F800 <= cp <= 0x2FA1F)
    )


def cjk_tokenize(text: str) -> List[str]:
    """Tokenize text with CJK character awareness.

    For CJK characters, uses bigram tokenization.
    For other text, uses standard word tokenization.

    Args:
        text: Text to tokenize.

    Returns:
        List of token strings.
    """
    tokens = []
    # Split into CJK and non-CJK segments
    segments = re.split(r"([a-zA-Z0-9]+)", text)
    for segment in segments:
        if not segment.strip():
            continue
        if re.match(r"[a-zA-Z0-9]+", segment):
            tokens.extend(tokenize(segment))
        else:
            # CJK segment: use bigrams
            chars = [c for c in segment if is_cjk(c)]
            for i in range(len(chars)):
                if i + 1 < len(chars):
                    tokens.append(chars[i] + chars[i + 1])
                else:
                    tokens.append(chars[i])
    return tokens


def calculate_similarity(text1: str, text2: str) -> float:
    """Calculate a simple similarity score between two texts.

    Uses Jaccard similarity on token sets.

    Args:
        text1: First text.
        text2: Second text.

    Returns:
        Similarity score between 0.0 and 1.0.
    """
    tokens1 = set(cjk_tokenize(text1.lower()))
    tokens2 = set(cjk_tokenize(text2.lower()))
    if not tokens1 and not tokens2:
        return 1.0
    if not tokens1 or not tokens2:
        return 0.0
    intersection = tokens1 & tokens2
    union = tokens1 | tokens2
    return len(intersection) / len(union)


def calculate_importance(text: str) -> int:
    """Auto-calculate importance score based on text characteristics.

    Considers: length, question marks, exclamation marks, keywords,
    and specificity indicators.

    Args:
        text: Text to analyze.

    Returns:
        Importance score from 1 to 10.
    """
    score = 3  # Base score

    # Length factor
    if len(text) > 200:
        score += 1
    if len(text) > 500:
        score += 1

    # Question indicator
    if "?" in text or "？" in text:
        score += 1

    # Urgency indicator
    if "!" in text or "！" in text:
        score += 1

    # Specificity indicators
    specificity_keywords = [
        "important", "critical", "urgent", "must", "remember",
        "重要", "关键", "紧急", "必须", "记住", "注意",
        "error", "bug", "fix", "todo", "task",
        "错误", "修复", "任务",
    ]
    text_lower = text.lower()
    for keyword in specificity_keywords:
        if keyword in text_lower:
            score += 1
            break

    # Code-like content
    if re.search(r"[{}()\[\];]", text):
        score += 1

    # Number/date mentions
    if re.search(r"\d{4}[-/]\d{2}[-/]\d{2}", text):
        score += 1

    return max(1, min(10, score))


def format_table(
    headers: List[str],
    rows: List[List[str]],
    max_col_width: int = 40,
) -> str:
    """Format data as an ASCII table.

    Args:
        headers: Column headers.
        rows: Table rows (list of string lists).
        max_col_width: Maximum width for each column.

    Returns:
        Formatted table string.
    """
    if not rows:
        return "No data to display."

    # Truncate cells
    display_rows = []
    for row in rows:
        display_rows.append([truncate_text(str(cell), max_col_width) for cell in row])

    # Calculate column widths
    col_widths = [len(h) for h in headers]
    for row in display_rows:
        for i, cell in enumerate(row):
            if i < len(col_widths):
                col_widths[i] = max(col_widths[i], len(cell))

    # Build separator
    separator = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    # Build header
    header_parts = []
    for i, h in enumerate(headers):
        header_parts.append(f" {h:<{col_widths[i]}} ")
    header_line = "|" + "|".join(header_parts) + "|"

    # Build rows
    lines = [separator, header_line, separator]
    for row in display_rows:
        row_parts = []
        for i, cell in enumerate(row):
            if i < len(col_widths):
                row_parts.append(f" {cell:<{col_widths[i]}} ")
            else:
                row_parts.append(f" {cell:<10} ")
        lines.append("|" + "|".join(row_parts) + "|")
    lines.append(separator)

    return "\n".join(lines)


def format_size(size_bytes: int) -> str:
    """Format a file size in human-readable format.

    Args:
        size_bytes: Size in bytes.

    Returns:
        Human-readable size string.
    """
    if size_bytes == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB"]
    i = 0
    size = float(size_bytes)
    while size >= 1024 and i < len(units) - 1:
        size /= 1024.0
        i += 1
    return f"{size:.1f} {units[i]}"


def time_ago(dt: datetime) -> str:
    """Format a datetime as a human-readable 'time ago' string.

    Args:
        dt: Datetime in the past.

    Returns:
        Human-readable time difference string.
    """
    now = datetime.now()
    diff = now - dt

    if diff.days > 365:
        years = diff.days // 365
        return f"{years}y ago"
    if diff.days > 30:
        months = diff.days // 30
        return f"{months}mo ago"
    if diff.days > 0:
        return f"{diff.days}d ago"
    if diff.seconds >= 3600:
        hours = diff.seconds // 3600
        return f"{hours}h ago"
    if diff.seconds >= 60:
        minutes = diff.seconds // 60
        return f"{minutes}m ago"
    return "just now"


def is_valid_tag(tag: str) -> bool:
    """Validate a tag string.

    Tags must be non-empty, alphanumeric (with underscores/hyphens),
    and reasonable length.

    Args:
        tag: Tag string to validate.

    Returns:
        True if the tag is valid.
    """
    if not tag or not tag.strip():
        return False
    tag = tag.strip()
    if len(tag) > 50:
        return False
    # Allow alphanumeric, CJK, underscores, hyphens
    return bool(re.match(r"^[\w\u4e00-\u9fff\-]+$", tag))


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection.

    Args:
        text: Raw input text.

    Returns:
        Sanitized text string.
    """
    # Remove null bytes
    text = text.replace("\x00", "")
    # Strip leading/trailing whitespace
    text = text.strip()
    return text


def safe_mkdir(path: str) -> None:
    """Safely create a directory if it doesn't exist.

    Args:
        path: Directory path to create.
    """
    try:
        os.makedirs(path, exist_ok=True)
    except OSError as e:
        print(f"Warning: Could not create directory {path}: {e}")


def get_terminal_size() -> Tuple[int, int]:
    """Get terminal size, with fallback defaults.

    Returns:
        Tuple of (width, height).
    """
    try:
        size = os.get_terminal_size()
        return (size.columns, size.lines)
    except OSError:
        return (80, 24)


def supports_color() -> bool:
    """Check if the terminal supports color output.

    Returns:
        True if color is likely supported.
    """
    if sys.platform == "win32":
        return os.environ.get("ANSICON") is not None or "256color" in os.environ.get("TERM", "")
    if not sys.stdout.isatty():
        return False
    term = os.environ.get("TERM", "")
    return "xterm" in term or "vt100" in term or "ansi" in term or "color" in term

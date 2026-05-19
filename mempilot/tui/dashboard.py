"""TUI Dashboard for MemPilot.

Provides a terminal-based dashboard that displays memory statistics,
recent activity, tag distribution, and session overview using
ANSI escape codes.
"""

import sys
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from mempilot.core.storage import Storage
from mempilot.utils.config import Config
from mempilot.utils.helpers import (
    format_datetime,
    format_size,
    time_ago,
    truncate_text,
    format_table,
    get_terminal_size,
)
from mempilot.tui.theme import (
    Theme,
    clear_screen,
    show_cursor,
    hide_cursor,
    get_terminal_size as tui_get_size,
)


class Dashboard:
    """Terminal-based dashboard for MemPilot.

    Displays an interactive overview of memory store statistics,
    recent memories, tag distribution, and session information.

    Attributes:
        storage: Storage engine instance.
        config: Configuration instance.
        theme: Theme instance for styling.
    """

    def __init__(
        self, config: Optional[Config] = None, theme_name: str = "default"
    ) -> None:
        """Initialize Dashboard.

        Args:
            config: Configuration instance.
            theme_name: Name of the color theme to use.
        """
        self.config = config or Config()
        self.storage = Storage(self.config)
        self.theme = Theme(theme_name)

    def render(self, refresh: bool = False) -> None:
        """Render the dashboard to the terminal.

        Args:
            refresh: If True, continuously refresh the dashboard.
                     Press 'q' to exit.
        """
        if refresh:
            self._render_loop()
        else:
            self._render_frame()

    def _render_loop(self) -> None:
        """Continuously render the dashboard until user exits."""
        hide_cursor()
        try:
            while True:
                self._render_frame()
                # Check for 'q' key press (non-blocking)
                if self._check_quit():
                    break
                rate = self.config.get("dashboard_refresh_rate", 2)
                time.sleep(rate)
        except KeyboardInterrupt:
            pass
        finally:
            show_cursor()
            print()  # New line after exit

    def _check_quit(self) -> bool:
        """Check if user pressed 'q' to quit.

        Returns:
            True if 'q' was pressed.
        """
        try:
            import select
            if sys.platform != "win32":
                dr, _, _ = select.select([sys.stdin], [], [], 0.1)
                if dr:
                    key = sys.stdin.read(1)
                    return key.lower() == "q"
        except (ImportError, Exception):
            pass
        return False

    def _render_frame(self) -> None:
        """Render a single frame of the dashboard."""
        clear_screen()
        width, height = tui_get_size()
        t = self.theme

        # Get data
        stats = self.storage.get_stats()
        active_session = self.storage.get_active_session()
        recent_memories = self.storage.list_memories(limit=5, sort_by="created_at")
        top_tags = self.storage.list_tags()[:8]
        sessions = self.storage.list_sessions()

        line = 0

        # === Title Bar ===
        title = " MemPilot Dashboard "
        padding = width - len(title) - 4
        print(t.border("+" + "-" * (width - 2) + "+"))
        print(t.border("|") + t.title(title.center(width - 4)) + t.border("|"))
        print(t.border("+" + "=" * (width - 2) + "+"))

        # === Stats Overview ===
        print(t.header("  Overview"))
        print(t.border("+" + "-" * (width - 2) + "+"))

        # Stats in two columns
        col_width = (width - 6) // 2
        stats_left = [
            (t.key("Total Memories: "), t.accent(str(stats["total_memories"]))),
            (t.key("Total Sessions: "), t.accent(str(stats["total_sessions"]))),
            (t.key("Total Tags:     "), t.accent(str(stats["total_tags"]))),
            (t.key("Avg Importance: "), t.accent(str(stats["avg_importance"]))),
        ]
        stats_right = [
            (t.key("Recent (7d):    "), t.accent(str(stats["recent_memories"]))),
            (t.key("DB Size:        "), t.accent(format_size(stats["db_size"]))),
            (t.key("Active Session: "), t.session_style(active_session["name"] if active_session else "None")),
            (t.key("Last Updated:   "), t.dim_text(format_datetime())),
        ]

        for i in range(max(len(stats_left), len(stats_right))):
            left = ""
            if i < len(stats_left):
                left = stats_left[i][0] + stats_left[i][1]
            right = ""
            if i < len(stats_right):
                right = stats_right[i][0] + stats_right[i][1]
            # Pad left column
            left_padded = left.ljust(col_width)
            print(f"  {left_padded}  {right}")

        print(t.border("+" + "-" * (width - 2) + "+"))

        # === Session Overview ===
        print(t.header("  Sessions"))
        print(t.border("+" + "-" * (width - 2) + "+"))

        if sessions:
            for sess in sessions:
                active_marker = t.success("* ") if sess.get("is_active") else "  "
                name = t.session_style(truncate_text(sess["name"], 20))
                desc = t.dim_text(truncate_text(sess.get("description", "") or "", 30))
                count = t.accent(str(sess.get("memory_count", 0)))
                print(f"  {active_marker}{name:<22} {desc:<32} [{count} memories]")
        else:
            print(t.dim_text("  No sessions found."))

        print(t.border("+" + "-" * (width - 2) + "+"))

        # === Tag Distribution ===
        print(t.header("  Top Tags"))
        print(t.border("+" + "-" * (width - 2) + "+"))

        if top_tags:
            max_count = max(t["count"] for t in top_tags) if top_tags else 1
            bar_width = min(30, width - 40)
            for tag_info in top_tags:
                tag_name = t.tag_style(f"[{tag_info['tag']}]")
                count = tag_info["count"]
                bar_len = int(bar_width * count / max_count) if max_count > 0 else 0
                bar = t.success("=" * bar_len)
                print(f"  {tag_name:<20} {bar} {count}")
        else:
            print(t.dim_text("  No tags found."))

        print(t.border("+" + "-" * (width - 2) + "+"))

        # === Recent Memories ===
        print(t.header("  Recent Memories"))
        print(t.border("+" + "-" * (width - 2) + "+"))

        if recent_memories:
            for mem in recent_memories:
                imp_stars = t.importance("*" * mem["importance"], mem["importance"])
                content = truncate_text(mem["content"], width - 30)
                tags_str = ""
                if mem.get("tags"):
                    tags_str = " " + " ".join(
                        t.tag_style(f"[{tag}]") for tag in mem["tags"][:3]
                    )
                time_str = t.dim_text(time_ago(datetime.fromisoformat(mem["created_at"])))
                print(f"  {imp_stars} {content}{tags_str}")
                print(f"       {t.dim_text(mem['id'][:12])}  {time_str}")
        else:
            print(t.dim_text("  No memories yet. Add some with: mempilot add \"content\""))

        print(t.border("+" + "-" * (width - 2) + "+"))

        # === Footer ===
        footer = "  Press 'q' to quit  |  mempilot --help for commands"
        print(t.dim_text(footer))
        sys.stdout.flush()


def render_stats(config: Optional[Config] = None) -> None:
    """Render a quick statistics summary to the terminal.

    This is a non-interactive version of the dashboard suitable for
    the 'stats' command.

    Args:
        config: Configuration instance.
    """
    config = config or Config()
    storage = Storage(config)
    theme = Theme(config.get("theme", "default"))

    stats = storage.get_stats()
    t = theme

    print()
    print(t.title("=== MemPilot Statistics ==="))
    print()

    # Overview
    print(t.header("Overview:"))
    print(f"  {t.key('Total Memories:')}   {t.accent(str(stats['total_memories']))}")
    print(f"  {t.key('Total Sessions:')}   {t.accent(str(stats['total_sessions']))}")
    print(f"  {t.key('Total Tags:')}       {t.accent(str(stats['total_tags']))}")
    print(f"  {t.key('Avg Importance:')}   {t.accent(str(stats['avg_importance']))}")
    print(f"  {t.key('Recent (7 days):')}  {t.accent(str(stats['recent_memories']))}")
    print(f"  {t.key('Database Size:')}    {t.accent(format_size(stats['db_size']))}")
    print()

    # Sessions
    print(t.header("Sessions:"))
    for name, count in stats.get("session_counts", {}).items():
        active_session = storage.get_active_session()
        marker = t.success("* ") if active_session and active_session["name"] == name else "  "
        print(f"  {marker}{t.session_style(name)}: {t.accent(str(count))} memories")
    print()

    # Top Tags
    print(t.header("Top Tags:"))
    if stats.get("top_tags"):
        for tag_info in stats["top_tags"][:10]:
            tag_name = t.tag_style(f"[{tag_info['tag']}]")
            print(f"  {tag_name:<25} {t.accent(str(tag_info['count']))} uses")
    else:
        print(t.dim_text("  No tags found."))
    print()

    # Search Index
    index_stats = storage.get_search_index_stats()
    print(t.header("Search Index:"))
    print(f"  {t.key('Indexed Memories:')} {t.accent(str(index_stats['indexed_memories']))}")
    print(f"  {t.key('Unique Terms:')}     {t.accent(str(index_stats['unique_terms']))}")
    print(f"  {t.key('Total Entries:')}    {t.accent(str(index_stats['total_entries']))}")
    print()

"""Import/Export handlers for MemPilot.

Supports exporting memories to JSON, Markdown, and CSV formats,
and importing from JSON format.
"""

import csv
import io
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from mempilot.core.storage import Storage
from mempilot.utils.config import Config
from mempilot.utils.helpers import format_datetime, sanitize_input


class Exporter:
    """Handles exporting memories to various formats.

    Supports JSON, Markdown, and CSV output formats.
    """

    def __init__(self, storage: Storage) -> None:
        """Initialize Exporter.

        Args:
            storage: Storage engine instance.
        """
        self.storage = storage

    def export_json(
        self, session_name: Optional[str] = None, output_path: Optional[str] = None
    ) -> str:
        """Export memories to JSON format.

        Args:
            session_name: Optional session to export.
            output_path: Optional file path to write to.

        Returns:
            JSON string of exported data.
        """
        data = self.storage.export_all_data()

        # Filter by session if specified
        if session_name:
            session = self.storage.get_session(session_name)
            if session:
                data["memories"] = [
                    m for m in data["memories"]
                    if m.get("session_name") == session_name
                ]

        json_str = json.dumps(data, indent=2, ensure_ascii=False, default=str)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)

        return json_str

    def export_markdown(
        self, session_name: Optional[str] = None, output_path: Optional[str] = None
    ) -> str:
        """Export memories to Markdown format.

        Args:
            session_name: Optional session to export.
            output_path: Optional file path to write to.

        Returns:
            Markdown string of exported data.
        """
        memories = self.storage.list_memories(session_name=session_name, limit=100000)
        sessions = self.storage.list_sessions()

        lines: List[str] = []
        lines.append("# MemPilot Memory Export")
        lines.append(f"**Exported at:** {format_datetime()}")
        lines.append(f"**Total memories:** {len(memories)}")
        lines.append("")

        # Session summary
        lines.append("## Sessions")
        lines.append("")
        lines.append("| Session | Memories | Description |")
        lines.append("|---------|----------|-------------|")
        for session in sessions:
            count = self.storage.get_session_memory_count(session["id"])
            desc = session.get("description", "") or "-"
            active = " (active)" if session.get("is_active") else ""
            lines.append(f"| {session['name']}{active} | {count} | {desc} |")
        lines.append("")

        # Tag summary
        tags = self.storage.list_tags()
        if tags:
            lines.append("## Tags")
            lines.append("")
            tag_str = ", ".join(f"`{t['tag']}` ({t['count']})" for t in tags[:20])
            lines.append(tag_str)
            lines.append("")

        # Memories
        lines.append("## Memories")
        lines.append("")

        for i, mem in enumerate(memories, 1):
            lines.append(f"### Memory #{i}")
            lines.append("")
            lines.append(f"- **ID:** `{mem['id']}`")
            lines.append(f"- **Session:** {mem.get('session_name', 'unknown')}")
            lines.append(f"- **Importance:** {'*' * mem['importance']} ({mem['importance']}/10)")
            lines.append(f"- **Created:** {mem['created_at']}")
            lines.append(f"- **Access Count:** {mem['access_count']}")

            if mem.get("tags"):
                tag_str = ", ".join(f"`{t}`" for t in mem["tags"])
                lines.append(f"- **Tags:** {tag_str}")

            lines.append("")
            lines.append(mem["content"])
            lines.append("")
            lines.append("---")
            lines.append("")

        md_str = "\n".join(lines)

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(md_str)

        return md_str

    def export_csv(
        self, session_name: Optional[str] = None, output_path: Optional[str] = None
    ) -> str:
        """Export memories to CSV format.

        Args:
            session_name: Optional session to export.
            output_path: Optional file path to write to.

        Returns:
            CSV string of exported data.
        """
        memories = self.storage.list_memories(session_name=session_name, limit=100000)

        output = io.StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow([
            "ID", "Session", "Content", "Tags", "Importance",
            "Access Count", "Created At", "Updated At",
        ])

        # Rows
        for mem in memories:
            tags_str = ";".join(mem.get("tags", []))
            writer.writerow([
                mem["id"],
                mem.get("session_name", ""),
                mem["content"],
                tags_str,
                mem["importance"],
                mem["access_count"],
                mem["created_at"],
                mem["updated_at"],
            ])

        csv_str = output.getvalue()

        if output_path:
            with open(output_path, "w", encoding="utf-8", newline="") as f:
                f.write(csv_str)

        return csv_str


class Importer:
    """Handles importing memories from various formats.

    Currently supports JSON format import.
    """

    def __init__(self, storage: Storage) -> None:
        """Initialize Importer.

        Args:
            storage: Storage engine instance.
        """
        self.storage = storage

    def import_json(self, input_path: str, merge: bool = False) -> Dict[str, Any]:
        """Import memories from a JSON file.

        Args:
            input_path: Path to the JSON file.
            merge: If True, merge with existing data. If False, skip duplicates.

        Returns:
            Dictionary with import statistics.

        Raises:
            FileNotFoundError: If the input file doesn't exist.
            ValueError: If the file format is invalid.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Import file not found: {input_path}")

        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Validate format
        if not isinstance(data, dict):
            raise ValueError("Invalid import format: expected a JSON object.")

        imported_memories = 0
        imported_sessions = 0
        skipped = 0

        # Import sessions if present
        if "sessions" in data:
            for session_data in data["sessions"]:
                try:
                    name = session_data.get("name", "")
                    if name and not self.storage.get_session(name):
                        self.storage.create_session(
                            name=name,
                            description=session_data.get("description", ""),
                        )
                        imported_sessions += 1
                except (ValueError, KeyError):
                    skipped += 1

        # Import memories
        memories_data = data.get("memories", [])
        if isinstance(data, list):
            # Handle simple list format: [{"content": "...", "tags": [...]}]
            memories_data = data

        for mem_data in memories_data:
            try:
                content = mem_data.get("content", "")
                if not content:
                    skipped += 1
                    continue

                session_name = mem_data.get("session_name", "default")
                tags = mem_data.get("tags", [])
                importance = mem_data.get("importance", 3)
                metadata = mem_data.get("metadata", {})

                # Ensure session exists
                if not self.storage.get_session(session_name):
                    self.storage.create_session(session_name)

                self.storage.add_memory(
                    content=content,
                    session_name=session_name,
                    tags=tags if isinstance(tags, list) else [],
                    importance=int(importance) if importance else 3,
                    metadata=metadata if isinstance(metadata, dict) else {},
                )
                imported_memories += 1

            except (ValueError, KeyError, TypeError):
                skipped += 1

        return {
            "imported_memories": imported_memories,
            "imported_sessions": imported_sessions,
            "skipped": skipped,
        }

    def import_csv(self, input_path: str) -> Dict[str, Any]:
        """Import memories from a CSV file.

        Args:
            input_path: Path to the CSV file.

        Returns:
            Dictionary with import statistics.

        Raises:
            FileNotFoundError: If the input file doesn't exist.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Import file not found: {input_path}")

        imported = 0
        skipped = 0

        with open(input_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    content = row.get("Content", "").strip()
                    if not content:
                        skipped += 1
                        continue

                    session_name = row.get("Session", "default").strip() or "default"
                    tags_str = row.get("Tags", "").strip()
                    tags = [t.strip() for t in tags_str.split(";") if t.strip()] if tags_str else []
                    importance = int(row.get("Importance", 3))

                    if not self.storage.get_session(session_name):
                        self.storage.create_session(session_name)

                    self.storage.add_memory(
                        content=content,
                        session_name=session_name,
                        tags=tags,
                        importance=importance,
                    )
                    imported += 1

                except (ValueError, KeyError, TypeError):
                    skipped += 1

        return {
            "imported_memories": imported,
            "imported_sessions": 0,
            "skipped": skipped,
        }

    def import_markdown(self, input_path: str) -> Dict[str, Any]:
        """Import memories from a Markdown file.

        Parses memory blocks from Markdown format.

        Args:
            input_path: Path to the Markdown file.

        Returns:
            Dictionary with import statistics.

        Raises:
            FileNotFoundError: If the input file doesn't exist.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Import file not found: {input_path}")

        with open(input_path, "r", encoding="utf-8") as f:
            content = f.read()

        imported = 0
        skipped = 0

        # Split by memory headers (### Memory #N)
        blocks = content.split("### Memory #")
        for block in blocks[1:]:  # Skip the header section
            try:
                lines = block.strip().split("\n")

                # Extract content (everything after the metadata)
                content_lines = []
                in_content = False
                tags = []
                importance = 3
                session_name = "default"

                for line in lines:
                    if line.startswith("- **Tags:**"):
                        tag_str = line.replace("- **Tags:**", "").strip()
                        tags = [t.strip("` ") for t in tag_str.split(",") if t.strip()]
                    elif line.startswith("- **Importance:**"):
                        # Extract number from "***** (5/10)" format
                        import re
                        match = re.search(r"\((\d+)/10\)", line)
                        if match:
                            importance = int(match.group(1))
                    elif line.startswith("- **Session:**"):
                        session_name = line.replace("- **Session:**", "").strip()
                        session_name = session_name.replace(" (active)", "").strip()
                    elif line.strip() == "---":
                        in_content = True
                    elif in_content and line.strip():
                        content_lines.append(line)

                memory_content = "\n".join(content_lines).strip()
                if memory_content:
                    if not self.storage.get_session(session_name):
                        self.storage.create_session(session_name)
                    self.storage.add_memory(
                        content=memory_content,
                        session_name=session_name,
                        tags=tags,
                        importance=importance,
                    )
                    imported += 1
                else:
                    skipped += 1

            except (ValueError, KeyError):
                skipped += 1

        return {
            "imported_memories": imported,
            "imported_sessions": 0,
            "skipped": skipped,
        }

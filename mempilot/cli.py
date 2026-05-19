"""Main CLI entry point for MemPilot.

Provides the command-line interface with argparse for all MemPilot operations
including memory management, session handling, search, import/export,
statistics, and the TUI dashboard.

Usage:
    python -m mempilot --help
    mempilot add "memory content" --tags "tag1,tag2"
    mempilot search "query" --limit 10
    mempilot dashboard
"""

import argparse
import sys
from typing import List, Optional

from mempilot import __version__
from mempilot.utils.config import Config
from mempilot.utils.helpers import format_table, truncate_text
from mempilot.tui.theme import Theme


def create_parser() -> argparse.ArgumentParser:
    """Create the main argument parser with all subcommands.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="mempilot",
        description="MemPilot - A lightweight AI Agent memory management and persistence engine.",
        epilog="Examples:\n"
               "  mempilot add \"Remember to review the code\"\n"
               "  mempilot search \"python async\" --limit 5\n"
               "  mempilot session create \"project-x\"\n"
               "  mempilot dashboard\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"MemPilot v{__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ==================== add ====================
    add_parser = subparsers.add_parser(
        "add",
        help="Add a new memory",
        description="Add a new memory to the store.",
    )
    add_parser.add_argument(
        "content",
        nargs="+",
        help="Memory content text",
    )
    add_parser.add_argument(
        "--tags", "-t",
        type=str,
        default="",
        help="Comma-separated tags (e.g., 'tag1,tag2')",
    )
    add_parser.add_argument(
        "--session", "-s",
        type=str,
        default=None,
        help="Session name (default: active session)",
    )
    add_parser.add_argument(
        "--importance", "-i",
        type=int,
        default=None,
        choices=range(1, 11),
        metavar="1-10",
        help="Importance score 1-10 (auto-calculated if not set)",
    )

    # ==================== search ====================
    search_parser = subparsers.add_parser(
        "search",
        help="Search memories",
        description="Search memories using TF-IDF keyword matching.",
    )
    search_parser.add_argument(
        "query",
        nargs="+",
        help="Search query",
    )
    search_parser.add_argument(
        "--session", "-s",
        type=str,
        default=None,
        help="Restrict search to a session",
    )
    search_parser.add_argument(
        "--limit", "-l",
        type=int,
        default=10,
        help="Maximum number of results (default: 10)",
    )

    # ==================== list ====================
    list_parser = subparsers.add_parser(
        "list",
        help="List memories",
        description="List memories with optional filtering.",
    )
    list_parser.add_argument(
        "--session", "-s",
        type=str,
        default=None,
        help="Filter by session name",
    )
    list_parser.add_argument(
        "--limit", "-l",
        type=int,
        default=20,
        help="Maximum number of results (default: 20)",
    )
    list_parser.add_argument(
        "--offset",
        type=int,
        default=0,
        help="Number of results to skip (default: 0)",
    )
    list_parser.add_argument(
        "--sort",
        type=str,
        default="created_at",
        choices=["created_at", "importance", "access_count", "updated_at"],
        help="Sort field (default: created_at)",
    )
    list_parser.add_argument(
        "--order",
        type=str,
        default="desc",
        choices=["asc", "desc"],
        help="Sort order (default: desc)",
    )
    list_parser.add_argument(
        "--tag",
        type=str,
        default=None,
        help="Filter by tag",
    )
    list_parser.add_argument(
        "--format", "-f",
        type=str,
        default="table",
        choices=["table", "json", "compact"],
        help="Output format (default: table)",
    )

    # ==================== get ====================
    get_parser = subparsers.add_parser(
        "get",
        help="Get a specific memory",
        description="Get a memory by its ID.",
    )
    get_parser.add_argument(
        "memory_id",
        help="Memory ID",
    )

    # ==================== update ====================
    update_parser = subparsers.add_parser(
        "update",
        help="Update a memory",
        description="Update an existing memory's content, tags, or importance.",
    )
    update_parser.add_argument(
        "memory_id",
        help="Memory ID to update",
    )
    update_parser.add_argument(
        "--content", "-c",
        type=str,
        default=None,
        help="New content",
    )
    update_parser.add_argument(
        "--tags", "-t",
        type=str,
        default=None,
        help="New comma-separated tags",
    )
    update_parser.add_argument(
        "--importance", "-i",
        type=int,
        default=None,
        choices=range(1, 11),
        metavar="1-10",
        help="New importance score",
    )

    # ==================== delete ====================
    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete a memory",
        description="Delete a memory by its ID.",
    )
    delete_parser.add_argument(
        "memory_id",
        help="Memory ID to delete",
    )
    delete_parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Skip confirmation prompt",
    )

    # ==================== session ====================
    session_parser = subparsers.add_parser(
        "session",
        help="Session management",
        description="Manage memory sessions.",
    )
    session_subparsers = session_parser.add_subparsers(dest="session_command")

    # session create
    session_create = session_subparsers.add_parser("create", help="Create a new session")
    session_create.add_argument("name", help="Session name")
    session_create.add_argument("--description", "-d", type=str, default="", help="Session description")

    # session list
    session_subparsers.add_parser("list", help="List all sessions")

    # session switch
    session_switch = session_subparsers.add_parser("switch", help="Switch active session")
    session_switch.add_argument("name", help="Session name to switch to")

    # session delete
    session_delete = session_subparsers.add_parser("delete", help="Delete a session")
    session_delete.add_argument("name", help="Session name to delete")

    # session info
    session_info = session_subparsers.add_parser("info", help="Show session details")
    session_info.add_argument("name", nargs="?", default=None, help="Session name (default: active)")

    # ==================== tag ====================
    tag_parser = subparsers.add_parser(
        "tag",
        help="Tag management",
        description="Manage memory tags.",
    )
    tag_subparsers = tag_parser.add_subparsers(dest="tag_command")

    # tag list
    tag_subparsers.add_parser("list", help="List all tags")

    # tag memories
    tag_memories = tag_subparsers.add_parser("memories", help="List memories with a tag")
    tag_memories.add_argument("tag_name", help="Tag name")
    tag_memories.add_argument("--limit", "-l", type=int, default=20, help="Max results")

    # ==================== stats ====================
    subparsers.add_parser(
        "stats",
        help="Show statistics",
        description="Display memory store statistics and analytics.",
    )

    # ==================== export ====================
    export_parser = subparsers.add_parser(
        "export",
        help="Export memories",
        description="Export memories to JSON, Markdown, or CSV format.",
    )
    export_parser.add_argument(
        "--format", "-f",
        type=str,
        default="json",
        choices=["json", "markdown", "csv"],
        help="Export format (default: json)",
    )
    export_parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Output file path (prints to stdout if not set)",
    )
    export_parser.add_argument(
        "--session", "-s",
        type=str,
        default=None,
        help="Export only a specific session",
    )

    # ==================== import ====================
    import_parser = subparsers.add_parser(
        "import",
        help="Import memories",
        description="Import memories from a file.",
    )
    import_parser.add_argument(
        "--format", "-f",
        type=str,
        default="json",
        choices=["json", "csv", "markdown"],
        help="Import format (default: json)",
    )
    import_parser.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="Input file path",
    )

    # ==================== dashboard ====================
    dashboard_parser = subparsers.add_parser(
        "dashboard",
        help="TUI dashboard",
        description="Open the terminal dashboard (press 'q' to quit).",
    )
    dashboard_parser.add_argument(
        "--refresh", "-r",
        action="store_true",
        help="Auto-refresh dashboard",
    )

    # ==================== consolidate ====================
    consolidate_parser = subparsers.add_parser(
        "consolidate",
        help="Consolidate similar memories",
        description="Merge similar memories and clean up old ones.",
    )
    consolidate_parser.add_argument(
        "--threshold",
        type=float,
        default=0.8,
        help="Similarity threshold 0.0-1.0 (default: 0.8)",
    )
    consolidate_parser.add_argument(
        "--session", "-s",
        type=str,
        default=None,
        help="Restrict to a session",
    )
    consolidate_parser.add_argument(
        "--cleanup-days",
        type=int,
        default=None,
        help="Also clean up memories older than N days",
    )
    consolidate_parser.add_argument(
        "--cleanup-importance",
        type=int,
        default=2,
        help="Min importance for cleanup (default: 2)",
    )

    # ==================== config ====================
    config_parser = subparsers.add_parser(
        "config",
        help="Configuration management",
        description="View or modify MemPilot configuration.",
    )
    config_parser.add_argument(
        "--set",
        type=str,
        nargs=2,
        metavar=("KEY", "VALUE"),
        help="Set a configuration value",
    )
    config_parser.add_argument(
        "--get",
        type=str,
        metavar="KEY",
        help="Get a configuration value",
    )
    config_parser.add_argument(
        "--list",
        action="store_true",
        help="List all configuration values",
    )
    config_parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset configuration to defaults",
    )

    return parser


def cmd_add(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'add' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    from mempilot.core.memory import Memory

    content = " ".join(args.content)
    tags = [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags else []

    # Determine session
    session = args.session
    if not session:
        session = config.get("default_session", "default")

    memory = Memory(config)
    try:
        result = memory.add(
            content=content,
            session=session,
            tags=tags,
            importance=args.importance,
        )
        print(theme.success(f"Memory added successfully!"))
        print(f"  ID:         {theme.accent(result['id'])}")
        print(f"  Session:    {theme.session_style(result['session_name'])}")
        print(f"  Importance: {theme.importance(str(result['importance']), result['importance'])}")
        if result.get("tags"):
            tag_str = ", ".join(theme.tag_style(t) for t in result["tags"])
            print(f"  Tags:       {tag_str}")
        print(f"  Content:    {truncate_text(result['content'], 60)}")
        return 0
    except ValueError as e:
        print(theme.error(f"Error: {e}"))
        return 1


def cmd_search(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'search' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.memory import Memory

    query = " ".join(args.query)
    memory = Memory(config)

    results = memory.search(
        query=query,
        session=args.session,
        limit=args.limit,
    )

    if not results:
        print(theme.dim_text(f"No memories found matching: {query}"))
        return 0

    print(theme.header(f"Search results for: {query}"))
    print(f"Found {theme.accent(str(len(results)))} memories:\n")

    for i, mem in enumerate(results, 1):
        score = mem.get("_score", 0)
        imp = theme.importance("*" * mem["importance"], mem["importance"])
        content = truncate_text(mem["content"], 70)
        session = theme.session_style(mem.get("session_name", ""))
        tags_str = ""
        if mem.get("tags"):
            tags_str = " " + " ".join(theme.tag_style(f"[{t}]") for t in mem["tags"][:3])
        print(f"  {theme.accent(str(i))}. {imp} {content}{tags_str}")
        print(f"     {theme.dim_text(mem['id'][:16])}  {session}  score: {score:.2f}")
        print()

    return 0


def cmd_list(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'list' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.memory import Memory

    memory = Memory(config)
    results = memory.list(
        session=args.session,
        limit=args.limit,
        offset=args.offset,
        sort_by=args.sort,
        sort_order=args.order,
        tag=args.tag,
    )

    if not results:
        print(theme.dim_text("No memories found."))
        return 0

    if args.format == "json":
        import json
        print(json.dumps(results, indent=2, ensure_ascii=False, default=str))
        return 0

    if args.format == "compact":
        for mem in results:
            imp = theme.importance("*" * mem["importance"], mem["importance"])
            content = truncate_text(mem["content"], 80)
            print(f"  {imp} {content}")
        return 0

    # Table format (default)
    headers = ["#", "ID", "Session", "Importance", "Tags", "Content", "Created"]
    rows = []
    for i, mem in enumerate(results, 1):
        tags = ", ".join(mem.get("tags", [])) or "-"
        content = truncate_text(mem["content"], 40)
        created = mem["created_at"][:16] if mem.get("created_at") else "-"
        rows.append([
            str(i),
            mem["id"][:12],
            mem.get("session_name", "-"),
            str(mem["importance"]),
            tags,
            content,
            created,
        ])

    print(format_table(headers, rows))
    print(f"\n  Showing {len(results)} memories")
    return 0


def cmd_get(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'get' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.memory import Memory

    memory = Memory(config)
    mem = memory.get(args.memory_id)

    if not mem:
        print(theme.error(f"Memory not found: {args.memory_id}"))
        return 1

    print(theme.header("Memory Details"))
    print(f"  {theme.key('ID:')}         {theme.accent(mem['id'])}")
    print(f"  {theme.key('Session:')}    {theme.session_style(mem.get('session_name', '-'))}")
    print(f"  {theme.key('Importance:')} {theme.importance(str(mem['importance']), mem['importance'])}")
    print(f"  {theme.key('Accesses:')}   {theme.accent(str(mem['access_count']))}")
    print(f"  {theme.key('Created:')}    {mem['created_at']}")
    print(f"  {theme.key('Updated:')}    {mem['updated_at']}")
    if mem.get("tags"):
        tag_str = ", ".join(theme.tag_style(t) for t in mem["tags"])
        print(f"  {theme.key('Tags:')}       {tag_str}")
    print()
    print(theme.key("Content:"))
    print(f"  {mem['content']}")
    return 0


def cmd_update(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'update' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.memory import Memory

    memory = Memory(config)

    tags = None
    if args.tags is not None:
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]

    result = memory.update(
        memory_id=args.memory_id,
        content=args.content,
        tags=tags,
        importance=args.importance,
    )

    if not result:
        print(theme.error(f"Memory not found: {args.memory_id}"))
        return 1

    print(theme.success(f"Memory updated successfully!"))
    print(f"  ID: {theme.accent(result['id'])}")
    return 0


def cmd_delete(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'delete' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.memory import Memory

    memory = Memory(config)

    if not args.force:
        # Show the memory first
        mem = memory.get(args.memory_id)
        if mem:
            print(f"Deleting memory: {truncate_text(mem['content'], 60)}")
            try:
                confirm = input("Are you sure? [y/N] ").strip().lower()
                if confirm != "y":
                    print(theme.dim_text("Cancelled."))
                    return 0
            except EOFError:
                print(theme.dim_text("Cancelled."))
                return 0

    success = memory.delete(args.memory_id)
    if success:
        print(theme.success("Memory deleted successfully."))
        return 0
    else:
        print(theme.error(f"Memory not found: {args.memory_id}"))
        return 1


def cmd_session(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'session' command and its subcommands.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.session import SessionManager

    mgr = SessionManager(config)

    if args.session_command == "create":
        try:
            result = mgr.create(args.name, args.description)
            print(theme.success(f"Session created: {theme.session_style(result['name'])}"))
            if result.get("description"):
                print(f"  Description: {result['description']}")
            return 0
        except ValueError as e:
            print(theme.error(f"Error: {e}"))
            return 1

    elif args.session_command == "list":
        sessions = mgr.list()
        if not sessions:
            print(theme.dim_text("No sessions found."))
            return 0

        headers = ["Name", "Active", "Memories", "Description", "Created"]
        rows = []
        for s in sessions:
            active = "*" if s.get("is_active") else ""
            desc = truncate_text(s.get("description", "") or "-", 30)
            created = s["created_at"][:16] if s.get("created_at") else "-"
            rows.append([
                s["name"],
                active,
                str(s.get("memory_count", 0)),
                desc,
                created,
            ])
        print(format_table(headers, rows))
        return 0

    elif args.session_command == "switch":
        try:
            result = mgr.switch(args.name)
            print(theme.success(f"Switched to session: {theme.session_style(result['name'])}"))
            return 0
        except ValueError as e:
            print(theme.error(f"Error: {e}"))
            return 1

    elif args.session_command == "delete":
        try:
            success = mgr.delete(args.name)
            if success:
                print(theme.success(f"Session deleted: {args.name}"))
                return 0
            else:
                print(theme.error(f"Failed to delete session: {args.name}"))
                return 1
        except ValueError as e:
            print(theme.error(f"Error: {e}"))
            return 1

    elif args.session_command == "info":
        name = args.name
        if not name:
            active = mgr.get_active()
            if active:
                name = active["name"]
            else:
                print(theme.error("No active session."))
                return 1

        session = mgr.get(name)
        if not session:
            print(theme.error(f"Session not found: {name}"))
            return 1

        print(theme.header(f"Session: {theme.session_style(session['name'])}"))
        print(f"  {theme.key('ID:')}          {theme.accent(session['id'])}")
        print(f"  {theme.key('Active:')}      {theme.success('Yes') if session.get('is_active') else 'No'}")
        print(f"  {theme.key('Memories:')}    {theme.accent(str(session.get('memory_count', 0)))}")
        print(f"  {theme.key('Description:')} {session.get('description', '-')}")
        print(f"  {theme.key('Created:')}     {session['created_at']}")
        print(f"  {theme.key('Updated:')}     {session['updated_at']}")
        return 0

    else:
        print(theme.error("Please specify a session command. Use 'mempilot session --help'."))
        return 1


def cmd_tag(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'tag' command and its subcommands.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.storage import Storage

    storage = Storage(config)

    if args.tag_command == "list":
        tags = storage.list_tags()
        if not tags:
            print(theme.dim_text("No tags found."))
            return 0

        headers = ["Tag", "Count"]
        rows = [[t["tag"], str(t["count"])] for t in tags]
        print(format_table(headers, rows))
        print(f"\n  Total: {theme.accent(str(len(tags)))} tags")
        return 0

    elif args.tag_command == "memories":
        memories = storage.get_memories_by_tag(args.tag_name, limit=args.limit)
        if not memories:
            print(theme.dim_text(f"No memories found with tag: {args.tag_name}"))
            return 0

        print(theme.header(f"Memories tagged: {theme.tag_style(args.tag_name)}"))
        for i, mem in enumerate(memories, 1):
            imp = theme.importance("*" * mem["importance"], mem["importance"])
            content = truncate_text(mem["content"], 70)
            session = theme.session_style(mem.get("session_name", ""))
            print(f"  {theme.accent(str(i))}. {imp} {content}")
            print(f"     {theme.dim_text(mem['id'][:16])}  {session}")
        print(f"\n  Total: {theme.accent(str(len(memories)))} memories")
        return 0

    else:
        print(theme.error("Please specify a tag command. Use 'mempilot tag --help'."))
        return 1


def cmd_stats(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'stats' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.tui.dashboard import render_stats
    render_stats(config)
    return 0


def cmd_export(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'export' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.export import Exporter
    from mempilot.core.storage import Storage

    storage = Storage(config)
    exporter = Exporter(storage)

    try:
        if args.format == "json":
            result = exporter.export_json(
                session_name=args.session,
                output_path=args.output,
            )
        elif args.format == "markdown":
            result = exporter.export_markdown(
                session_name=args.session,
                output_path=args.output,
            )
        elif args.format == "csv":
            result = exporter.export_csv(
                session_name=args.session,
                output_path=args.output,
            )
        else:
            print(theme.error(f"Unsupported format: {args.format}"))
            return 1

        if args.output:
            print(theme.success(f"Exported to: {args.output}"))
        else:
            print(result)
        return 0

    except Exception as e:
        print(theme.error(f"Export failed: {e}"))
        return 1


def cmd_import(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'import' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.export import Importer
    from mempilot.core.storage import Storage

    storage = Storage(config)
    importer = Importer(storage)

    try:
        if args.format == "json":
            result = importer.import_json(args.input)
        elif args.format == "csv":
            result = importer.import_csv(args.input)
        elif args.format == "markdown":
            result = importer.import_markdown(args.input)
        else:
            print(theme.error(f"Unsupported format: {args.format}"))
            return 1

        print(theme.success("Import completed!"))
        print(f"  Memories imported: {theme.accent(str(result['imported_memories']))}")
        print(f"  Sessions imported: {theme.accent(str(result['imported_sessions']))}")
        if result.get("skipped", 0) > 0:
            print(f"  Skipped:           {theme.warning(str(result['skipped']))}")
        return 0

    except FileNotFoundError as e:
        print(theme.error(f"File not found: {e}"))
        return 1
    except Exception as e:
        print(theme.error(f"Import failed: {e}"))
        return 1


def cmd_dashboard(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'dashboard' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.tui.dashboard import Dashboard

    dashboard = Dashboard(config, theme_name=config.get("theme", "default"))
    dashboard.render(refresh=args.refresh)
    return 0


def cmd_consolidate(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'consolidate' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    from mempilot.core.memory import Memory

    memory = Memory(config)

    # Merge similar memories
    results = memory.consolidate(
        threshold=args.threshold,
        session=args.session,
    )

    if results:
        print(theme.success(f"Merged {len(results)} groups of similar memories:"))
        for r in results:
            print(f"  {theme.accent(r['merged_id'][:16])} - merged {r['merged_count']} memories")
    else:
        print(theme.dim_text("No similar memories found to merge."))

    # Cleanup old memories if requested
    if args.cleanup_days:
        deleted = memory.cleanup(
            days=args.cleanup_days,
            min_importance=args.cleanup_importance,
        )
        if deleted > 0:
            print(theme.success(f"Cleaned up {deleted} old memories."))
        else:
            print(theme.dim_text("No old memories to clean up."))

    return 0


def cmd_config(args: argparse.Namespace, config: Config, theme: Theme) -> int:
    """Handle the 'config' command.

    Args:
        args: Parsed command-line arguments.
        config: Configuration instance.
        theme: Theme instance.

    Returns:
        Exit code.
    """
    if args.set:
        key, value = args.set
        config.set(key, value)
        print(theme.success(f"Set {theme.key(key)} = {theme.accent(value)}"))
        return 0

    if args.get:
        value = config.get(args.get)
        if value is not None:
            print(f"{theme.key(args.get)} = {theme.accent(str(value))}")
        else:
            print(theme.dim_text(f"Key not found: {args.get}"))
        return 0

    if args.list:
        all_config = config.get_all()
        print(theme.header("MemPilot Configuration:"))
        for key, value in sorted(all_config.items()):
            print(f"  {theme.key(key + ':')} {theme.accent(str(value))}")
        return 0

    if args.reset:
        config.reset()
        print(theme.success("Configuration reset to defaults."))
        return 0

    # No subcommand - show current config
    return cmd_config(
        argparse.Namespace(set=None, get=None, list=True, reset=False),
        config,
        theme,
    )


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the MemPilot CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        Exit code (0 for success, non-zero for error).
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    config = Config()
    theme = Theme(config.get("theme", "default"))

    # Route to command handler
    handlers = {
        "add": cmd_add,
        "search": cmd_search,
        "list": cmd_list,
        "get": cmd_get,
        "update": cmd_update,
        "delete": cmd_delete,
        "session": cmd_session,
        "tag": cmd_tag,
        "stats": cmd_stats,
        "export": cmd_export,
        "import": cmd_import,
        "dashboard": cmd_dashboard,
        "consolidate": cmd_consolidate,
        "config": cmd_config,
    }

    handler = handlers.get(args.command)
    if handler:
        try:
            return handler(args, config, theme)
        except KeyboardInterrupt:
            print()
            return 0
        except Exception as e:
            print(theme.error(f"Unexpected error: {e}"))
            return 1
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())

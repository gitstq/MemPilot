# MemPilot

A lightweight AI Agent memory management and persistence engine.

Zero external dependencies - only Python 3.8+ standard library.

## Installation

```bash
pip install -e .
```

Or simply run directly:

```bash
python -m mempilot --help
```

## Quick Start

```bash
# Add a memory
mempilot add "Remember to review the pull request" --tags "work,review"

# Search memories
mempilot search "pull request"

# List all memories
mempilot list --format table

# Create a session
mempilot session create "project-alpha" --description "Alpha project memories"

# Switch session
mempilot session switch "project-alpha"

# View statistics
mempilot stats

# Open dashboard
mempilot dashboard

# Export to JSON
mempilot export --format json --output backup.json

# Import from JSON
mempilot import --format json --input backup.json
```

## Features

- SQLite backend storage
- Session-based memory management
- TF-IDF keyword search (pure Python)
- Tagging and categorization
- Auto importance scoring
- Memory consolidation
- TUI dashboard with ANSI colors
- JSON/Markdown/CSV import/export
- Statistics and analytics

## License

MIT

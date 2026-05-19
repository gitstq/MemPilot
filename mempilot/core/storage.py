"""SQLite storage engine for MemPilot.

Provides the persistence layer using SQLite for all memory, session,
and tag data. Handles database initialization, migrations, and
all CRUD operations.
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from mempilot.utils.config import Config
from mempilot.utils.helpers import generate_id, sanitize_input


class Storage:
    """SQLite-based storage engine for MemPilot.

    Manages all database operations including table creation,
    memory CRUD, session management, and tag operations.

    Attributes:
        config: Configuration instance.
        db_path: Path to the SQLite database file.
    """

    def __init__(self, config: Optional[Config] = None) -> None:
        """Initialize Storage with configuration.

        Args:
            config: Configuration instance. If None, creates a default one.
        """
        self.config = config or Config()
        self.db_path = self.config.get_db_path()
        self._conn: Optional[sqlite3.Connection] = None
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        """Get or create a database connection.

        Returns:
            SQLite connection object.
        """
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA foreign_keys=ON")
        return self._conn

    def _init_db(self) -> None:
        """Initialize database tables and indexes."""
        conn = self._get_conn()
        cursor = conn.cursor()

        # Sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                description TEXT DEFAULT '',
                is_active INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Memories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT DEFAULT '[]',
                importance INTEGER DEFAULT 3,
                metadata TEXT DEFAULT '{}',
                access_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
            )
        """)

        # Memory tags index table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memory_tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory_id TEXT NOT NULL,
                tag TEXT NOT NULL,
                UNIQUE(memory_id, tag),
                FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
            )
        """)

        # Search index table (for TF-IDF)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_index (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory_id TEXT NOT NULL,
                term TEXT NOT NULL,
                frequency INTEGER DEFAULT 1,
                UNIQUE(memory_id, term),
                FOREIGN KEY (memory_id) REFERENCES memories(id) ON DELETE CASCADE
            )
        """)

        # Create indexes
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_memories_session ON memories(session_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_memories_importance ON memories(importance DESC)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_memories_created ON memories(created_at DESC)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_memory_tags_tag ON memory_tags(tag)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_memory_tags_memory ON memory_tags(memory_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_search_term ON search_index(term)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_search_memory ON search_index(memory_id)"
        )

        # Create default session if none exists
        cursor.execute("SELECT COUNT(*) FROM sessions")
        if cursor.fetchone()[0] == 0:
            now = datetime.now().isoformat()
            default_id = generate_id("default", "sess")
            cursor.execute(
                "INSERT INTO sessions (id, name, description, is_active, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (default_id, "default", "Default session", 1, now, now),
            )

        conn.commit()

    def close(self) -> None:
        """Close the database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None

    # ==================== Session Operations ====================

    def create_session(self, name: str, description: str = "") -> Dict[str, Any]:
        """Create a new session.

        Args:
            name: Session name (must be unique).
            description: Session description.

        Returns:
            Dictionary with session data.

        Raises:
            ValueError: If a session with the same name already exists.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        name = sanitize_input(name)
        description = sanitize_input(description)

        # Check for duplicate name
        cursor.execute("SELECT id FROM sessions WHERE name = ?", (name,))
        if cursor.fetchone():
            raise ValueError(f"Session '{name}' already exists.")

        now = datetime.now().isoformat()
        session_id = generate_id(name, "sess")

        cursor.execute(
            "INSERT INTO sessions (id, name, description, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (session_id, name, description, now, now),
        )
        conn.commit()

        return {
            "id": session_id,
            "name": name,
            "description": description,
            "is_active": False,
            "created_at": now,
            "updated_at": now,
        }

    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all sessions.

        Returns:
            List of session dictionaries.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, name, description, is_active, created_at, updated_at "
            "FROM sessions ORDER BY updated_at DESC"
        )
        rows = cursor.fetchall()
        sessions = []
        for row in rows:
            sessions.append({
                "id": row["id"],
                "name": row["name"],
                "description": row["description"],
                "is_active": bool(row["is_active"]),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            })
        return sessions

    def get_session(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a session by name.

        Args:
            name: Session name.

        Returns:
            Session dictionary, or None if not found.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, name, description, is_active, created_at, updated_at "
            "FROM sessions WHERE name = ?",
            (name,),
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "name": row["name"],
            "description": row["description"],
            "is_active": bool(row["is_active"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def switch_session(self, name: str) -> Dict[str, Any]:
        """Switch to a session (set it as active).

        Args:
            name: Session name to switch to.

        Returns:
            The activated session dictionary.

        Raises:
            ValueError: If the session is not found.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        session = self.get_session(name)
        if not session:
            raise ValueError(f"Session '{name}' not found.")

        now = datetime.now().isoformat()

        # Deactivate all sessions
        cursor.execute("UPDATE sessions SET is_active = 0")
        # Activate the target session
        cursor.execute(
            "UPDATE sessions SET is_active = 1, updated_at = ? WHERE id = ?",
            (now, session["id"]),
        )
        conn.commit()

        session["is_active"] = True
        session["updated_at"] = now
        return session

    def get_active_session(self) -> Optional[Dict[str, Any]]:
        """Get the currently active session.

        Returns:
            Active session dictionary, or None if no active session.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, name, description, is_active, created_at, updated_at "
            "FROM sessions WHERE is_active = 1 LIMIT 1"
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "id": row["id"],
            "name": row["name"],
            "description": row["description"],
            "is_active": True,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def delete_session(self, name: str) -> bool:
        """Delete a session and all its memories.

        Args:
            name: Session name to delete.

        Returns:
            True if the session was deleted.

        Raises:
            ValueError: If trying to delete the last session.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        session = self.get_session(name)
        if not session:
            raise ValueError(f"Session '{name}' not found.")

        # Don't allow deleting the last session
        cursor.execute("SELECT COUNT(*) FROM sessions")
        count = cursor.fetchone()[0]
        if count <= 1:
            raise ValueError("Cannot delete the last session.")

        # Delete associated search index entries
        cursor.execute(
            "DELETE FROM search_index WHERE memory_id IN "
            "(SELECT id FROM memories WHERE session_id = ?)",
            (session["id"],),
        )

        # Delete associated tag entries
        cursor.execute(
            "DELETE FROM memory_tags WHERE memory_id IN "
            "(SELECT id FROM memories WHERE session_id = ?)",
            (session["id"],),
        )

        # Delete memories
        cursor.execute("DELETE FROM memories WHERE session_id = ?", (session["id"],))

        # Delete session
        cursor.execute("DELETE FROM sessions WHERE id = ?", (session["id"],))

        # If deleted session was active, activate default
        if session["is_active"]:
            cursor.execute(
                "UPDATE sessions SET is_active = 1 WHERE name = 'default' "
                "OR rowid = (SELECT MIN(rowid) FROM sessions)"
            )

        conn.commit()
        return True

    def get_session_memory_count(self, session_id: str) -> int:
        """Get the number of memories in a session.

        Args:
            session_id: Session ID.

        Returns:
            Number of memories.
        """
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM memories WHERE session_id = ?", (session_id,))
        return cursor.fetchone()[0]

    # ==================== Memory Operations ====================

    def add_memory(
        self,
        content: str,
        session_name: str = "default",
        tags: Optional[List[str]] = None,
        importance: int = 3,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add a new memory.

        Args:
            content: Memory content text.
            session_name: Session to add the memory to.
            tags: List of tag strings.
            importance: Importance score (1-10).
            metadata: Additional metadata dictionary.

        Returns:
            Dictionary with the created memory data.

        Raises:
            ValueError: If the session is not found.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        content = sanitize_input(content)
        tags = tags or []
        importance = max(1, min(10, importance))
        metadata = metadata or {}

        # Get or create session
        session = self.get_session(session_name)
        if not session:
            session = self.create_session(session_name)

        now = datetime.now().isoformat()
        memory_id = generate_id(content, "mem")

        # Insert memory
        cursor.execute(
            "INSERT INTO memories (id, session_id, content, tags, importance, "
            "metadata, access_count, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                memory_id,
                session["id"],
                content,
                json.dumps(tags, ensure_ascii=False),
                importance,
                json.dumps(metadata, ensure_ascii=False),
                0,
                now,
                now,
            ),
        )

        # Insert tags
        for tag in tags:
            tag = sanitize_input(tag)
            if tag:
                cursor.execute(
                    "INSERT OR IGNORE INTO memory_tags (memory_id, tag) VALUES (?, ?)",
                    (memory_id, tag),
                )

        # Build search index
        self._update_search_index(cursor, memory_id, content)

        conn.commit()

        return {
            "id": memory_id,
            "session_id": session["id"],
            "session_name": session_name,
            "content": content,
            "tags": tags,
            "importance": importance,
            "metadata": metadata,
            "access_count": 0,
            "created_at": now,
            "updated_at": now,
        }

    def get_memory(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get a memory by ID.

        Args:
            memory_id: Memory ID.

        Returns:
            Memory dictionary, or None if not found.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT m.*, s.name as session_name FROM memories m "
            "JOIN sessions s ON m.session_id = s.id WHERE m.id = ?",
            (memory_id,),
        )
        row = cursor.fetchone()
        if not row:
            return None

        # Increment access count
        cursor.execute(
            "UPDATE memories SET access_count = access_count + 1 WHERE id = ?",
            (memory_id,),
        )
        conn.commit()

        return self._row_to_memory(row)

    def search_memories(
        self,
        query: str,
        session_name: Optional[str] = None,
        limit: int = 10,
        min_score: float = 0.0,
    ) -> List[Dict[str, Any]]:
        """Search memories using keyword matching.

        Performs a simple keyword search on memory content.

        Args:
            query: Search query string.
            session_name: Optional session to restrict search to.
            limit: Maximum number of results.
            min_score: Minimum relevance score threshold.

        Returns:
            List of matching memory dictionaries, sorted by relevance.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        query = sanitize_input(query).lower()
        query_terms = query.split()

        if not query_terms:
            return []

        # Build WHERE clause
        conditions = []
        params: List[Any] = []

        for term in query_terms:
            conditions.append("m.content LIKE ?")
            params.append(f"%{term}%")

        where_clause = " AND ".join(conditions)

        if session_name:
            session = self.get_session(session_name)
            if session:
                where_clause += " AND m.session_id = ?"
                params.append(session["id"])

        sql = (
            f"SELECT m.*, s.name as session_name FROM memories m "
            f"JOIN sessions s ON m.session_id = s.id "
            f"WHERE {where_clause} "
            f"ORDER BY m.importance DESC, m.access_count DESC, m.created_at DESC "
            f"LIMIT ?"
        )
        params.append(limit)

        cursor.execute(sql, params)
        rows = cursor.fetchall()
        return [self._row_to_memory(row) for row in rows]

    def list_memories(
        self,
        session_name: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        tag: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """List memories with optional filtering and sorting.

        Args:
            session_name: Optional session name filter.
            limit: Maximum number of results.
            offset: Number of results to skip.
            sort_by: Field to sort by (created_at, importance, access_count).
            sort_order: Sort direction (asc, desc).
            tag: Optional tag filter.

        Returns:
            List of memory dictionaries.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        # Validate sort parameters
        valid_sort_fields = {"created_at", "importance", "access_count", "updated_at"}
        if sort_by not in valid_sort_fields:
            sort_by = "created_at"
        sort_order = "DESC" if sort_order.lower() == "desc" else "ASC"

        conditions = []
        params: List[Any] = []

        if session_name:
            session = self.get_session(session_name)
            if session:
                conditions.append("m.session_id = ?")
                params.append(session["id"])

        if tag:
            conditions.append(
                "m.id IN (SELECT memory_id FROM memory_tags WHERE tag = ?)"
            )
            params.append(tag)

        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        sql = (
            f"SELECT m.*, s.name as session_name FROM memories m "
            f"JOIN sessions s ON m.session_id = s.id "
            f"{where_clause} "
            f"ORDER BY m.{sort_by} {sort_order} "
            f"LIMIT ? OFFSET ?"
        )
        params.extend([limit, offset])

        cursor.execute(sql, params)
        rows = cursor.fetchall()
        return [self._row_to_memory(row) for row in rows]

    def update_memory(
        self,
        memory_id: str,
        content: Optional[str] = None,
        tags: Optional[List[str]] = None,
        importance: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        """Update an existing memory.

        Args:
            memory_id: Memory ID to update.
            content: New content (None to keep existing).
            tags: New tags (None to keep existing).
            importance: New importance (None to keep existing).

        Returns:
            Updated memory dictionary, or None if not found.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        # Check memory exists
        cursor.execute("SELECT id FROM memories WHERE id = ?", (memory_id,))
        if not cursor.fetchone():
            return None

        now = datetime.now().isoformat()
        updates = ["updated_at = ?"]
        params: List[Any] = [now]

        if content is not None:
            content = sanitize_input(content)
            updates.append("content = ?")
            params.append(content)
            # Rebuild search index
            self._update_search_index(cursor, memory_id, content)

        if tags is not None:
            updates.append("tags = ?")
            params.append(json.dumps(tags, ensure_ascii=False))
            # Update tag table
            cursor.execute("DELETE FROM memory_tags WHERE memory_id = ?", (memory_id,))
            for tag in tags:
                tag = sanitize_input(tag)
                if tag:
                    cursor.execute(
                        "INSERT OR IGNORE INTO memory_tags (memory_id, tag) VALUES (?, ?)",
                        (memory_id, tag),
                    )

        if importance is not None:
            importance = max(1, min(10, importance))
            updates.append("importance = ?")
            params.append(importance)

        params.append(memory_id)
        sql = f"UPDATE memories SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(sql, params)
        conn.commit()

        return self.get_memory(memory_id)

    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory by ID.

        Args:
            memory_id: Memory ID to delete.

        Returns:
            True if the memory was deleted.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM memories WHERE id = ?", (memory_id,))
        if not cursor.fetchone():
            return False

        # Delete associated data
        cursor.execute("DELETE FROM search_index WHERE memory_id = ?", (memory_id,))
        cursor.execute("DELETE FROM memory_tags WHERE memory_id = ?", (memory_id,))
        cursor.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
        conn.commit()
        return True

    def get_all_memories(self, session_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all memories, optionally filtered by session.

        Args:
            session_name: Optional session name filter.

        Returns:
            List of all memory dictionaries.
        """
        return self.list_memories(session_name=session_name, limit=100000)

    # ==================== Tag Operations ====================

    def list_tags(self) -> List[Dict[str, Any]]:
        """List all tags with their usage counts.

        Returns:
            List of tag dictionaries with 'tag' and 'count' keys.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT tag, COUNT(*) as count FROM memory_tags GROUP BY tag ORDER BY count DESC"
        )
        rows = cursor.fetchall()
        return [{"tag": row["tag"], "count": row["count"]} for row in rows]

    def get_memories_by_tag(self, tag: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get memories with a specific tag.

        Args:
            tag: Tag to filter by.
            limit: Maximum number of results.

        Returns:
            List of memory dictionaries with the given tag.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT m.*, s.name as session_name FROM memories m "
            "JOIN sessions s ON m.session_id = s.id "
            "JOIN memory_tags mt ON m.id = mt.memory_id "
            "WHERE mt.tag = ? "
            "ORDER BY m.created_at DESC LIMIT ?",
            (tag, limit),
        )
        rows = cursor.fetchall()
        return [self._row_to_memory(row) for row in rows]

    # ==================== Search Index Operations ====================

    def _update_search_index(
        self, cursor: sqlite3.Cursor, memory_id: str, content: str
    ) -> None:
        """Update the search index for a memory.

        Tokenizes the content and stores term frequencies.

        Args:
            cursor: Database cursor.
            memory_id: Memory ID.
            content: Memory content text.
        """
        from mempilot.utils.helpers import cjk_tokenize

        # Remove existing index entries
        cursor.execute("DELETE FROM search_index WHERE memory_id = ?", (memory_id,))

        # Tokenize and count term frequencies
        tokens = cjk_tokenize(content.lower())
        term_freq: Dict[str, int] = {}
        for token in tokens:
            term_freq[token] = term_freq.get(token, 0) + 1

        # Insert new index entries
        for term, freq in term_freq.items():
            cursor.execute(
                "INSERT OR REPLACE INTO search_index (memory_id, term, frequency) "
                "VALUES (?, ?, ?)",
                (memory_id, term, freq),
            )

    def get_search_index_stats(self) -> Dict[str, Any]:
        """Get statistics about the search index.

        Returns:
            Dictionary with index statistics.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(DISTINCT memory_id) FROM search_index")
        indexed_memories = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(DISTINCT term) FROM search_index")
        unique_terms = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM search_index")
        total_entries = cursor.fetchone()[0]

        return {
            "indexed_memories": indexed_memories,
            "unique_terms": unique_terms,
            "total_entries": total_entries,
        }

    # ==================== Statistics ====================

    def get_stats(self) -> Dict[str, Any]:
        """Get overall statistics about the memory store.

        Returns:
            Dictionary with various statistics.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        # Total memories
        cursor.execute("SELECT COUNT(*) FROM memories")
        total_memories = cursor.fetchone()[0]

        # Total sessions
        cursor.execute("SELECT COUNT(*) FROM sessions")
        total_sessions = cursor.fetchone()[0]

        # Total tags
        cursor.execute("SELECT COUNT(DISTINCT tag) FROM memory_tags")
        total_tags = cursor.fetchone()[0]

        # Average importance
        cursor.execute("SELECT AVG(importance) FROM memories")
        avg_importance = cursor.fetchone()[0] or 0.0

        # Memories per session
        cursor.execute(
            "SELECT s.name, COUNT(m.id) as count FROM sessions s "
            "LEFT JOIN memories m ON s.id = m.session_id "
            "GROUP BY s.id ORDER BY count DESC"
        )
        session_counts = {row["name"]: row["count"] for row in cursor.fetchall()}

        # Most used tags
        cursor.execute(
            "SELECT tag, COUNT(*) as count FROM memory_tags "
            "GROUP BY tag ORDER BY count DESC LIMIT 10"
        )
        top_tags = [{"tag": row["tag"], "count": row["count"]} for row in cursor.fetchall()]

        # Recent activity (memories created in last 7 days)
        cursor.execute(
            "SELECT COUNT(*) FROM memories WHERE created_at >= datetime('now', '-7 days')"
        )
        recent_memories = cursor.fetchone()[0]

        # Database size
        db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

        return {
            "total_memories": total_memories,
            "total_sessions": total_sessions,
            "total_tags": total_tags,
            "avg_importance": round(avg_importance, 2),
            "session_counts": session_counts,
            "top_tags": top_tags,
            "recent_memories": recent_memories,
            "db_size": db_size,
            "db_path": self.db_path,
        }

    # ==================== Consolidation ====================

    def find_similar_memories(
        self, threshold: float = 0.8, session_name: Optional[str] = None
    ) -> List[List[Dict[str, Any]]]:
        """Find groups of similar memories based on content overlap.

        Uses Jaccard similarity on search index terms.

        Args:
            threshold: Minimum similarity score to consider memories similar.
            session_name: Optional session to restrict search to.

        Returns:
            List of groups, where each group is a list of similar memories.
        """
        from mempilot.utils.helpers import calculate_similarity

        memories = self.get_all_memories(session_name)
        if len(memories) < 2:
            return []

        # Build term sets for each memory
        conn = self._get_conn()
        cursor = conn.cursor()

        memory_terms: Dict[str, set] = {}
        for mem in memories:
            cursor.execute(
                "SELECT term FROM search_index WHERE memory_id = ?", (mem["id"],)
            )
            terms = {row["term"] for row in cursor.fetchall()}
            memory_terms[mem["id"]] = terms

        # Find similar pairs using Union-Find
        parent = {mem["id"]: mem["id"] for mem in memories}

        def find(x: str) -> str:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: str, b: str) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        mem_ids = list(memory_terms.keys())
        for i in range(len(mem_ids)):
            for j in range(i + 1, len(mem_ids)):
                id_a, id_b = mem_ids[i], mem_ids[j]
                terms_a = memory_terms[id_a]
                terms_b = memory_terms[id_b]
                if not terms_a and not terms_b:
                    continue
                if not terms_a or not terms_b:
                    continue
                intersection = terms_a & terms_b
                union_size = terms_a | terms_b
                similarity = len(intersection) / len(union_size)
                if similarity >= threshold:
                    union(id_a, id_b)

        # Group by root
        groups: Dict[str, List[Dict[str, Any]]] = {}
        for mem in memories:
            root = find(mem["id"])
            if root not in groups:
                groups[root] = []
            groups[root].append(mem)

        # Return only groups with more than one memory
        return [g for g in groups.values() if len(g) > 1]

    def merge_memories(self, memory_ids: List[str]) -> Optional[Dict[str, Any]]:
        """Merge multiple memories into one.

        Combines content, merges tags, and keeps the highest importance.

        Args:
            memory_ids: List of memory IDs to merge.

        Returns:
            The merged memory dictionary, or None if merge failed.
        """
        if len(memory_ids) < 2:
            return None

        memories = []
        for mid in memory_ids:
            mem = self.get_memory(mid)
            if mem:
                memories.append(mem)

        if len(memories) < 2:
            return None

        # Sort by creation date to keep the oldest as the base
        memories.sort(key=lambda m: m["created_at"])
        base = memories[0]

        # Combine content
        combined_content = "\n---\n".join(m["content"] for m in memories)

        # Merge tags
        all_tags: list = []
        seen_tags = set()
        for m in memories:
            for tag in m.get("tags", []):
                if tag not in seen_tags:
                    all_tags.append(tag)
                    seen_tags.add(tag)

        # Max importance
        max_importance = max(m["importance"] for m in memories)

        # Update base memory
        result = self.update_memory(
            base["id"],
            content=combined_content,
            tags=all_tags,
            importance=max_importance,
        )

        # Delete other memories
        for m in memories[1:]:
            self.delete_memory(m["id"])

        return result

    def cleanup_old_memories(
        self, days: int = 90, min_importance: int = 2
    ) -> int:
        """Delete old memories below a certain importance threshold.

        Args:
            days: Age threshold in days.
            min_importance: Only delete memories with importance below this.

        Returns:
            Number of memories deleted.
        """
        conn = self._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM memories "
            "WHERE created_at < datetime('now', ?) AND importance < ?",
            (f"-{days} days", min_importance),
        )
        old_ids = [row["id"] for row in cursor.fetchall()]

        for mid in old_ids:
            self.delete_memory(mid)

        return len(old_ids)

    # ==================== Export/Import Helpers ====================

    def export_all_data(self) -> Dict[str, Any]:
        """Export all data from the database.

        Returns:
            Dictionary containing all sessions, memories, and tags.
        """
        sessions = self.list_sessions()
        memories = self.get_all_memories()
        tags = self.list_tags()

        return {
            "version": "1.0.0",
            "exported_at": datetime.now().isoformat(),
            "sessions": sessions,
            "memories": memories,
            "tags": tags,
        }

    # ==================== Internal Helpers ====================

    def _row_to_memory(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convert a database row to a memory dictionary.

        Args:
            row: SQLite row object.

        Returns:
            Memory dictionary.
        """
        tags = []
        try:
            tags = json.loads(row["tags"]) if row["tags"] else []
        except (json.JSONDecodeError, TypeError):
            tags = []

        metadata = {}
        try:
            metadata = json.loads(row["metadata"]) if row["metadata"] else {}
        except (json.JSONDecodeError, TypeError):
            metadata = {}

        return {
            "id": row["id"],
            "session_id": row["session_id"],
            "session_name": row["session_name"] if "session_name" in row.keys() else "",
            "content": row["content"],
            "tags": tags,
            "importance": row["importance"],
            "metadata": metadata,
            "access_count": row["access_count"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

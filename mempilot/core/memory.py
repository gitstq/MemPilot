"""Memory model and high-level operations for MemPilot.

Provides the Memory class that wraps storage operations with
business logic including auto-importance scoring and validation.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from mempilot.core.storage import Storage
from mempilot.utils.config import Config
from mempilot.utils.helpers import calculate_importance, sanitize_input


class Memory:
    """High-level memory management interface.

    Wraps the Storage layer with business logic for memory operations
    including automatic importance scoring, content validation,
    and structured memory management.

    Attributes:
        storage: Storage engine instance.
    """

    def __init__(self, config: Optional[Config] = None) -> None:
        """Initialize Memory manager.

        Args:
            config: Configuration instance. If None, creates a default one.
        """
        self.storage = Storage(config)

    def add(
        self,
        content: str,
        session: str = "default",
        tags: Optional[List[str]] = None,
        importance: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add a new memory with automatic importance scoring.

        Args:
            content: Memory content text.
            session: Session name to add memory to.
            tags: Optional list of tags.
            importance: Optional manual importance (1-10). Auto-calculated if None.
            metadata: Optional metadata dictionary.

        Returns:
            Created memory dictionary.

        Raises:
            ValueError: If content is empty.
        """
        content = sanitize_input(content)
        if not content:
            raise ValueError("Memory content cannot be empty.")

        # Auto-calculate importance if not provided
        if importance is None:
            importance = calculate_importance(content)

        return self.storage.add_memory(
            content=content,
            session_name=session,
            tags=tags,
            importance=importance,
            metadata=metadata,
        )

    def get(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get a memory by ID.

        Args:
            memory_id: Memory ID.

        Returns:
            Memory dictionary, or None if not found.
        """
        return self.storage.get_memory(memory_id)

    def search(
        self,
        query: str,
        session: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Search memories using TF-IDF scoring.

        Args:
            query: Search query string.
            session: Optional session to restrict search to.
            limit: Maximum number of results.

        Returns:
            List of matching memory dictionaries sorted by relevance.
        """
        from mempilot.core.search import SearchEngine

        engine = SearchEngine(self.storage)
        return engine.search(query, session_name=session, limit=limit)

    def update(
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
        return self.storage.update_memory(memory_id, content, tags, importance)

    def delete(self, memory_id: str) -> bool:
        """Delete a memory.

        Args:
            memory_id: Memory ID to delete.

        Returns:
            True if the memory was deleted.
        """
        return self.storage.delete_memory(memory_id)

    def list(
        self,
        session: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        tag: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """List memories with filtering and sorting.

        Args:
            session: Optional session name filter.
            limit: Maximum number of results.
            offset: Number of results to skip.
            sort_by: Field to sort by.
            sort_order: Sort direction (asc/desc).
            tag: Optional tag filter.

        Returns:
            List of memory dictionaries.
        """
        return self.storage.list_memories(
            session_name=session,
            limit=limit,
            offset=offset,
            sort_by=sort_by,
            sort_order=sort_order,
            tag=tag,
        )

    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics.

        Returns:
            Dictionary with memory statistics.
        """
        return self.storage.get_stats()

    def consolidate(
        self, threshold: float = 0.8, session: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Consolidate similar memories by merging them.

        Args:
            threshold: Similarity threshold for merging (0.0-1.0).
            session: Optional session to restrict consolidation to.

        Returns:
            List of merge result dictionaries.
        """
        similar_groups = self.storage.find_similar_memories(threshold, session)
        results = []
        for group in similar_groups:
            memory_ids = [m["id"] for m in group]
            merged = self.storage.merge_memories(memory_ids)
            if merged:
                results.append({
                    "merged_id": merged["id"],
                    "merged_count": len(group),
                    "merged_from": memory_ids,
                })
        return results

    def cleanup(self, days: int = 90, min_importance: int = 2) -> int:
        """Clean up old, low-importance memories.

        Args:
            days: Age threshold in days.
            min_importance: Only delete memories below this importance.

        Returns:
            Number of memories deleted.
        """
        return self.storage.cleanup_old_memories(days, min_importance)

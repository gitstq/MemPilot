"""Session management for MemPilot.

Provides the SessionManager class for creating, listing, switching,
and deleting memory sessions.
"""

from typing import Any, Dict, List, Optional

from mempilot.core.storage import Storage
from mempilot.utils.config import Config
from mempilot.utils.helpers import sanitize_input


class SessionManager:
    """Manages memory sessions.

    Sessions provide a way to organize memories into separate contexts.
    Each session has a name, description, and can be marked as active.

    Attributes:
        storage: Storage engine instance.
        config: Configuration instance.
    """

    def __init__(self, config: Optional[Config] = None) -> None:
        """Initialize SessionManager.

        Args:
            config: Configuration instance. If None, creates a default one.
        """
        self.config = config or Config()
        self.storage = Storage(self.config)

    def create(self, name: str, description: str = "") -> Dict[str, Any]:
        """Create a new session.

        Args:
            name: Session name (must be unique).
            description: Session description.

        Returns:
            Created session dictionary.

        Raises:
            ValueError: If name is empty or session already exists.
        """
        name = sanitize_input(name)
        if not name:
            raise ValueError("Session name cannot be empty.")
        description = sanitize_input(description)
        return self.storage.create_session(name, description)

    def list(self) -> List[Dict[str, Any]]:
        """List all sessions.

        Returns:
            List of session dictionaries.
        """
        sessions = self.storage.list_sessions()
        # Enrich with memory counts
        for session in sessions:
            session["memory_count"] = self.storage.get_session_memory_count(session["id"])
        return sessions

    def switch(self, name: str) -> Dict[str, Any]:
        """Switch to a session (set it as active).

        Args:
            name: Session name to switch to.

        Returns:
            The activated session dictionary.

        Raises:
            ValueError: If session is not found.
        """
        name = sanitize_input(name)
        session = self.storage.switch_session(name)
        # Update config with new default session
        self.config.set("default_session", name)
        return session

    def delete(self, name: str) -> bool:
        """Delete a session and all its memories.

        Args:
            name: Session name to delete.

        Returns:
            True if the session was deleted.

        Raises:
            ValueError: If session not found or it's the last session.
        """
        name = sanitize_input(name)
        return self.storage.delete_session(name)

    def get_active(self) -> Optional[Dict[str, Any]]:
        """Get the currently active session.

        Returns:
            Active session dictionary, or None.
        """
        session = self.storage.get_active_session()
        if session:
            session["memory_count"] = self.storage.get_session_memory_count(session["id"])
        return session

    def get(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a session by name.

        Args:
            name: Session name.

        Returns:
            Session dictionary, or None if not found.
        """
        session = self.storage.get_session(name)
        if session:
            session["memory_count"] = self.storage.get_session_memory_count(session["id"])
        return session

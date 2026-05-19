"""Configuration management for MemPilot.

Handles loading, saving, and accessing configuration settings.
Configuration is stored in a JSON file in the user's home directory.
"""

import json
import os
from typing import Any, Dict, Optional


DEFAULT_CONFIG = {
    "default_session": "default",
    "storage_path": "",
    "max_memories_per_session": 10000,
    "auto_consolidate": False,
    "consolidate_threshold": 0.8,
    "search_min_score": 0.1,
    "dashboard_refresh_rate": 2,
    "theme": "default",
    "db_name": "mempilot.db",
}


class Config:
    """Manages MemPilot configuration.

    Configuration is persisted to ~/.mempilot/config.json.
    Falls back to DEFAULT_CONFIG for any missing keys.

    Attributes:
        config_dir: Directory where config file is stored.
        config_path: Full path to the config file.
        data_dir: Directory where database and data files are stored.
    """

    def __init__(self, config_dir: Optional[str] = None) -> None:
        """Initialize Config with optional custom config directory.

        Args:
            config_dir: Custom directory for config files. Defaults to ~/.mempilot.
        """
        if config_dir:
            self.config_dir = config_dir
        else:
            home = os.path.expanduser("~")
            self.config_dir = os.path.join(home, ".mempilot")

        self.config_path = os.path.join(self.config_dir, "config.json")
        self.data_dir = os.path.join(self.config_dir, "data")
        self._config: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load configuration from disk, merging with defaults."""
        self._config = dict(DEFAULT_CONFIG)
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    user_config = json.load(f)
                self._config.update(user_config)
            except (json.JSONDecodeError, IOError) as e:
                print(f"[Config] Warning: Could not load config file: {e}")
                print("[Config] Using default configuration.")

        # Ensure data directory exists
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir, exist_ok=True)

    def _save(self) -> None:
        """Save current configuration to disk."""
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, exist_ok=True)
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"[Config] Warning: Could not save config file: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value.

        Args:
            key: Configuration key.
            default: Default value if key is not found.

        Returns:
            The configuration value, or default if not found.
        """
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value and persist to disk.

        Args:
            key: Configuration key.
            value: Configuration value.
        """
        self._config[key] = value
        self._save()

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration values.

        Returns:
            Dictionary of all configuration key-value pairs.
        """
        return dict(self._config)

    def get_db_path(self) -> str:
        """Get the full path to the SQLite database.

        Returns:
            Full path to the database file.
        """
        db_name = self._config.get("db_name", "mempilot.db")
        return os.path.join(self.data_dir, db_name)

    def reset(self) -> None:
        """Reset configuration to defaults and save."""
        self._config = dict(DEFAULT_CONFIG)
        self._save()

"""Tests for the Session management."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mempilot.core.session import SessionManager
from mempilot.utils.config import Config


class TestSession(unittest.TestCase):
    """Test cases for the SessionManager class."""

    @classmethod
    def setUpClass(cls):
        """Set up test database in a temporary directory."""
        cls.temp_dir = tempfile.mkdtemp()
        cls.config = Config(config_dir=cls.temp_dir)

    @classmethod
    def tearDownClass(cls):
        """Clean up temporary directory."""
        import shutil
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        """Create a fresh SessionManager for each test."""
        self.mgr = SessionManager(self.config)

    def test_create_session(self):
        """Test creating a new session."""
        result = self.mgr.create("test_session", "A test session")
        self.assertEqual(result["name"], "test_session")
        self.assertEqual(result["description"], "A test session")
        self.assertFalse(result["is_active"])

    def test_create_duplicate_session_raises(self):
        """Test that creating a duplicate session raises ValueError."""
        self.mgr.create("duplicate")
        with self.assertRaises(ValueError):
            self.mgr.create("duplicate")

    def test_create_empty_name_raises(self):
        """Test that creating a session with empty name raises ValueError."""
        with self.assertRaises(ValueError):
            self.mgr.create("")

    def test_list_sessions(self):
        """Test listing sessions."""
        self.mgr.create("session_a")
        self.mgr.create("session_b")

        sessions = self.mgr.list()
        names = [s["name"] for s in sessions]
        self.assertIn("session_a", names)
        self.assertIn("session_b", names)

    def test_switch_session(self):
        """Test switching active session."""
        self.mgr.create("switch_target")

        result = self.mgr.switch("switch_target")
        self.assertTrue(result["is_active"])
        self.assertEqual(result["name"], "switch_target")

    def test_switch_nonexistent_session_raises(self):
        """Test switching to a non-existent session raises ValueError."""
        with self.assertRaises(ValueError):
            self.mgr.switch("nonexistent")

    def test_get_active_session(self):
        """Test getting the active session."""
        active = self.mgr.get_active()
        self.assertIsNotNone(active)
        self.assertTrue(active["is_active"])

    def test_delete_session(self):
        """Test deleting a session."""
        self.mgr.create("deletable")

        success = self.mgr.delete("deletable")
        self.assertTrue(success)

        # Verify it's gone
        sessions = self.mgr.list()
        names = [s["name"] for s in sessions]
        self.assertNotIn("deletable", names)

    def test_delete_nonexistent_session_raises(self):
        """Test deleting a non-existent session raises ValueError."""
        with self.assertRaises(ValueError):
            self.mgr.delete("nonexistent")

    def test_delete_last_session_raises(self):
        """Test that deleting the last session raises ValueError."""
        # Get all sessions and delete all but one
        sessions = self.mgr.list()
        for s in sessions[1:]:
            self.mgr.delete(s["name"])

        # Try to delete the last one
        last_session = self.mgr.list()[0]
        with self.assertRaises(ValueError):
            self.mgr.delete(last_session["name"])

    def test_get_session(self):
        """Test getting a session by name."""
        self.mgr.create("gettable", "Description here")

        session = self.mgr.get("gettable")
        self.assertIsNotNone(session)
        self.assertEqual(session["name"], "gettable")
        self.assertEqual(session["description"], "Description here")

    def test_get_nonexistent_session(self):
        """Test getting a non-existent session returns None."""
        result = self.mgr.get("nonexistent")
        self.assertIsNone(result)

    def test_session_memory_count(self):
        """Test that session listing includes memory counts."""
        from mempilot.core.memory import Memory

        self.mgr.create("counted_session")
        mem = Memory(self.config)
        mem.add("Memory in counted session", session="counted_session")
        mem.add("Another memory", session="counted_session")

        session = self.mgr.get("counted_session")
        self.assertEqual(session["memory_count"], 2)


if __name__ == "__main__":
    unittest.main()

"""Tests for the SQLite storage engine."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mempilot.core.storage import Storage
from mempilot.utils.config import Config


class TestStorage(unittest.TestCase):
    """Test cases for the Storage class."""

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
        """Create a fresh Storage instance for each test."""
        self.storage = Storage(self.config)

    def test_db_created(self):
        """Test that the database file is created."""
        self.assertTrue(os.path.exists(self.storage.db_path))

    def test_default_session_exists(self):
        """Test that a default session is created automatically."""
        sessions = self.storage.list_sessions()
        names = [s["name"] for s in sessions]
        self.assertIn("default", names)

    def test_create_session(self):
        """Test session creation."""
        session = self.storage.create_session("test", "Test description")
        self.assertEqual(session["name"], "test")
        self.assertEqual(session["description"], "Test description")

    def test_create_duplicate_session(self):
        """Test that duplicate session creation raises ValueError."""
        self.storage.create_session("dup")
        with self.assertRaises(ValueError):
            self.storage.create_session("dup")

    def test_get_session(self):
        """Test getting a session by name."""
        self.storage.create_session("gettable")
        session = self.storage.get_session("gettable")
        self.assertIsNotNone(session)
        self.assertEqual(session["name"], "gettable")

    def test_get_nonexistent_session(self):
        """Test getting a non-existent session returns None."""
        session = self.storage.get_session("nonexistent")
        self.assertIsNone(session)

    def test_switch_session(self):
        """Test switching active session."""
        self.storage.create_session("switch_target")
        result = self.storage.switch_session("switch_target")
        self.assertTrue(result["is_active"])

        # Verify old session is deactivated
        old = self.storage.get_session("default")
        self.assertFalse(old["is_active"])

    def test_delete_session(self):
        """Test session deletion."""
        self.storage.create_session("deletable")
        success = self.storage.delete_session("deletable")
        self.assertTrue(success)
        self.assertIsNone(self.storage.get_session("deletable"))

    def test_add_memory(self):
        """Test adding a memory."""
        result = self.storage.add_memory("Test content", session_name="default")
        self.assertIsNotNone(result)
        self.assertIn("id", result)
        self.assertEqual(result["content"], "Test content")

    def test_add_memory_with_tags(self):
        """Test adding a memory with tags."""
        result = self.storage.add_memory(
            "Content", session_name="default", tags=["tag1", "tag2"]
        )
        self.assertEqual(result["tags"], ["tag1", "tag2"])

    def test_get_memory(self):
        """Test getting a memory by ID."""
        added = self.storage.add_memory("Get content")
        result = self.storage.get_memory(added["id"])
        self.assertIsNotNone(result)
        self.assertEqual(result["content"], "Get content")

    def test_get_nonexistent_memory(self):
        """Test getting a non-existent memory returns None."""
        result = self.storage.get_memory("nonexistent")
        self.assertIsNone(result)

    def test_search_memories(self):
        """Test basic memory search."""
        self.storage.add_memory("Python programming")
        self.storage.add_memory("JavaScript development")
        results = self.storage.search_memories("Python")
        self.assertGreater(len(results), 0)

    def test_list_memories(self):
        """Test listing memories."""
        self.storage.add_memory("List item 1")
        self.storage.add_memory("List item 2")
        results = self.storage.list_memories(limit=10)
        self.assertGreaterEqual(len(results), 2)

    def test_update_memory(self):
        """Test updating a memory."""
        added = self.storage.add_memory("Original")
        updated = self.storage.update_memory(added["id"], content="Updated")
        self.assertEqual(updated["content"], "Updated")

    def test_delete_memory(self):
        """Test deleting a memory."""
        added = self.storage.add_memory("Deletable")
        success = self.storage.delete_memory(added["id"])
        self.assertTrue(success)
        self.assertIsNone(self.storage.get_memory(added["id"]))

    def test_list_tags(self):
        """Test listing tags."""
        self.storage.add_memory("Content", tags=["alpha", "beta"])
        self.storage.add_memory("Content 2", tags=["beta", "gamma"])

        tags = self.storage.list_tags()
        tag_names = [t["tag"] for t in tags]
        self.assertIn("alpha", tag_names)
        self.assertIn("beta", tag_names)
        self.assertIn("gamma", tag_names)

    def test_get_memories_by_tag(self):
        """Test getting memories by tag."""
        self.storage.add_memory("Tagged content", tags=["searchtag"])
        self.storage.add_memory("Other content", tags=["other"])

        results = self.storage.get_memories_by_tag("searchtag")
        self.assertGreater(len(results), 0)
        for r in results:
            self.assertIn("searchtag", r["tags"])

    def test_get_stats(self):
        """Test getting statistics."""
        self.storage.add_memory("Stat content")
        stats = self.storage.get_stats()
        self.assertIn("total_memories", stats)
        self.assertIn("total_sessions", stats)
        self.assertGreaterEqual(stats["total_memories"], 1)

    def test_export_all_data(self):
        """Test exporting all data."""
        self.storage.add_memory("Export content", tags=["export"])
        data = self.storage.export_all_data()
        self.assertIn("version", data)
        self.assertIn("memories", data)
        self.assertIn("sessions", data)
        self.assertGreater(len(data["memories"]), 0)

    def test_merge_memories(self):
        """Test merging memories."""
        m1 = self.storage.add_memory("First part", tags=["a"])
        m2 = self.storage.add_memory("Second part", tags=["b"])

        merged = self.storage.merge_memories([m1["id"], m2["id"]])
        self.assertIsNotNone(merged)
        self.assertIn("First part", merged["content"])
        self.assertIn("Second part", merged["content"])
        self.assertIn("a", merged["tags"])
        self.assertIn("b", merged["tags"])

        # Verify the second memory is deleted
        self.assertIsNone(self.storage.get_memory(m2["id"]))

    def test_search_index(self):
        """Test that search index is built on memory add."""
        result = self.storage.add_memory("Python programming tutorial")
        stats = self.storage.get_search_index_stats()
        self.assertGreater(stats["indexed_memories"], 0)

    def test_session_memory_count(self):
        """Test getting memory count for a session."""
        session = self.storage.create_session("count_session")
        self.storage.add_memory("C1", session_name="count_session")
        self.storage.add_memory("C2", session_name="count_session")

        count = self.storage.get_session_memory_count(session["id"])
        self.assertEqual(count, 2)


if __name__ == "__main__":
    unittest.main()

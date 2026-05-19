"""Tests for the Memory model and operations."""

import os
import sys
import tempfile
import unittest

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mempilot.core.memory import Memory
from mempilot.utils.config import Config


class TestMemory(unittest.TestCase):
    """Test cases for the Memory class."""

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
        """Create a fresh Memory instance for each test."""
        self.memory = Memory(self.config)

    def test_add_memory(self):
        """Test adding a basic memory."""
        result = self.memory.add("Test memory content")
        self.assertIsNotNone(result)
        self.assertIn("id", result)
        self.assertEqual(result["content"], "Test memory content")
        self.assertEqual(result["session_name"], "default")
        self.assertIsInstance(result["importance"], int)
        self.assertGreaterEqual(result["importance"], 1)
        self.assertLessEqual(result["importance"], 10)

    def test_add_memory_with_tags(self):
        """Test adding a memory with tags."""
        result = self.memory.add(
            "Tagged memory",
            tags=["python", "test"],
        )
        self.assertEqual(result["tags"], ["python", "test"])

    def test_add_memory_with_session(self):
        """Test adding a memory to a specific session."""
        result = self.memory.add(
            "Session memory",
            session="test_session",
        )
        self.assertEqual(result["session_name"], "test_session")

    def test_add_memory_manual_importance(self):
        """Test adding a memory with manual importance."""
        result = self.memory.add("Important memory", importance=8)
        self.assertEqual(result["importance"], 8)

    def test_add_memory_importance_clamping(self):
        """Test that importance is clamped to 1-10 range."""
        result_high = self.memory.add("High importance", importance=15)
        self.assertEqual(result_high["importance"], 10)

        result_low = self.memory.add("Low importance", importance=-5)
        self.assertEqual(result_low["importance"], 1)

    def test_add_empty_memory_raises(self):
        """Test that adding empty content raises ValueError."""
        with self.assertRaises(ValueError):
            self.memory.add("")

    def test_get_memory(self):
        """Test retrieving a memory by ID."""
        added = self.memory.add("Gettable memory")
        retrieved = self.memory.get(added["id"])
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["content"], "Gettable memory")

    def test_get_nonexistent_memory(self):
        """Test retrieving a non-existent memory returns None."""
        result = self.memory.get("nonexistent_id")
        self.assertIsNone(result)

    def test_update_memory_content(self):
        """Test updating memory content."""
        added = self.memory.add("Original content")
        updated = self.memory.update(added["id"], content="Updated content")
        self.assertIsNotNone(updated)
        self.assertEqual(updated["content"], "Updated content")

    def test_update_memory_tags(self):
        """Test updating memory tags."""
        added = self.memory.add("Tagged content", tags=["old_tag"])
        updated = self.memory.update(added["id"], tags=["new_tag1", "new_tag2"])
        self.assertEqual(updated["tags"], ["new_tag1", "new_tag2"])

    def test_update_memory_importance(self):
        """Test updating memory importance."""
        added = self.memory.add("Content")
        updated = self.memory.update(added["id"], importance=9)
        self.assertEqual(updated["importance"], 9)

    def test_update_nonexistent_memory(self):
        """Test updating a non-existent memory returns None."""
        result = self.memory.update("nonexistent_id", content="New")
        self.assertIsNone(result)

    def test_delete_memory(self):
        """Test deleting a memory."""
        added = self.memory.add("Deletable memory")
        success = self.memory.delete(added["id"])
        self.assertTrue(success)
        # Verify it's gone
        retrieved = self.memory.get(added["id"])
        self.assertIsNone(retrieved)

    def test_delete_nonexistent_memory(self):
        """Test deleting a non-existent memory returns False."""
        success = self.memory.delete("nonexistent_id")
        self.assertFalse(success)

    def test_list_memories(self):
        """Test listing memories."""
        self.memory.add("Memory 1")
        self.memory.add("Memory 2")
        self.memory.add("Memory 3")

        results = self.memory.list(limit=10)
        self.assertGreaterEqual(len(results), 3)

    def test_list_memories_with_limit(self):
        """Test listing memories with limit."""
        self.memory.add("Memory 1")
        self.memory.add("Memory 2")

        results = self.memory.list(limit=1)
        self.assertEqual(len(results), 1)

    def test_list_memories_by_session(self):
        """Test listing memories filtered by session."""
        self.memory.add("Default memory", session="default")
        self.memory.add("Custom memory", session="custom_session")

        results = self.memory.list(session="custom_session")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["content"], "Custom memory")

    def test_list_memories_sort_by_importance(self):
        """Test listing memories sorted by importance."""
        self.memory.add("Low importance", importance=1)
        self.memory.add("High importance", importance=9)

        results = self.memory.list(sort_by="importance", sort_order="desc")
        self.assertGreaterEqual(results[0]["importance"], results[-1]["importance"])

    def test_search_memories(self):
        """Test searching memories."""
        self.memory.add("Python programming tutorial")
        self.memory.add("JavaScript web development")
        self.memory.add("Python data science guide")

        results = self.memory.search("Python")
        self.assertGreaterEqual(len(results), 2)

    def test_search_memories_in_session(self):
        """Test searching memories within a session."""
        self.memory.add("Python in session A", session="session_a")
        self.memory.add("Python in session B", session="session_b")

        results = self.memory.search("Python", session="session_a")
        self.assertEqual(len(results), 1)

    def test_consolidate(self):
        """Test memory consolidation."""
        # Add very similar memories
        self.memory.add("The quick brown fox jumps over the lazy dog")
        self.memory.add("The quick brown fox jumps over the lazy cat")

        results = self.memory.consolidate(threshold=0.5)
        # May or may not merge depending on threshold
        self.assertIsInstance(results, list)

    def test_cleanup(self):
        """Test memory cleanup."""
        # This test verifies cleanup runs without error
        deleted = self.memory.cleanup(days=365, min_importance=1)
        self.assertIsInstance(deleted, int)
        self.assertGreaterEqual(deleted, 0)

    def test_get_stats(self):
        """Test getting statistics."""
        self.memory.add("Stat memory 1")
        self.memory.add("Stat memory 2")

        stats = self.memory.get_stats()
        self.assertIn("total_memories", stats)
        self.assertIn("total_sessions", stats)
        self.assertIn("total_tags", stats)
        self.assertGreaterEqual(stats["total_memories"], 2)


if __name__ == "__main__":
    unittest.main()

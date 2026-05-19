"""Tests for the TF-IDF search engine."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mempilot.core.search import SearchEngine
from mempilot.core.storage import Storage
from mempilot.utils.config import Config


class TestSearch(unittest.TestCase):
    """Test cases for the SearchEngine class."""

    @classmethod
    def setUpClass(cls):
        """Set up test database with sample memories."""
        cls.temp_dir = tempfile.mkdtemp()
        cls.config = Config(config_dir=cls.temp_dir)
        cls.storage = Storage(cls.config)

        # Add sample memories
        cls.storage.add_memory(
            "Python is a popular programming language for web development",
            session_name="default",
            tags=["python", "web"],
        )
        cls.storage.add_memory(
            "JavaScript is essential for frontend web development",
            session_name="default",
            tags=["javascript", "web"],
        )
        cls.storage.add_memory(
            "Machine learning with Python and neural networks",
            session_name="default",
            tags=["python", "ml"],
        )
        cls.storage.add_memory(
            "Database design patterns for scalable applications",
            session_name="default",
            tags=["database", "architecture"],
        )
        cls.storage.add_memory(
            "Python async programming with asyncio and coroutines",
            session_name="default",
            tags=["python", "async"],
        )

    @classmethod
    def tearDownClass(cls):
        """Clean up temporary directory."""
        import shutil
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        """Create a fresh SearchEngine for each test."""
        self.engine = SearchEngine(self.storage)

    def test_search_basic(self):
        """Test basic keyword search."""
        results = self.engine.search("Python")
        self.assertGreater(len(results), 0)

    def test_search_specific(self):
        """Test search with specific terms."""
        results = self.engine.search("JavaScript frontend")
        self.assertGreater(len(results), 0)
        # The JavaScript result should rank high
        contents = [r["content"].lower() for r in results]
        has_js = any("javascript" in c for c in contents)
        self.assertTrue(has_js)

    def test_search_no_results(self):
        """Test search with terms that don't match anything."""
        results = self.engine.search("xyznonexistent123")
        self.assertEqual(len(results), 0)

    def test_search_empty_query(self):
        """Test search with empty query returns empty list."""
        results = self.engine.search("")
        self.assertEqual(len(results), 0)

    def test_search_with_limit(self):
        """Test search result limit."""
        results = self.engine.search("Python", limit=2)
        self.assertLessEqual(len(results), 2)

    def test_search_with_session_filter(self):
        """Test search restricted to a session."""
        # Add a memory to a different session
        self.storage.add_memory(
            "Rust programming language for systems",
            session_name="rust_session",
        )

        results = self.engine.search("programming", session_name="rust_session")
        self.assertEqual(len(results), 1)
        self.assertIn("Rust", results[0]["content"])

    def test_search_scores(self):
        """Test that search results have relevance scores."""
        results = self.engine.search("Python web")
        for result in results:
            self.assertIn("_score", result)
            self.assertIsInstance(result["_score"], float)
            self.assertGreater(result["_score"], 0)

    def test_search_ranking(self):
        """Test that more relevant results rank higher."""
        results = self.engine.search("machine learning Python")
        if len(results) >= 2:
            # First result should have a higher or equal score
            self.assertGreaterEqual(results[0]["_score"], results[-1]["_score"])

    def test_get_similar(self):
        """Test finding similar memories."""
        # Get a memory about Python web
        memories = self.storage.list_memories(limit=100)
        python_web = None
        for m in memories:
            if "Python" in m["content"] and "web" in m["content"]:
                python_web = m
                break

        if python_web:
            similar = self.engine.get_similar(python_web["id"], limit=3)
            self.assertIsInstance(similar, list)
            for s in similar:
                self.assertIn("_similarity", s)

    def test_suggest_tags(self):
        """Test tag suggestion."""
        suggestions = self.engine.suggest_tags(
            "Python web development with Django and Flask",
            limit=5,
        )
        self.assertIsInstance(suggestions, list)
        self.assertGreater(len(suggestions), 0)


if __name__ == "__main__":
    unittest.main()

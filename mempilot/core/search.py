"""TF-IDF search engine for MemPilot.

Implements a pure Python TF-IDF (Term Frequency-Inverse Document Frequency)
search engine for semantic-like keyword search without external dependencies.
"""

import math
import sqlite3
from typing import Any, Dict, List, Optional, Set, Tuple

from mempilot.core.storage import Storage
from mempilot.utils.helpers import cjk_tokenize


class SearchEngine:
    """TF-IDF based search engine.

    Provides keyword search with relevance scoring using TF-IDF
    algorithm implemented in pure Python.

    Attributes:
        storage: Storage engine instance.
    """

    def __init__(self, storage: Storage) -> None:
        """Initialize SearchEngine.

        Args:
            storage: Storage engine instance.
        """
        self.storage = storage

    def search(
        self,
        query: str,
        session_name: Optional[str] = None,
        limit: int = 10,
        min_score: float = 0.0,
    ) -> List[Dict[str, Any]]:
        """Search memories using TF-IDF scoring.

        Args:
            query: Search query string.
            session_name: Optional session to restrict search to.
            limit: Maximum number of results.
            min_score: Minimum TF-IDF score threshold.

        Returns:
            List of memory dictionaries sorted by relevance score (descending).
        """
        if not query or not query.strip():
            return []

        # Tokenize query
        query_tokens = cjk_tokenize(query.lower())
        if not query_tokens:
            return []

        # Get candidate memories
        candidates = self.storage.list_memories(
            session_name=session_name, limit=10000
        )
        if not candidates:
            return []

        # Build term frequency data for all candidate memories
        memory_terms: Dict[str, Dict[str, int]] = {}
        all_doc_ids: List[str] = []

        conn = self.storage._get_conn()
        cursor = conn.cursor()

        for mem in candidates:
            doc_id = mem["id"]
            all_doc_ids.append(doc_id)
            cursor.execute(
                "SELECT term, frequency FROM search_index WHERE memory_id = ?",
                (doc_id,),
            )
            term_freq: Dict[str, int] = {}
            for row in cursor.fetchall():
                term_freq[row["term"]] = row["frequency"]
            memory_terms[doc_id] = term_freq

        # Calculate IDF for each query term
        num_docs = len(all_doc_ids)
        idf_scores: Dict[str, float] = {}
        for term in set(query_tokens):
            doc_freq = sum(
                1 for terms in memory_terms.values() if term in terms
            )
            # IDF formula: log((N - df + 0.5) / (df + 0.5) + 1)
            # Using smoothed version to avoid division by zero
            idf_scores[term] = math.log((num_docs - doc_freq + 0.5) / (doc_freq + 0.5) + 1)

        # Calculate TF-IDF score for each candidate
        scored_results: List[Tuple[float, Dict[str, Any]]] = []
        for mem in candidates:
            doc_id = mem["id"]
            terms = memory_terms.get(doc_id, {})

            # Calculate max term frequency for normalization
            max_tf = max(terms.values()) if terms else 1

            score = 0.0
            for term in query_tokens:
                if term in terms:
                    # Normalized TF
                    tf = 0.5 + 0.5 * (terms[term] / max_tf)
                    idf = idf_scores.get(term, 0.0)
                    score += tf * idf

            # Skip memories with zero relevance score
            if score <= 0:
                continue

            # Boost by importance
            score *= (1.0 + mem["importance"] * 0.1)

            if score >= min_score:
                mem_copy = dict(mem)
                mem_copy["_score"] = round(score, 4)
                scored_results.append((score, mem_copy))

        # Sort by score descending
        scored_results.sort(key=lambda x: x[0], reverse=True)

        # Return top results
        return [item[1] for item in scored_results[:limit]]

    def get_similar(
        self, memory_id: str, limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Find memories similar to a given memory.

        Uses TF-IDF cosine similarity.

        Args:
            memory_id: ID of the reference memory.
            limit: Maximum number of similar memories.

        Returns:
            List of similar memory dictionaries with similarity scores.
        """
        # Get the reference memory's terms
        conn = self.storage._get_conn()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT term, frequency FROM search_index WHERE memory_id = ?",
            (memory_id,),
        )
        ref_terms: Dict[str, int] = {}
        for row in cursor.fetchall():
            ref_terms[row["term"]] = row["frequency"]

        if not ref_terms:
            return []

        # Get all other memories' terms
        cursor.execute(
            "SELECT memory_id, term, frequency FROM search_index "
            "WHERE memory_id != ?",
            (memory_id,),
        )
        memory_term_data: Dict[str, Dict[str, int]] = {}
        for row in cursor.fetchall():
            mid = row["memory_id"]
            if mid not in memory_term_data:
                memory_term_data[mid] = {}
            memory_term_data[mid][row["term"]] = row["frequency"]

        # Calculate cosine similarity
        ref_norm = math.sqrt(sum(v * v for v in ref_terms.values()))
        if ref_norm == 0:
            return []

        results: List[Tuple[float, str]] = []
        for mid, terms in memory_term_data.items():
            # Dot product
            dot_product = sum(
                ref_terms.get(t, 0) * terms.get(t, 0)
                for t in set(ref_terms) & set(terms)
            )
            other_norm = math.sqrt(sum(v * v for v in terms.values()))
            if other_norm == 0:
                continue
            similarity = dot_product / (ref_norm * other_norm)
            results.append((similarity, mid))

        results.sort(key=lambda x: x[0], reverse=True)

        # Fetch full memory data
        similar_memories = []
        for score, mid in results[:limit]:
            mem = self.storage.get_memory(mid)
            if mem:
                mem["_similarity"] = round(score, 4)
                similar_memories.append(mem)

        return similar_memories

    def suggest_tags(self, content: str, limit: int = 5) -> List[str]:
        """Suggest tags based on content analysis.

        Extracts significant terms from content that could serve as tags.

        Args:
            content: Content text to analyze.
            limit: Maximum number of tag suggestions.

        Returns:
            List of suggested tag strings.
        """
        tokens = cjk_tokenize(content.lower())
        if not tokens:
            return []

        # Count term frequencies
        term_freq: Dict[str, int] = {}
        for t in tokens:
            term_freq[t] = term_freq.get(t, 0) + 1

        # Get document frequencies from the search index
        conn = self.storage._get_conn()
        cursor = conn.cursor()

        suggestions = []
        for term, freq in sorted(term_freq.items(), key=lambda x: x[1], reverse=True):
            cursor.execute(
                "SELECT COUNT(DISTINCT memory_id) FROM search_index WHERE term = ?",
                (term,),
            )
            doc_freq = cursor.fetchone()[0]

            # Prefer terms that appear frequently in this doc
            # but not too commonly across all docs
            if doc_freq == 0:
                idf = 1.0
            else:
                cursor.execute("SELECT COUNT(*) FROM memories")
                num_docs = cursor.fetchone()[0]
                idf = math.log(num_docs / doc_freq + 1)

            score = freq * idf
            suggestions.append((term, score))

        # Sort by score and return top terms
        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [s[0] for s in suggestions[:limit]]

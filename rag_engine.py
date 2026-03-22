import sys
sys.path.insert(0, r"C:\pkgs")  # packages installed here due to Windows path-length limit

import os
import json
import sqlite3
import numpy as np
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
import ollama

DB_PATH = "db/embeddings.db"
KNOWLEDGE_BASE_DIR = "knowledge_base"


class RAGEngine:
    """
    A lightweight Retrieval-Augmented Generation engine.

    Flow:
      load_and_index()  → reads .md files → chunks → embeds → stores in SQLite
      answer(query)     → embeds query → finds similar chunks → asks LLM → returns reply
    """

    def __init__(self, embed_model_name: str = "all-MiniLM-L6-v2", llm_model: str = "llama3.2:1b"):
        print("[RAGEngine] Loading embedding model...")
        self.embed_model = SentenceTransformer(embed_model_name)
        self.llm_model = llm_model
        self.cache: dict = {}          # query → (answer, sources)
        os.makedirs("db", exist_ok=True)
        self._init_db()
        print("[RAGEngine] Ready!")

    # ─────────────────────────────────────────────────────────────
    # Private helpers
    # ─────────────────────────────────────────────────────────────

    def _init_db(self):
        """Create the embeddings table if it does not exist."""
        conn = sqlite3.connect(DB_PATH)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS embeddings (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                source    TEXT,
                text      TEXT,
                embedding TEXT
            )
        """)
        conn.commit()
        conn.close()

    def _cosine_similarity(self, v1: list, v2: list) -> float:
        """Return cosine similarity between two vectors (range −1 to 1)."""
        a, b = np.array(v1), np.array(v2)
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        return float(np.dot(a, b) / denom) if denom > 0 else 0.0

    # ─────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────

    def load_and_index(self):
        """
        Read all .md files from the knowledge base, chunk them,
        compute embeddings, and persist to SQLite.
        Call this once at startup (or when knowledge base changes).
        """
        # Load raw documents
        docs = []
        for fname in os.listdir(KNOWLEDGE_BASE_DIR):
            if fname.endswith(".md"):
                path = os.path.join(KNOWLEDGE_BASE_DIR, fname)
                with open(path, "r", encoding="utf-8") as f:
                    docs.append({"filename": fname, "content": f.read()})

        print(f"[RAGEngine] Loaded {len(docs)} documents.")

        # Chunk documents
        splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
        chunks = []
        for doc in docs:
            for chunk_text in splitter.split_text(doc["content"]):
                chunks.append({"source": doc["filename"], "text": chunk_text})

        print(f"[RAGEngine] Created {len(chunks)} chunks. Embedding now...")

        # Embed and store
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM embeddings")           # fresh index every time
        for i, chunk in enumerate(chunks):
            emb = self.embed_model.encode(chunk["text"]).tolist()
            conn.execute(
                "INSERT INTO embeddings (source, text, embedding) VALUES (?, ?, ?)",
                (chunk["source"], chunk["text"], json.dumps(emb))
            )
            if (i + 1) % 10 == 0:
                print(f"  Indexed {i+1}/{len(chunks)} chunks...")
        conn.commit()
        conn.close()
        print(f"[RAGEngine] Indexing complete! ({len(chunks)} chunks stored)")

    def retrieve(self, query: str, k: int = 3) -> list:
        """
        Find the k most relevant chunks for a given query.
        Returns a list of (score, source, text) tuples, sorted descending.
        """
        query_emb = self.embed_model.encode(query).tolist()

        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute("SELECT source, text, embedding FROM embeddings").fetchall()
        conn.close()

        scored = [
            (self._cosine_similarity(query_emb, json.loads(row[2])), row[0], row[1])
            for row in rows
        ]
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[:k]

    def answer(self, query: str) -> tuple:
        """
        Full RAG pipeline for one query.
        Returns: (answer_text, sources_list, from_cache_bool)
        """
        # ── Cache hit ──────────────────────────────────────────
        if query in self.cache:
            ans, srcs = self.cache[query]
            return ans, srcs, True

        # ── Retrieve relevant chunks ───────────────────────────
        top_chunks = self.retrieve(query, k=3)
        context    = "\n\n".join(text for _, _, text in top_chunks)
        sources    = list({src for _, src, _ in top_chunks})

        # ── Build prompt ───────────────────────────────────────
        prompt = f"""You are a helpful assistant. Answer the user's question using ONLY the context provided below.
If the answer cannot be found in the context, say: "I don't have information about that in my knowledge base."

Context:
{context}

Question: {query}

Answer:"""

        # ── Call Ollama LLM ────────────────────────────────────
        response    = ollama.chat(
            model=self.llm_model,
            messages=[{"role": "user", "content": prompt}]
        )
        answer_text = response["message"]["content"]

        # ── Cache result ───────────────────────────────────────
        self.cache[query] = (answer_text, sources)

        return answer_text, sources, False

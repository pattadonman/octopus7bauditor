"""
ragSystem.py

Retrieval-Augmented Generation (RAG) helper for ISO auditor assistant.

What this module does:
- Builds embeddings for user questions using BGE-M3 via llama_cpp.
- Retrieves relevant ISO clause chunks from Neo4j.
- Groups results by clause and selects the best clause(s) for auditor answers.

Main APIs used by the UI:
- get_best_refer_for_auditor(question, top_k=5)
- get_top_refers_for_auditor(question, top_k=5)
"""

from llama_cpp import Llama
from neo4j import GraphDatabase
import math
import os
import re


class ragSystem:
    """RAG engine for auditor assistant (Neo4j + BGE embeddings)."""

    def __init__(self, name):
        """Initialize RAG system and connect to Neo4j. Loads embedding model (BGE-M3) for retrieval."""
        self.name = name

        # --- Neo4j connection settings ---
        self.uri = "neo4j://localhost:7687"
        self.user = "neo4j"
        self.password = "M@jajum35"

        # --- Embedding model ---
        # BGE-M3 in GGUF format (embedding-only)
        self.model_path_bge_m3_q8 = r"C:\\octopus7BOpenThaiAuditor2\\model\\openthaigpt\\bge-m3-Q8_0.gguf"
        self.llm = Llama(
            model_path=self.model_path_bge_m3_q8,
            embedding=True,
            n_ctx=2049,
            n_threads=8
        )

    # def testSystem(self, t):
    #     """Simple test helper."""
    #     return "testsystem = " + t

    def embeddingBgeM3Q80(self, text: str):
        """Create an embedding vector for the input text using BGE-M3 model."""
        emb = self.llm.embed(text)
        if not emb:
            return []
        return emb[0]

    # def check_connection(self):
    #     """Check Neo4j connectivity."""
    #     driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
    #     try:
    #         with driver.session() as session:
    #             session.run("RETURN 1")
    #         return True
    #     except Exception:
    #         return False
    #     finally:
    #         driver.close()

    def cosine_sim(self, a, b):
        """Cosine similarity between two vectors."""
        if not a or not b:
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def simple_tokenize(self, text):
        """Tokenize text into low-noise word tokens."""
        text = re.sub(r"[^0-9a-zA-Zก-๙\s]", " ", text)
        tokens = text.lower().split()
        return tokens

    def lexical_overlap(self, query: str, text: str):
        """Lexical overlap score to complement embeddings."""
        q_terms = set(self.simple_tokenize(query))
        t_terms = set(self.simple_tokenize(text))
        if not q_terms:
            return 0.0
        return len(q_terms & t_terms) / len(q_terms)

    def findNodeGraphDb(self, question, top_k=5):
        """Retrieve relevant clause chunks from Neo4j using semantic similarity plus lexical overlap."""
        q_vec = self.embeddingBgeM3Q80(question)

        driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
        results = []

        try:
            with driver.session() as session:
                query = """
                MATCH (c:Clause)-[:HAS_CHUNK]->(ch:Chunk)
                RETURN c.clause as clause, ch.text as text, ch.context as context
                """
                records = session.run(query)

                for r in records:
                    clause = r["clause"] or ""
                    text = r["text"] or ""
                    context = r["context"] or ""

                    t_vec = self.embeddingBgeM3Q80(text)
                    sim = self.cosine_sim(q_vec, t_vec)
                    lex = self.lexical_overlap(question, text)

                    score = 0.85 * sim + 0.15 * lex
                    results.append({
                        "clause": clause,
                        "text": text,
                        "context": context,
                        "score": score
                    })

        finally:
            driver.close()

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def group_by_clause_best_chunk(self, scored_chunks):
        """Group retrieved chunks by clause, keeping the highest scoring chunk per clause."""
        best_by_clause = {}
        for ch in scored_chunks:
            clause = ch.get("clause", "")
            if clause not in best_by_clause or ch["score"] > best_by_clause[clause]["score"]:
                best_by_clause[clause] = ch
        return list(best_by_clause.values())

#     def choose_best_reference(self, question, candidates, top_k=5):
#         """Use a lightweight LLM to select the single best clause among distinct candidates."""
#         if not candidates:
#             return None

#         candidates = sorted(candidates, key=lambda x: x["score"], reverse=True)[:top_k]

#         options_text = []
#         for i, c in enumerate(candidates, 1):
#             clause = c.get("clause", "")
#             text = (c.get("text") or "").strip().replace("\n", " ")
#             context = (c.get("context") or "").strip().replace("\n", " ")
#             options_text.append(
#                 f"[{i}] clause: {clause}\n"
#                 f"text: {text}\n"
#                 f"context: {context}\n"
#             )

#         options_block = "\n".join(options_text)

#         prompt = f"""
# You are an ISO auditor assistant.
# Task: choose the ONE best reference that answers the auditor question.

# Auditor question:
# {question}

# Candidate references:
# {options_block}

# Instructions:
# - Pick only ONE candidate that most directly addresses the question.
# - Output ONLY the candidate number in this exact format:
# ANSWER: <number>
# """

#         answer_model_path = r"C:\\octopus7BOpenThaiAuditor2\\model\\openthaigpt\\llama3.2-typhoon2-3b.Q4_K_M.gguf"
#         llm_answer = Llama(model_path=answer_model_path, n_ctx=1024, n_threads=8)

#         out = llm_answer(prompt, max_tokens=32, temperature=0.0)
#         text_out = out["choices"][0]["text"]

#         m = re.search(r"ANSWER:\s*(\d+)", text_out)
#         if not m:
#             return candidates[0]

#         idx = int(m.group(1)) - 1
#         if idx < 0 or idx >= len(candidates):
#             return candidates[0]
#         return candidates[idx]

    # def get_best_refer_for_auditor(self, question, top_k=5):
    #     """Return the best single clause reference formatted for auditor answers."""
    #     scored_chunks = self.findNodeGraphDb(question, top_k=50)
    #     grouped_clauses = self.group_by_clause_best_chunk(scored_chunks)
    #     best = self.choose_best_reference(question, grouped_clauses, top_k=top_k)

    #     if best is None:
    #         return ""

    #     clause = best.get("clause", "")
    #     text = best.get("text", "")
    #     nodeId = best.get("nodeId", "")

    #     refer_str = f"clause: {clause}\nnodeId: {nodeId}\ntext: {text}"
    #     return refer_str

    def get_top_refers_for_auditor(self, question, top_k=5):
        """Return multiple top clauses (top_k) formatted for auditor answers.

        This is used when the auditor report needs several related requirements,
        not just a single clause.
        """
        scored_chunks = self.findNodeGraphDb(question, top_k=50)
        grouped_clauses = self.group_by_clause_best_chunk(scored_chunks)

        if not grouped_clauses:
            return ""

        top = grouped_clauses[:top_k]
        options_text = []
        for i, c in enumerate(top, 1):
            clause = c.get("clause", "")
            text = (c.get("text") or "").strip().replace("\n", " ")
            context = (c.get("context") or "").strip().replace("\n", " ")
            options_text.append(
                f"[{i}] clause: {clause}\n"
                f"text: {text}\n"
                f"context: {context}\n"
            )

        return "\n".join(options_text)

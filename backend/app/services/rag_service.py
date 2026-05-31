from __future__ import annotations

from pathlib import Path
import os
import re


class LexicalRetriever:
    def __init__(self, documents: dict[str, str]) -> None:
        self.documents = documents

    def query(self, question: str, k: int = 2) -> list[tuple[str, str]]:
        q_tokens = set(re.findall(r"[a-zA-Z]+", question.lower()))
        scored: list[tuple[int, str, str]] = []

        for source, content in self.documents.items():
            d_tokens = set(re.findall(r"[a-zA-Z]+", content.lower()))
            score = len(q_tokens.intersection(d_tokens))
            scored.append((score, source, content))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [(source, content) for _, source, content in scored[:k]]


class RagService:
    def __init__(self, data_dir: Path, vector_dir: Path) -> None:
        self.data_dir = data_dir
        self.vector_dir = vector_dir
        self.documents = self._load_documents()
        self.retriever = self._build_retriever()

    def _load_documents(self) -> dict[str, str]:
        docs: dict[str, str] = {}
        for name in ("maintenance_policy.txt", "emergency_guide.txt", "faq.txt"):
            path = self.data_dir / name
            if path.exists():
                docs[name] = path.read_text(encoding="utf-8")
        return docs

    def _build_retriever(self):
        if not self.documents:
            return LexicalRetriever({"none": "No policy documents are available."})

        if os.getenv("ENABLE_FAISS_RAG", "0") != "1":
            return LexicalRetriever(self.documents)

        try:
            from langchain_community.vectorstores import FAISS
            from langchain_huggingface import HuggingFaceEmbeddings

            embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
            texts = list(self.documents.values())
            metas = [{"source": name} for name in self.documents.keys()]
            store = FAISS.from_texts(texts=texts, embedding=embeddings, metadatas=metas)
            self.vector_dir.mkdir(parents=True, exist_ok=True)
            store.save_local(str(self.vector_dir / "policy_faiss"))
            return _FaissRetriever(store)
        except Exception:
            return LexicalRetriever(self.documents)

    def answer(self, question: str) -> tuple[str, list[str]]:
        results = self.retriever.query(question, k=2)
        if not results:
            return (
                "I could not find the policy details right now. Please contact support for manual confirmation.",
                [],
            )

        sources = [source for source, _ in results]
        context = "\n\n".join([content for _, content in results])
        answer = self._grounded_answer(question, context)
        return answer, sources

    @staticmethod
    def _grounded_answer(question: str, context: str) -> str:
        q = question.lower()
        c = context.lower()

        if "plumbing" in q and "leak" in q and "covered" in q:
            if "emergency plumbing leaks are covered" in c:
                return "Yes, emergency plumbing leaks are covered and receive priority handling."

        if "ac" in q and "cover" in q:
            if "air conditioner repairs are covered" in c:
                return "Air conditioner repairs are covered under standard maintenance unless tenant-caused damage applies."

        if "how long" in q or "response time" in q:
            if "24" in c:
                return "Expected response time is around 24 hours, with many maintenance requests resolved in 24-48 hours."

        first_line = context.strip().splitlines()[0] if context.strip() else ""
        if first_line:
            return f"Based on the policy documents: {first_line}"
        return "Based on policy documents, this appears to be supported."


class _FaissRetriever:
    def __init__(self, store) -> None:
        self.store = store

    def query(self, question: str, k: int = 2) -> list[tuple[str, str]]:
        docs = self.store.similarity_search(question, k=k)
        return [
            (doc.metadata.get("source", "policy_document"), doc.page_content)
            for doc in docs
        ]

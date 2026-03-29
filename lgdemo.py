# ============================================
# RAG PIPELINE (API VERSION)
# ============================================

import os
from typing import TypedDict, List
from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec
from langgraph.graph import StateGraph, END

load_dotenv()

class GraphState(TypedDict):
    query: str
    embedding: List[float]
    results: list
    answer: str

class EmbeddingService:
    def __init__(self, client):
        self.client = client

    def embed(self, text):
        res = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return res.data[0].embedding

class PineconeService:
    def __init__(self):
        self.pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        self.index_name = os.getenv("PINECONE_INDEX_NAME")

        existing = [i.name for i in self.pc.list_indexes()]

        if self.index_name not in existing:
            self.pc.create_index(
                name=self.index_name,
                dimension=1536,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=os.getenv("PINECONE_ENV")
                )
            )

        self.index = self.pc.Index(self.index_name)

    def query(self, vector):
        return self.index.query(
            vector=vector,
            top_k=3,
            include_metadata=True
        ).matches

class LLMService:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def generate(self, query, context):
        prompt = f"""
Use the context below to answer the question.

Context:
{context}

Question:
{query}
"""
        res = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )

        return res.choices[0].message.content

class LangGraphService:
    def __init__(self):
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        self.embedder = EmbeddingService(client)
        self.vector = PineconeService()
        self.llm = LLMService()

        self.graph = StateGraph(GraphState)
        self._build()
        self.app = self.graph.compile()

    def embed_query(self, state):
        return {"embedding": self.embedder.embed(state["query"])}

    def vector_search(self, state):
        return {"results": self.vector.query(state["embedding"])}

    def generate_answer(self, state):
        context = "\n".join([r.metadata["text"] for r in state["results"]])
        answer = self.llm.generate(state["query"], context)
        return {"answer": answer}

    def _build(self):
        self.graph.add_node("embed", self.embed_query)
        self.graph.add_node("search", self.vector_search)
        self.graph.add_node("answer", self.generate_answer)

        self.graph.set_entry_point("embed")
        self.graph.add_edge("embed", "search")
        self.graph.add_edge("search", "answer")
        self.graph.add_edge("answer", END)

    def ask(self, query: str):
        result = self.app.invoke({"query": query})
        return result["answer"]
from typing import List
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document

class LocalVectorStore:
    def __init__(self, collection_name: str = "codelab_docs"):
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        self.db = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )

    def ingest_texts(self, texts: List[str]):
        docs = [Document(page_content=t) for t in texts]
        self.db.add_documents(docs)

    def query_context(self, query: str, top_k: int = 3) -> List[str]:
        results = self.db.similarity_search(query, k=top_k)
        return [doc.page_content for doc in results]

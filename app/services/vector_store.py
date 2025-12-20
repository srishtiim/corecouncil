import os
import faiss
import numpy as np
import pickle
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from app.core.config import settings

class VectorStoreService:
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = [] # Store metadata: position -> metadata
        
        self.index_path = settings.VECTOR_STORE_PATH
        self.metadata_path = f"{settings.VECTOR_STORE_PATH}.meta"
        
        self._load_if_exists()

    def add_documents(self, docs: List[Dict]):
        texts = [doc["text"] for doc in docs]
        metadatas = [doc["metadata"] for doc in docs]
        
        embeddings = self.model.encode(texts)
        self.index.add(np.array(embeddings).astype('float32'))
        
        self.documents.extend(metadatas)
        self._save()

    def search(self, query: str, k: int = 5) -> List[Dict]:
        query_vector = self.model.encode([query])
        distances, indices = self.index.search(np.array(query_vector).astype('float32'), k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents) and idx != -1:
                results.append({
                    "text": "Content not stored in memory-only simple store (needs persistent text store for full RAG)", # TODO: Store text content or map back
                    "metadata": self.documents[idx],
                    "score": float(distances[0][i])
                })
        # Note: In this simple in-memory version with FAISS IndexFlatL2, we aren't storing the raw text *in* the index. 
        # We need to actully store the text alongside the metadata in self.documents to return it.
        # Fixing that below.
        return results

    def add_documents_with_content(self, docs: List[Dict]):
        """
        Improved add_documents that stores content so we can retrieve it.
        """
        texts = [doc["text"] for doc in docs]
        metadatas = [doc["metadata"] for doc in docs]
        
        # Combine metadata with content for storage
        for i, meta in enumerate(metadatas):
            meta["content"] = texts[i]
            
        embeddings = self.model.encode(texts)
        self.index.add(np.array(embeddings).astype('float32'))
        
        self.documents.extend(metadatas)
        self._save()
        
    def search_with_content(self, query: str, k: int = 5) -> List[Dict]:
        query_vector = self.model.encode([query])
        distances, indices = self.index.search(np.array(query_vector).astype('float32'), k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents) and idx != -1:
                doc_data = self.documents[idx]
                results.append({
                    "text": doc_data.get("content", ""),
                    "metadata": {k:v for k,v in doc_data.items() if k != "content"},
                    "score": float(distances[0][i])
                })
        return results

    def _save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.documents, f)

    def _load_if_exists(self):
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.metadata_path, 'rb') as f:
                self.documents = pickle.load(f)

    def clear(self):
        """
        Clears the vector store and metadata.
        """
        self.index = faiss.IndexFlatL2(self.dimension)
        self.documents = []
        self._save()

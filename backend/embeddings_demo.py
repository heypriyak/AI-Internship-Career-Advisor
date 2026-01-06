import os
import pandas as pd
import numpy as np
import faiss
import pickle
from typing import List, Dict
import tiktoken
from config import get_settings


settings = get_settings()


class DocumentProcessor:
    """Process and chunk documents for embedding."""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """Split text into overlapping chunks."""
        tokens = self.encoding.encode(text)
        chunks = []
        
        start = 0
        while start < len(tokens):
            end = start + self.chunk_size
            chunk_tokens = tokens[start:end]
            chunk_text = self.encoding.decode(chunk_tokens)
            
            chunk_data = {
                "content": chunk_text,
                "metadata": metadata or {}
            }
            chunks.append(chunk_data)
            
            start = end - self.chunk_overlap
        
        return chunks
    
    def process_csv(self, csv_path: str) -> List[Dict]:
        """Process CSV file into chunks."""
        df = pd.read_csv(csv_path)
        all_chunks = []
        
        for idx, row in df.iterrows():
            text = f"Category: {row['category']}\n"
            text += f"Topic: {row['topic']}\n"
            text += f"Content: {row['content']}\n"
            text += f"Difficulty: {row['difficulty']}\n"
            text += f"Tags: {row['tags']}"
            
            metadata = {
                "source": "internship_guidance.csv",
                "category": row['category'],
                "topic": row['topic'],
                "difficulty": row['difficulty'],
                "tags": row['tags']
            }
            
            chunks = self.chunk_text(text, metadata)
            all_chunks.extend(chunks)
        
        return all_chunks


class DemoEmbeddingGenerator:
    """Generate random embeddings for demo (no API calls)."""
    
    def __init__(self, dimension: int = 1536):
        self.dimension = dimension
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate a pseudo-random embedding based on text hash."""
        np.random.seed(hash(text) % (2**32))
        return np.random.randn(self.dimension).tolist()
    
    def batch_generate_embeddings(self, texts: List[str], batch_size: int = 16) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        embeddings = []
        for i, text in enumerate(texts):
            embeddings.append(self.generate_embedding(text))
            if (i + 1) % batch_size == 0:
                print(f"  Processed {min(i + 1, len(texts))}/{len(texts)} embeddings")
        
        return embeddings


class FAISSVectorStore:
    """Manage FAISS index for vector storage."""
    
    def __init__(self, index_path: str):
        self.index_path = index_path
        self.index = None
        self.documents = []
        self.dimension = 1536
    
    def create_index(self):
        """Create a new FAISS index."""
        self.index = faiss.IndexFlatL2(self.dimension)
        print(f"Created FAISS index with dimension {self.dimension}")
    
    def add_documents(self, documents: List[Dict], embeddings: List[List[float]]):
        """Add documents and their embeddings to the index."""
        if self.index is None:
            self.create_index()
        
        embeddings_array = np.array(embeddings, dtype=np.float32)
        self.index.add(embeddings_array)
        self.documents = documents
        print(f"Added {len(documents)} documents to FAISS index")
    
    def save_index(self):
        """Save FAISS index and documents to disk."""
        os.makedirs(self.index_path, exist_ok=True)
        
        index_file = os.path.join(self.index_path, "index.faiss")
        faiss.write_index(self.index, index_file)
        
        docs_file = os.path.join(self.index_path, "documents.pkl")
        with open(docs_file, 'wb') as f:
            pickle.dump(self.documents, f)
        
        print(f"Saved FAISS index to {index_file}")
        print(f"Saved documents to {docs_file}")


def ingest_data_demo():
    """Main ingestion pipeline (DEMO MODE - no OpenAI API calls)."""
    print("=" * 60)
    print("Starting Data Ingestion (DEMO MODE - Offline)")
    print("=" * 60)
    
    processor = DocumentProcessor(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )
    embedder = DemoEmbeddingGenerator()
    
    index_path = os.path.join(os.path.dirname(__file__), settings.faiss_index_path)
    vector_store = FAISSVectorStore(index_path)
    
    print("\n[1/4] Processing CSV data...")
    csv_path = os.path.join(os.path.dirname(__file__), "../data/internship_guidance.csv")
    chunks = processor.process_csv(csv_path)
    print(f"Generated {len(chunks)} chunks from CSV")
    
    print("\n[2/4] Generating demo embeddings (no API calls)...")
    texts = [chunk["content"] for chunk in chunks]
    embeddings = embedder.batch_generate_embeddings(texts)
    print(f"Generated {len(embeddings)} embeddings")
    
    print("\n[3/4] Creating FAISS vector index...")
    vector_store.add_documents(chunks, embeddings)
    
    print("\n[4/4] Saving FAISS index to disk...")
    vector_store.save_index()
    
    print("\n" + "=" * 60)
    print("Data Ingestion Complete! (Demo Mode)")
    print("=" * 60)
    print(f"\nIndex path: {index_path}")
    print(f"Total documents: {len(chunks)}")
    print(f"Vector dimensions: {len(embeddings[0])}")
    print("\n✅ FAISS index ready for local search!")


if __name__ == "__main__":
    ingest_data_demo()

import os
import pandas as pd
import numpy as np
from openai import OpenAI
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
            # Create rich text from CSV row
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


class EmbeddingGenerator:
    """Generate embeddings using OpenAI API."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_embedding_model
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        response = self.client.embeddings.create(
            input=text,
            model=self.model
        )
        return response.data[0].embedding
    
    def batch_generate_embeddings(self, texts: List[str], batch_size: int = 16) -> List[List[float]]:
        """Generate embeddings for multiple texts in batches."""
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = self.client.embeddings.create(
                input=batch,
                model=self.model
            )
            batch_embeddings = [item.embedding for item in response.data]
            embeddings.extend(batch_embeddings)
            print(f"  Processed {min(i + batch_size, len(texts))}/{len(texts)} embeddings")
        
        return embeddings


class FAISSVectorStore:
    """Manage FAISS index for vector storage."""
    
    def __init__(self, index_path: str):
        self.index_path = index_path
        self.index = None
        self.documents = []
        self.dimension = 1536  # OpenAI ada-002 embedding dimension
    
    def create_index(self):
        """Create a new FAISS index."""
        # Using L2 distance (can also use Inner Product for cosine similarity)
        self.index = faiss.IndexFlatL2(self.dimension)
        print(f"Created FAISS index with dimension {self.dimension}")
    
    def add_documents(self, documents: List[Dict], embeddings: List[List[float]]):
        """Add documents and their embeddings to the index."""
        if self.index is None:
            self.create_index()
        
        # Convert embeddings to numpy array
        embeddings_array = np.array(embeddings, dtype=np.float32)
        
        # Add to FAISS index
        self.index.add(embeddings_array)
        
        # Store documents for retrieval
        self.documents = documents
        
        print(f"Added {len(documents)} documents to FAISS index")
    
    def save_index(self):
        """Save FAISS index and documents to disk."""
        os.makedirs(self.index_path, exist_ok=True)
        
        # Save FAISS index
        index_file = os.path.join(self.index_path, "index.faiss")
        faiss.write_index(self.index, index_file)
        
        # Save documents metadata
        docs_file = os.path.join(self.index_path, "documents.pkl")
        with open(docs_file, 'wb') as f:
            pickle.dump(self.documents, f)
        
        print(f"Saved FAISS index to {index_file}")
        print(f"Saved documents to {docs_file}")
    
    def load_index(self):
        """Load FAISS index and documents from disk."""
        index_file = os.path.join(self.index_path, "index.faiss")
        docs_file = os.path.join(self.index_path, "documents.pkl")
        
        if os.path.exists(index_file) and os.path.exists(docs_file):
            self.index = faiss.read_index(index_file)
            with open(docs_file, 'rb') as f:
                self.documents = pickle.load(f)
            print(f"Loaded FAISS index from {index_file}")
            print(f"Loaded {len(self.documents)} documents")
            return True
        return False


def ingest_data():
    """Main ingestion pipeline."""
    print("=" * 60)
    print("Starting Data Ingestion Pipeline (OpenAI + FAISS)")
    print("=" * 60)
    
    # Initialize components
    processor = DocumentProcessor(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )
    embedder = EmbeddingGenerator()
    
    # Determine index path
    index_path = os.path.join(os.path.dirname(__file__), settings.faiss_index_path)
    vector_store = FAISSVectorStore(index_path)
    
    # Step 1: Process CSV
    print("\n[1/4] Processing CSV data...")
    csv_path = os.path.join(os.path.dirname(__file__), "../data/internship_guidance.csv")
    chunks = processor.process_csv(csv_path)
    print(f"Generated {len(chunks)} chunks from CSV")
    
    # Step 2: Generate embeddings
    print("\n[2/4] Generating embeddings using OpenAI API...")
    texts = [chunk["content"] for chunk in chunks]
    embeddings = embedder.batch_generate_embeddings(texts)
    print(f"Generated {len(embeddings)} embeddings")
    
    # Step 3: Create FAISS index
    print("\n[3/4] Creating FAISS vector index...")
    vector_store.add_documents(chunks, embeddings)
    
    # Step 4: Save index
    print("\n[4/4] Saving FAISS index to disk...")
    vector_store.save_index()
    
    print("\n" + "=" * 60)
    print("Data Ingestion Complete!")
    print("=" * 60)
    print(f"\nIndex path: {index_path}")
    print(f"Total documents: {len(chunks)}")
    print(f"Vector dimensions: {len(embeddings[0])}")


if __name__ == "__main__":
    ingest_data()

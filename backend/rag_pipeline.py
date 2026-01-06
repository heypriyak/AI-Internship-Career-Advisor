from openai import OpenAI
import faiss
import pickle
import os
import numpy as np
from typing import List, Dict
from config import get_settings


settings = get_settings()


class VectorRetriever:
    """Retrieve relevant documents using FAISS vector search."""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
        
        # Load FAISS index
        index_path = os.path.join(os.path.dirname(__file__), settings.faiss_index_path)
        index_file = os.path.join(index_path, "index.faiss")
        docs_file = os.path.join(index_path, "documents.pkl")
        
        if os.path.exists(index_file) and os.path.exists(docs_file):
            self.index = faiss.read_index(index_file)
            with open(docs_file, 'rb') as f:
                self.documents = pickle.load(f)
        else:
            raise FileNotFoundError(f"FAISS index not found at {index_path}. Run embeddings.py first!")
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """Generate embedding for the user query."""
        response = self.openai_client.embeddings.create(
            input=query,
            model=settings.openai_embedding_model
        )
        return response.data[0].embedding
    
    def search(self, query: str, top_k: int = None) -> List[Dict]:
        """Perform vector search to retrieve relevant documents."""
        if top_k is None:
            top_k = settings.top_k_results
        
        # Generate query embedding
        query_vector = self.generate_query_embedding(query)
        query_array = np.array([query_vector], dtype=np.float32)
        
        # Perform FAISS search
        distances, indices = self.index.search(query_array, top_k)
        
        # Format results
        documents = []
        for idx, (distance, doc_idx) in enumerate(zip(distances[0], indices[0])):
            if doc_idx < len(self.documents):  # Valid index
                doc_data = self.documents[doc_idx]
                doc = {
                    "id": f"doc_{doc_idx}",
                    "content": doc_data["content"],
                    "category": doc_data["metadata"].get("category", ""),
                    "topic": doc_data["metadata"].get("topic", ""),
                    "difficulty": doc_data["metadata"].get("difficulty", ""),
                    "score": float(1 / (1 + distance))  # Convert distance to similarity score
                }
                documents.append(doc)
        
        return documents


class RAGPipeline:
    """Complete RAG pipeline orchestration."""
    
    def __init__(self):
        self.retriever = VectorRetriever()
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
        
        self.system_prompt = """You are an AI Career Advisor specializing in internships, skills development, and career guidance for students in Computer Science, AI, and ML fields.

Your role is to provide clear, actionable, and encouraging advice based on the context provided. When answering:

1. Be specific and practical - provide concrete steps and resources
2. Tailor advice to the user's level (beginner, intermediate, advanced)
3. Include relevant technical details when discussing skills or tools
4. Be encouraging but realistic about timelines and effort required
5. If the context doesn't contain enough information, acknowledge this and provide general guidance
6. Format responses with clear structure using bullet points or numbered lists when appropriate

Always base your answers primarily on the provided context, but you can supplement with your general knowledge when appropriate."""
    
    def build_prompt(self, query: str, context_docs: List[Dict]) -> str:
        """Build the final prompt with retrieved context."""
        context_text = "\n\n".join([
            f"[Source: {doc['category']} - {doc['topic']}]\n{doc['content']}"
            for doc in context_docs
        ])
        
        user_prompt = f"""Context Information:
{context_text}

User Question: {query}

Please provide a helpful and detailed answer based on the context above."""
        
        return user_prompt
    
    def generate_response(self, query: str, conversation_history: List[Dict] = None) -> Dict:
        """Generate response using RAG pipeline."""
        
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.retriever.search(query, top_k=settings.top_k_results)
        
        if not retrieved_docs:
            return {
                "response": "I don't have specific information about that in my knowledge base. Could you rephrase your question or ask about internship skills, resume tips, projects, or interview preparation?",
                "sources": []
            }
        
        # Step 2: Build prompt with context
        user_prompt = self.build_prompt(query, retrieved_docs)
        
        # Step 3: Prepare messages
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history[-6:])  # Keep last 3 exchanges
        
        messages.append({"role": "user", "content": user_prompt})
        
        # Step 4: Generate response
        response = self.openai_client.chat.completions.create(
            model=settings.openai_chat_model,
            messages=messages,
            temperature=0.7,
            max_tokens=800,
            top_p=0.95
        )
        
        answer = response.choices[0].message.content
        
        # Step 5: Format response with sources
        sources = [
            {
                "id": doc["id"],
                "topic": doc["topic"],
                "category": doc["category"],
                "score": doc["score"]
            }
            for doc in retrieved_docs
        ]
        
        return {
            "response": answer,
            "sources": sources,
            "retrieved_docs": retrieved_docs  # For debugging
        }
    
    def stream_response(self, query: str, conversation_history: List[Dict] = None):
        """Generate streaming response using RAG pipeline."""
        
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.retriever.search(query, top_k=settings.top_k_results)
        
        if not retrieved_docs:
            yield {
                "type": "error",
                "content": "No relevant information found in knowledge base."
            }
            return
        
        # Step 2: Build prompt with context
        user_prompt = self.build_prompt(query, retrieved_docs)
        
        # Step 3: Prepare messages
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        if conversation_history:
            messages.extend(conversation_history[-6:])
        
        messages.append({"role": "user", "content": user_prompt})
        
        # Step 4: Stream response
        stream = self.openai_client.chat.completions.create(
            model=settings.openai_chat_model,
            messages=messages,
            temperature=0.7,
            max_tokens=800,
            top_p=0.95,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield {
                    "type": "content",
                    "content": chunk.choices[0].delta.content
                }
        
        # Send sources at the end
        sources = [
            {
                "topic": doc["topic"],
                "category": doc["category"]
            }
            for doc in retrieved_docs[:3]
        ]
        
        yield {
            "type": "sources",
            "content": sources
        }

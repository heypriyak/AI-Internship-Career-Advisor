import faiss
import pickle
import os
import numpy as np
from typing import List, Dict
from config import get_settings


settings = get_settings()


class DemoVectorRetriever:
    """Retrieve relevant documents using FAISS vector search (demo mode)."""
    
    def __init__(self):
        # Load FAISS index
        index_path = os.path.join(os.path.dirname(__file__), settings.faiss_index_path)
        index_file = os.path.join(index_path, "index.faiss")
        docs_file = os.path.join(index_path, "documents.pkl")
        
        if os.path.exists(index_file) and os.path.exists(docs_file):
            self.index = faiss.read_index(index_file)
            with open(docs_file, 'rb') as f:
                self.documents = pickle.load(f)
        else:
            raise FileNotFoundError(f"FAISS index not found at {index_path}. Run embeddings_demo.py first!")
    
    def calculate_relevance_score(self, query: str, document: Dict) -> float:
        """Calculate relevance score using keyword matching."""
        query_lower = query.lower()
        content_lower = document["content"].lower()
        topic_lower = document["metadata"].get("topic", "").lower()
        category_lower = document["metadata"].get("category", "").lower()
        tags = document["metadata"].get("tags", "").lower()
        
        score = 0.0
        
        # Exact phrase matching (highest weight)
        if query_lower in content_lower or query_lower in topic_lower:
            score += 10.0
        
        # Individual word matching
        query_words = set(query_lower.split())
        content_words = set(content_lower.split())
        topic_words = set(topic_lower.split())
        category_words = set(category_lower.split())
        tag_words = set(tags.split(','))
        
        # Word overlap scoring
        content_overlap = len(query_words & content_words)
        topic_overlap = len(query_words & topic_words)
        category_overlap = len(query_words & category_words)
        tag_overlap = len(query_words & tag_words)
        
        score += content_overlap * 2.0  # Content matches weighted more
        score += topic_overlap * 5.0     # Topic matches weighted highest
        score += category_overlap * 3.0
        score += tag_overlap * 2.0
        
        return score
    
    def search(self, query: str, top_k: int = None) -> List[Dict]:
        """Perform keyword-based search to retrieve relevant documents."""
        if top_k is None:
            top_k = settings.top_k_results
        
        # Calculate relevance scores for all documents
        scored_docs = []
        for idx, doc_data in enumerate(self.documents):
            score = self.calculate_relevance_score(query, doc_data)
            if score > 0:  # Only include documents with some relevance
                doc = {
                    "id": f"doc_{idx}",
                    "content": doc_data["content"],
                    "category": doc_data["metadata"].get("category", ""),
                    "topic": doc_data["metadata"].get("topic", ""),
                    "difficulty": doc_data["metadata"].get("difficulty", ""),
                    "score": score
                }
                scored_docs.append(doc)
        
        # Sort by score (descending) and return top_k
        scored_docs.sort(key=lambda x: x["score"], reverse=True)
        
        return scored_docs[:top_k] if scored_docs else []


class DemoRAGPipeline:
    """Complete RAG pipeline orchestration (DEMO MODE - uses retrieved context only)."""
    
    def __init__(self):
        self.retriever = DemoVectorRetriever()
        
        self.system_prompt = """You are an AI Career Advisor specializing in internships, skills development, and career guidance for students in Computer Science, AI, and ML fields.

Your role is to provide clear, actionable, and encouraging advice based on the context provided."""
    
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
        """Generate response using RAG pipeline (DEMO MODE - keyword matching + context)."""
        
        query_lower = query.lower()
        
        # Handle greetings
        greetings = ["hi", "hello", "hey", "heyy", "greetings", "good morning", "good afternoon"]
        if any(greeting in query_lower for greeting in greetings) and len(query.split()) <= 3:
            return {
                "response": "Hello! 👋 I'm your AI Career Advisor. I can help you with:\n\n• Internship preparation and tips\n• Skills development roadmaps\n• Resume and portfolio advice\n• Interview preparation\n• Project ideas for your portfolio\n\nWhat would you like to know about?",
                "sources": []
            }
        
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.retriever.search(query, top_k=settings.top_k_results)
        
        if not retrieved_docs:
            return {
                "response": "I don't have specific information about that in my knowledge base. I specialize in:\n\n• Internship guidance\n• Technical skills for CS/AI/ML\n• Resume and portfolio tips\n• Interview preparation\n• Project ideas\n\nCould you ask about one of these topics?",
                "sources": []
            }
        
        # Step 2: Generate contextual response based on query type
        response = self.generate_contextual_response(query, retrieved_docs)
        
        # Step 3: Format response with sources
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
            "response": response,
            "sources": sources,
            "retrieved_docs": retrieved_docs
        }
    
    def generate_contextual_response(self, query: str, docs: List[Dict]) -> str:
        """Generate a contextual response based on the query and retrieved documents."""
        query_lower = query.lower()
        
        # Detect query intent
        if any(word in query_lower for word in ["interview", "prepare", "preparation"]):
            intro = "Here's how to prepare for your internship interview:\n\n"
        elif any(word in query_lower for word in ["resume", "cv", "portfolio"]):
            intro = "Here are some important tips for your resume:\n\n"
        elif any(word in query_lower for word in ["project", "build", "create"]):
            intro = "Here are some project ideas to strengthen your portfolio:\n\n"
        elif any(word in query_lower for word in ["skill", "learn", "technology"]):
            intro = "Here are the key skills you should focus on:\n\n"
        elif any(word in query_lower for word in ["internship", "apply", "application"]):
            intro = "Here's guidance for internship applications:\n\n"
        else:
            intro = "Based on your question, here's what I found:\n\n"
        
        # Build response from top documents
        response_parts = [intro]
        
        for i, doc in enumerate(docs[:3], 1):
            topic = doc['topic']
            content = doc['content']
            category = doc['category']
            
            # Format based on category
            if category == "Projects":
                response_parts.append(f"**{i}. {topic}**\n{content}\n")
            elif category == "Resume":
                response_parts.append(f"**{i}. {topic}**\n{content}\n")
            elif category == "Interview":
                response_parts.append(f"**{i}. {topic}**\n{content}\n")
            else:
                response_parts.append(f"**{i}. {topic}** ({category})\n{content}\n")
        
        # Add helpful closing
        response_parts.append("\n💡 Need more specific advice? Feel free to ask follow-up questions!")
        
        return "\n".join(response_parts)

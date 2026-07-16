import json
import os
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

class RAGPipeline:
    """
    RAG Pipeline for retrieving information from AutoStream knowledge base
    """
    
    def __init__(self, knowledge_base_path: str = "data/knowledge_base.json"):
        self.knowledge_base_path = knowledge_base_path
        self.knowledge_base = self._load_knowledge_base()
        self.vector_store = None
        self._initialize_vector_store()
    
    def _load_knowledge_base(self) -> Dict[str, Any]:
        """Load the knowledge base from JSON file"""
        try:
            with open(self.knowledge_base_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Warning: Knowledge base not found at {self.knowledge_base_path}")
            return {}
    
    def _initialize_vector_store(self):
        """Initialize FAISS vector store with knowledge base content"""
        try:
            # Convert knowledge base to documents
            documents = self._knowledge_base_to_documents()
            
            if documents:
                # Split documents into chunks
                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=500,
                    chunk_overlap=50
                )
                split_docs = splitter.split_documents(documents)
                
                # Create vector store
                embeddings = OpenAIEmbeddings()
                self.vector_store = FAISS.from_documents(split_docs, embeddings)
                print("✓ Vector store initialized successfully")
        except Exception as e:
            print(f"Warning: Could not initialize vector store: {e}")
            print("Falling back to simple text search")
    
    def _knowledge_base_to_documents(self) -> List[Document]:
        """Convert knowledge base JSON to Document objects"""
        documents = []
        
        # Add pricing information
        if "pricing_plans" in self.knowledge_base:
            for plan in self.knowledge_base["pricing_plans"]:
                content = f"""
                Plan: {plan['name']}
                Price: {plan['price']}
                Features: {', '.join(plan['features'])}
                Best for: {plan['best_for']}
                """
                documents.append(Document(
                    page_content=content,
                    metadata={"type": "pricing"}
                ))
        
        # Add policies
        if "policies" in self.knowledge_base:
            for key, value in self.knowledge_base["policies"].items():
                content = f"{key}: {json.dumps(value)}"
                documents.append(Document(
                    page_content=content,
                    metadata={"type": "policy"}
                ))
        
        # Add FAQs
        if "faqs" in self.knowledge_base:
            for faq in self.knowledge_base["faqs"]:
                content = f"Q: {faq['question']}\nA: {faq['answer']}"
                documents.append(Document(
                    page_content=content,
                    metadata={"type": "faq"}
                ))
        
        return documents
    
    def retrieve(self, query: str, k: int = 3) -> List[str]:
        """
        Retrieve relevant documents from the knowledge base
        
        Args:
            query: User query
            k: Number of documents to retrieve
            
        Returns:
            List of relevant document contents
        """
        try:
            if self.vector_store:
                # Use vector similarity search
                results = self.vector_store.similarity_search(query, k=k)
                return [doc.page_content for doc in results]
            else:
                # Fallback to simple text search
                return self._simple_search(query, k)
        except Exception as e:
            print(f"Error during retrieval: {e}")
            return self._simple_search(query, k)
    
    def _simple_search(self, query: str, k: int = 3) -> List[str]:
        """Simple keyword-based search as fallback"""
        results = []
        query_lower = query.lower()
        
        # Search in pricing
        if "pricing" in query_lower or "price" in query_lower or "plan" in query_lower:
            for plan in self.knowledge_base.get("pricing_plans", []):
                results.append(json.dumps(plan, indent=2))
        
        # Search in FAQs
        for faq in self.knowledge_base.get("faqs", []):
            if query_lower in faq["question"].lower():
                results.append(f"Q: {faq['question']}\nA: {faq['answer']}")
        
        # Search in policies
        for key, value in self.knowledge_base.get("policies", {}).items():
            if query_lower in key.lower():
                results.append(json.dumps({key: value}, indent=2))
        
        return results[:k]
    
    def get_full_context(self) -> str:
        """Get the full knowledge base as a formatted string for system prompts"""
        return json.dumps(self.knowledge_base, indent=2)

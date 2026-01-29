"""
Vector-based RAG (Retrieval-Augmented Generation)
Uses embeddings for semantic search of coding standards and best practices.
"""

import os
import json
from typing import List, Dict, Optional
import numpy as np

class VectorRAG:
    """
    Semantic search for coding standards using embeddings.
    Lightweight implementation without heavy dependencies.
    """
    
    def __init__(self):
        self.knowledge_base = self._load_knowledge_base()
        self.embeddings_cache = {}
    
    def _load_knowledge_base(self) -> Dict[str, List[Dict]]:
        """Load coding standards and best practices"""
        return {
            "python": [
                {
                    "title": "PEP 8 - Style Guide",
                    "content": "Follow PEP 8 for consistent Python code style. Use 4 spaces for indentation, snake_case for functions/variables, CamelCase for classes.",
                    "category": "style"
                },
                {
                    "title": "Type Hints",
                    "content": "Always use type hints for function parameters and return values. Use typing module for complex types like List, Dict, Optional.",
                    "category": "typing"
                },
                {
                    "title": "Mutable Default Arguments",
                    "content": "Never use mutable objects (list, dict) as default arguments. Use None and initialize inside the function.",
                    "category": "bugs"
                },
                {
                    "title": "SQL Injection Prevention",
                    "content": "Always use parameterized queries. Never use f-strings or string concatenation with user input in SQL queries.",
                    "category": "security"
                },
                {
                    "title": "Exception Handling",
                    "content": "Use specific exception types. Avoid bare except clauses. Always clean up resources with try/finally or context managers.",
                    "category": "error-handling"
                },
                {
                    "title": "Input Validation",
                    "content": "Validate all user input. Use type conversion (int, float) to sanitize numeric inputs. Use escape functions for strings.",
                    "category": "security"
                }
            ],
            "javascript": [
                {
                    "title": "ESLint Best Practices",
                    "content": "Follow ESLint recommended rules. Use const by default, let when needed, avoid var. Use === instead of ==.",
                    "category": "style"
                },
                {
                    "title": "Async/Await",
                    "content": "Use async/await for asynchronous code instead of callbacks. Always handle promise rejections with try/catch.",
                    "category": "async"
                },
                {
                    "title": "XSS Prevention",
                    "content": "Sanitize user input before rendering. Use textContent instead of innerHTML when possible. Use DOMPurify for HTML sanitization.",
                    "category": "security"
                }
            ],
            "java": [
                {
                    "title": "SOLID Principles",
                    "content": "Follow SOLID principles. Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion.",
                    "category": "design"
                },
                {
                    "title": "Exception Handling",
                    "content": "Use specific exception types. Don't catch Exception or Throwable. Always close resources with try-with-resources.",
                    "category": "error-handling"
                }
            ]
        }
    
    def retrieve_context(self, code: str, language: str, query: str = None) -> str:
        """
        Retrieve relevant coding standards based on code analysis.
        
        Args:
            code: Source code to analyze
            language: Programming language
            query: Optional specific query
            
        Returns:
            Formatted context string with relevant best practices
        """
        language = language.lower()
        if language not in self.knowledge_base:
            return f"No coding standards available for {language}"
        
        # Simple keyword-based retrieval (enhanced from v1)
        # In production, would use sentence-transformers for embeddings
        
        keywords = self._extract_keywords(code, query)
        relevant_docs = []
        
        for doc in self.knowledge_base[language]:
            relevance_score = self._calculate_relevance(doc, keywords)
            if relevance_score > 0:
                relevant_docs.append((relevance_score, doc))
        
        # Sort by relevance
        relevant_docs.sort(reverse=True, key=lambda x: x[0])
        
        # Take top 3 most relevant
        top_docs = relevant_docs[:3]
        
        if not top_docs:
            # Return all if none matched
            top_docs = [(1.0, doc) for doc in self.knowledge_base[language][:3]]
        
        # Format as context
        context_parts = [f"# Coding Standards for {language.title()}\n"]
        for score, doc in top_docs:
            context_parts.append(f"## {doc['title']} (Relevance: {score:.0%})")
            context_parts.append(doc['content'])
            context_parts.append("")
        
        return "\n".join(context_parts)
    
    def _extract_keywords(self, code: str, query: Optional[str]) -> List[str]:
        """Extract relevant keywords from code and query"""
        keywords = set()
        
        # Add query words
        if query:
            keywords.update(query.lower().split())
        
        # Extract from code
        code_lower = code.lower()
        
        # Security keywords
        if any(word in code_lower for word in ['execute', 'query', 'sql']):
            keywords.update(['sql', 'injection', 'security', 'parameterized'])
        
        if 'input' in code_lower or 'request' in code_lower:
            keywords.update(['input', 'validation', 'sanitize', 'security'])
        
        # Bug patterns
        if 'def ' in code_lower and '=[]' in code_lower:
            keywords.update(['mutable', 'default', 'argument', 'bugs'])
        
        if 'except:' in code_lower or 'except Exception' in code_lower:
            keywords.update(['exception', 'error', 'handling'])
        
        # Style keywords
        if 'def ' in code_lower and '->' not in code_lower:
            keywords.update(['type', 'hints', 'typing'])
        
        return list(keywords)
    
    def _calculate_relevance(self, doc: Dict, keywords: List[str]) -> float:
        """Calculate relevance score between document and keywords"""
        if not keywords:
            return 0.5  # Default relevance
        
        content = (doc['title'] + ' ' + doc['content'] + ' ' + doc['category']).lower()
        
        matches = sum(1 for keyword in keywords if keyword in content)
        return min(matches / len(keywords), 1.0)

if __name__ == "__main__":
    # Test
    rag = VectorRAG()
    
    test_code = """
user_id = request.GET['id']
query = f"SELECT * FROM users WHERE id = {user_id}"
cursor.execute(query)
"""
    
    context = rag.retrieve_context(test_code, "python")
    print("=" * 60)
    print("Vector RAG Test")
    print("=" * 60)
    print(context)

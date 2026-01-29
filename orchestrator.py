"""
Review Orchestrator - Ties all components together
"""

import os
from typing import Dict, List
from parsers.language_detector import detect_language, get_language_name
from analyzers.semgrep_analyzer import SemgrepAnalyzer
from analyzers.event_graph import EventGraphAnalyzer
from llm.reviewer_v3 import EnhancedCodeReviewer
from rag.vector_rag import VectorRAG
from validators.deduplicator import IssueDeduplicator
from dotenv import load_dotenv

load_dotenv()

class ReviewOrchestrator:
    """Coordinates the entire review process"""
    
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.semgrep = SemgrepAnalyzer()
        self.event_graph = EventGraphAnalyzer()
        self.rag = VectorRAG()
        self.deduplicator = IssueDeduplicator()
        self.llm_reviewer = EnhancedCodeReviewer(self.api_key) if self.api_key else None
        
    def review_code(self, code: str, file_path: str = "code.py") -> Dict:
        """
        Complete code review pipeline.
        
        Args:
            code: Source code to review
            file_path: File path (for language detection)
            
        Returns:
            Complete review with issues, metrics, and refactored code
        """
        # Step 1: Detect language
        language = detect_language(file_path)
        if not language:
            return {
                "error": "Unsupported file type",
                "supported": ["py", "js", "ts", "java", "go", "etc."]
            }
        
        language_name = get_language_name(language)
        
        # Step 2: Run Semgrep security scan
        semgrep_findings = []
        try:
            semgrep_findings = self.semgrep.analyze(code, language, file_path)
        except Exception as e:
            semgrep_findings = [{"error": f"Semgrep failed: {e}"}]
        
        # Step 2.5: Build event graph (NEW!)
        event_graph_result = self.event_graph.analyze(code, language)
        
        # Step 3: Format static analysis results
        static_analysis_text = self._format_static_analysis(semgrep_findings)
        
        # Step 4: Get RAG context (enhanced with vector search)
        rag_context = self.rag.retrieve_context(code, language)
        
        # Step 5: LLM Review
        if self.llm_reviewer:
            llm_review = self.llm_reviewer.review_code(
                code=code,
                language=language,
                static_analysis=static_analysis_text,
                rag_context=rag_context
            )
        else:
            llm_review = {
                "summary": "LLM review unavailable (API key missing or quota exceeded)",
                "issues": [],
                "refactored_code": None
            }
        
        # Step 6: Deduplicate issues from all sources
        dedup_result = self.deduplicator.deduplicate(
            semgrep_findings,
            llm_review.get("issues", []),
            event_graph_result.get("vulnerabilities", [])
        )
        
        # Step 7: Combine results
        return {
            "language": language_name,
            "loc": len(code.split('\n')),
            "semgrep_findings": semgrep_findings,
            "event_graph": event_graph_result,
            "llm_review": llm_review,
            "deduplicated_issues": dedup_result["unique_issues"],
            "dedup_stats": {
                "duplicates_removed": dedup_result["duplicates_removed"],
                "merged_count": dedup_result["merged_count"]
            },
            "total_issues": len(dedup_result["unique_issues"])
        }
    
    def _format_static_analysis(self, findings: List[Dict]) -> str:
        """Format Semgrep findings for LLM context"""
        if not findings:
            return "No security vulnerabilities detected by Semgrep."
        
        lines = ["Semgrep Security Findings:"]
        for f in findings:
            lines.append(f"- [{f.get('severity', 'UNKNOWN')}] Line {f.get('line', '?')}: {f.get('message', 'No message')}")
        
        return "\n".join(lines)
    
    def _get_coding_standards(self, language: str) -> str:
        """Get relevant coding standards (simplified RAG)"""
        standards = {
            'python': "Follow PEP 8: 4-space indentation, snake_case for functions/variables, PascalCase for classes. Use type hints. Avoid mutable default arguments.",
            'javascript': "Use ES6+ syntax, const/let over var, async/await for promises, proper error handling, avoid global state.",
            'java': "Follow Oracle Java conventions, use SOLID principles, proper exception handling, avoid raw types.",
            'go': "Follow Go idioms, use gofmt formatting, proper error handling, avoid global state.",
        }
        return standards.get(language, "Follow language best practices and security guidelines.")

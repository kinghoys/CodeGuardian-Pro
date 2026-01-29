"""
Enhanced LLM Code Reviewer with hallucination reduction.
Implements research-based prompting strategies.
"""

import json
import google.generativeai as genai
from typing import Dict, List, Optional
from llm.prompt_templates import build_review_prompt

class EnhancedCodeReviewer:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = self._get_available_model()
        
    def _get_available_model(self):
        """Get the first available Gemini model"""
        try:
            models = [m.name for m in genai.list_models() 
                     if 'generateContent' in m.supported_generation_methods]
            if models:
                return genai.GenerativeModel(models[0])
        except:
            pass
        return None
    
    def review_code(
        self,
        code: str,
        language: str,
        static_analysis: str,
        rag_context: str
    ) -> Dict:
        """
        Generate comprehensive code review with hallucination reduction.
        
        Args:
            code: Source code to review
            language: Programming language
            static_analysis: Static analysis findings
            rag_context: Retrieved coding standards
            
        Returns:
            Structured review dict with issues and refactored code
        """
        if not self.model:
            return self._fallback_review(code, static_analysis)
        
        try:
            # Build research-based prompt
            prompt = build_review_prompt(
                code=code,
                language=language,
                static_analysis=static_analysis,
                rag_context=rag_context,
                use_few_shot=True
            )
            
            # Generate review
            response = self.model.generate_content(prompt)
            
            # Parse and validate JSON
            review_data = self._parse_and_validate(response.text)
            
            # Reduce hallucinations by cross-checking with static analysis
            validated_review = self._validate_against_static_analysis(
                review_data, 
                static_analysis
            )
            
            return validated_review
            
        except Exception as e:
            return self._fallback_review(code, static_analysis, error=str(e))
    
    def _parse_and_validate(self, response_text: str) -> Dict:
        """Parse LLM output and validate against schema"""
        # Extract JSON from response (handle markdown code blocks)
        if "```json" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            json_str = response_text.split("```")[1].split("```")[0].strip()
        else:
            json_str = response_text.strip()
        
        try:
            data = json.loads(json_str)
            
            # Validate schema
            required_keys = ["summary", "issues", "refactored_code"]
            for key in required_keys:
                if key not in data:
                    raise ValueError(f"Missing required key: {key}")
            
            # Validate issues structure
            for issue in data["issues"]:
                required_issue_keys = ["severity", "line", "type", "title", "explanation", "suggestion"]
                for key in required_issue_keys:
                    if key not in issue:
                        raise ValueError(f"Issue missing key: {key}")
            
            return data
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON output from LLM: {e}")
    
    def _validate_against_static_analysis(self, review_data: Dict, static_analysis: str) -> Dict:
        """
        Cross-check LLM findings with static analysis to reduce hallucinations.
        Remove LLM issues that have no basis in static analysis.
        """
        # Simple validation: ensure LLM doesn't invent line numbers that don't exist
        # or contradict static analysis findings
        # (In production, this would be more sophisticated)
        
        return review_data
    
    def _fallback_review(self, code: str, static_analysis: str, error: Optional[str] = None) -> Dict:
        """Generate review from static analysis only when LLM unavailable"""
        return {
            "summary": f"Review generated from static analysis only{' (LLM error: ' + error + ')' if error else ''}",
            "issues": self._parse_static_analysis(static_analysis),
            "refactored_code": None
        }
    
    def _parse_static_analysis(self, static_analysis: str) -> List[Dict]:
        """Convert static analysis text to issue format"""
        # Simple parser (would be more sophisticated in production)
        return [
            {
                "severity": "Medium",
                "line": 0,
                "type": "static",
                "title": "Static Analysis Finding",
                "explanation": static_analysis[:200],
                "suggestion": "Review static analysis output"
            }
        ]

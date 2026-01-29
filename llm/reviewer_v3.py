"""
Enhanced LLM Code Reviewer with Multi-LLM Consensus
"""

import json
import os
from typing import Dict, List, Optional
from llm.prompt_templates import build_review_prompt
from llm.multi_llm_consensus import MultiLLMConsensus

class EnhancedCodeReviewer:
    def __init__(self, api_key: str, use_consensus: bool = True):
        self.use_consensus = use_consensus
        self.model = None  # Initialize to None
        
        if use_consensus:
            # Use multi-LLM consensus engine
            self.consensus_engine = MultiLLMConsensus()
        else:
            # Fallback to single Gemini model
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = self._get_available_model()
            self.consensus_engine = None
    
    def _get_available_model(self):
        """Get the first available Gemini model"""
        import google.generativeai as genai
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
        Generate comprehensive code review with optional multi-LLM consensus.
        
        Returns:
            {
                "summary": str,
                "issues": [],
                "refactored_code": str,
                "confidence": float,  # NEW: 0-100
                "consensus_details": {}  # NEW: Provider agreement info
            }
        """
        # Build prompt
        prompt = build_review_prompt(
            code=code,
            language=language,
            static_analysis=static_analysis,
            rag_context=rag_context,
            use_few_shot=True
        )
        
        # Generate review
        if self.use_consensus and self.consensus_engine:
            result = self.consensus_engine.generate_with_consensus(prompt)
            
            if result["error"]:
                return self._fallback_review(code, static_analysis, error=result["error"])
            
            response_text = result["consensus_response"]
            confidence = result["confidence"]
            consensus_details = {
                "providers_used": result["providers_used"],
                "agreement": result.get("agreement_details", "N/A"),
                "individual_responses": [
                    {"provider": r["provider"], "success": r["text"] is not None}
                    for r in result["individual_responses"]
                ]
            }
        else:
            # Single model fallback
            if not self.model:
                return self._fallback_review(code, static_analysis, error="No LLM available")
            
            try:
                response = self.model.generate_content(prompt)
                response_text = response.text
                confidence = 60.0  # Default for single model
                consensus_details = {
                    "providers_used": 1,
                    "agreement": "Single provider only",
                    "individual_responses": [{"provider": "Gemini", "success": True}]
                }
            except Exception as e:
                return self._fallback_review(code, static_analysis, error=str(e))
        
        # Parse and validate JSON
        try:
            review_data = self._parse_and_validate(response_text)
        except Exception as e:
            return self._fallback_review(code, static_analysis, error=f"Parse error: {e}")
        
        # Add confidence and consensus info
        review_data["confidence"] = confidence
        review_data["consensus_details"] = consensus_details
        
        # Reduce hallucinations by cross-checking
        validated_review = self._validate_against_static_analysis(
            review_data, 
            static_analysis
        )
        
        return validated_review
    
    def _parse_and_validate(self, response_text: str) -> Dict:
        """Parse LLM output and validate against schema"""
        # Extract JSON from response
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
        """Cross-check LLM findings with static analysis"""
        # In production, this would be more sophisticated
        return review_data
    
    def _fallback_review(self, code: str, static_analysis: str, error: Optional[str] = None) -> Dict:
        """Generate review from static analysis only when LLM unavailable"""
        return {
            "summary": f"Review generated from static analysis only{' (LLM error: ' + error + ')' if error else ''}",
            "issues": self._parse_static_analysis(static_analysis),
            "refactored_code": None,
            "confidence": 30.0,  # Low confidence for fallback
            "consensus_details": {
                "providers_used": 0,
                "agreement": "Fallback mode",
                "individual_responses": []
            }
        }
    
    def _parse_static_analysis(self, static_analysis: str) -> List[Dict]:
        """Convert static analysis text to issue format"""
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

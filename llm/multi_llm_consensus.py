"""
Multi-LLM Consensus Engine
Query multiple LLM providers and aggregate results for higher accuracy.
"""

import os
import json
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import google.generativeai as genai

class LLMProvider:
    """Base class for LLM providers"""
    def __init__(self, name: str):
        self.name = name
    
    def generate(self, prompt: str) -> Dict:
        """Generate response. Returns {text: str, error: str|None}"""
        raise NotImplementedError

class GeminiProvider(LLMProvider):
    """Google Gemini provider"""
    def __init__(self, api_key: str):
        super().__init__("Gemini")
        genai.configure(api_key=api_key)
        self.model = self._get_available_model()
    
    def _get_available_model(self):
        try:
            models = [m.name for m in genai.list_models() 
                     if 'generateContent' in m.supported_generation_methods]
            if models:
                return genai.GenerativeModel(models[0])
        except:
            pass
        return None
    
    def generate(self, prompt: str) -> Dict:
        if not self.model:
            return {"text": None, "error": "No Gemini model available"}
        
        try:
            response = self.model.generate_content(prompt)
            return {"text": response.text, "error": None}
        except Exception as e:
            return {"text": None, "error": str(e)}

class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider (placeholder - needs API key)"""
    def __init__(self, api_key: str):
        super().__init__("GPT-4")
        self.api_key = api_key
        # TODO: Import openai library when available
    
    def generate(self, prompt: str) -> Dict:
        # Placeholder - would use OpenAI API
        return {"text": None, "error": "OpenAI not configured"}

class ClaudeProvider(LLMProvider):
    """Anthropic Claude provider (placeholder)"""
    def __init__(self, api_key: str):
        super().__init__("Claude")
        self.api_key = api_key
    
    def generate(self, prompt: str) -> Dict:
        # Placeholder - would use Anthropic API
        return {"text": None, "error": "Claude not configured"}

class MultiLLMConsensus:
    """
    Multi-LLM consensus engine.
    Queries multiple LLM providers in parallel and aggregates results.
    """
    
    def __init__(self):
        self.providers = []
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize available LLM providers"""
        # Gemini (primary)
        gemini_key = os.getenv("GOOGLE_API_KEY")
        if gemini_key:
            self.providers.append(GeminiProvider(gemini_key))
        
        # OpenAI (optional)
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            self.providers.append(OpenAIProvider(openai_key))
        
        # Claude (optional)
        claude_key = os.getenv("ANTHROPIC_API_KEY")
        if claude_key:
            self.providers.append(ClaudeProvider(claude_key))
    
    def generate_with_consensus(self, prompt: str, min_providers: int = 1) -> Dict:
        """
        Generate response with multi-LLM consensus.
        
        Args:
            prompt: The prompt to send to LLMs
            min_providers: Minimum number of providers needed
            
        Returns:
            {
                "consensus_response": str,  # Best response chosen
                "confidence": float,        # 0-100 confidence score
                "providers_used": int,      # Number of providers queried
                "individual_responses": []  # All responses with provider names
            }
        """
        if len(self.providers) < min_providers:
            return {
                "consensus_response": None,
                "confidence": 0.0,
                "providers_used": 0,
                "individual_responses": [],
                "error": f"Need {min_providers} providers, only {len(self.providers)} available"
            }
        
        # Query all providers in parallel
        responses = []
        with ThreadPoolExecutor(max_workers=len(self.providers)) as executor:
            future_to_provider = {
                executor.submit(provider.generate, prompt): provider 
                for provider in self.providers
            }
            
            for future in as_completed(future_to_provider):
                provider = future_to_provider[future]
                try:
                    result = future.result(timeout=30)
                    responses.append({
                        "provider": provider.name,
                        "text": result["text"],
                        "error": result["error"]
                    })
                except Exception as e:
                    responses.append({
                        "provider": provider.name,
                        "text": None,
                        "error": str(e)
                    })
        
        # Filter successful responses
        successful = [r for r in responses if r["text"] is not None]
        
        if not successful:
            return {
                "consensus_response": None,
                "confidence": 0.0,
                "providers_used": 0,
                "individual_responses": responses,
                "error": "All providers failed"
            }
        
        # Calculate consensus
        consensus = self._calculate_consensus(successful)
        
        return {
            "consensus_response": consensus["best_response"],
            "confidence": consensus["confidence"],
            "providers_used": len(successful),
            "individual_responses": responses,
            "agreement_details": consensus.get("agreement_details"),
            "error": None
        }
    
    def _calculate_consensus(self, responses: List[Dict]) -> Dict:
        """
        Calculate consensus from multiple responses.
        
        Strategy:
        1. If all agree exactly → 100% confidence
        2. If majority similar → 80-90% confidence
        3. If divided → 50-70% confidence
        4. Single provider → 60% confidence
        """
        if len(responses) == 1:
            return {
                "best_response": responses[0]["text"],
                "confidence": 60.0,
                "agreement_details": "Single provider only"
            }
        
        # For now, use simple majority voting
        # In production, would use semantic similarity (embeddings)
        
        # Count exact matches (simplified)
        response_counts = {}
        for r in responses:
            text = r["text"][:200]  # First 200 chars for comparison
            response_counts[text] = response_counts.get(text, 0) + 1
        
        # Find most common response
        best_response_preview = max(response_counts, key=response_counts.get)
        agreement_count = response_counts[best_response_preview]
        
        # Find full response corresponding to preview
        best_response = next(
            r["text"] for r in responses 
            if r["text"][:200] == best_response_preview
        )
        
        # Calculate confidence
        agreement_ratio = agreement_count / len(responses)
        
        if agreement_ratio == 1.0:
            confidence = 100.0
            agreement_details = f"Perfect agreement ({len(responses)}/{len(responses)} providers)"
        elif agreement_ratio >= 0.66:
            confidence = 85.0
            agreement_details = f"Strong majority ({agreement_count}/{len(responses)} agree)"
        elif agreement_ratio >= 0.5:
            confidence = 70.0
            agreement_details = f"Majority ({agreement_count}/{len(responses)} agree)"
        else:
            confidence = 55.0
            agreement_details = f"Split decision ({agreement_count}/{len(responses)} agree)"
        
        return {
            "best_response": best_response,
            "confidence": confidence,
            "agreement_details": agreement_details
        }

if __name__ == "__main__":
    # Test
    from dotenv import load_dotenv
    load_dotenv()
    
    consensus = MultiLLMConsensus()
    
    test_prompt = "Write a one-sentence review of this code: def add(a, b): return a + b"
    
    result = consensus.generate_with_consensus(test_prompt)
    
    print("=" * 60)
    print("Multi-LLM Consensus Test")
    print("=" * 60)
    print(f"Providers Used: {result['providers_used']}")
    print(f"Confidence: {result['confidence']}%")
    print(f"Agreement: {result.get('agreement_details', 'N/A')}")
    print(f"\nConsensus Response:\n{result['consensus_response'][:200]}...")
    print(f"\nIndividual Responses:")
    for r in result['individual_responses']:
        status = "✓" if r['text'] else "✗"
        print(f"  {status} {r['provider']}: {r['error'] or 'Success'}")

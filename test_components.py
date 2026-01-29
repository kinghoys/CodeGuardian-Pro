"""
Test script for CodeGuardian components
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parsers.language_detector import detect_language, get_language_name
from llm.prompt_templates import build_review_prompt, FEW_SHOT_EXAMPLES
from analyzers.semgrep_analyzer import SemgrepAnalyzer
from llm.reviewer_v2 import EnhancedCodeReviewer
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("CodeGuardian Pro - Component Tests")
print("=" * 60)

# Test 1: Language Detection
print("\n✅ Test 1: Language Detection")
test_files = ["app.py", "script.js", "Main.java", "server.go"]
for file in test_files:
    lang = detect_language(file)
    name = get_language_name(lang) if lang else "Unknown"
    print(f"  {file} -> {name}")

# Test 2: Few-Shot Examples
print("\n✅ Test 2: Few-Shot Learning Examples")
print(f"  Loaded {len(FEW_SHOT_EXAMPLES)} examples:")
for i, ex in enumerate(FEW_SHOT_EXAMPLES, 1):
    print(f"    Example {i}: {ex['issues'][0]['issue']}")

# Test 3: Prompt Building
print("\n✅ Test 3: Prompt Template")
test_code = """
def process(items=[]):
    return items.append(1)
"""
prompt = build_review_prompt(
    code=test_code,
    language="python",
    static_analysis="No static issues",
    rag_context="Follow PEP 8",
    use_few_shot=True
)
print(f"  Prompt length: {len(prompt)} characters")
print(f"  Contains persona: {'Persona' in prompt}")
print(f"  Contains few-shot: {'Example' in prompt}")

# Test 4: Semgrep Analyzer
print("\n✅ Test 4: Semgrep Security Scanner")
try:
    analyzer = SemgrepAnalyzer()
    vuln_code = '''
import os
password = "hardcoded123"
cmd = "ls " + user_input
os.system(cmd)
'''
    findings = analyzer.analyze(vuln_code, "python")
    print(f"  Found {len(findings)} security issues")
    for finding in findings[:2]:  # Show first 2
        print(f"    - [{finding['severity']}] {finding['message'][:50]}...")
except Exception as e:
    print(f"  ⚠️  Semgrep not available: {e}")

# Test 5: LLM Reviewer
print("\n✅ Test 5: Enhanced LLM Reviewer")
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    try:
        reviewer = EnhancedCodeReviewer(api_key)
        if reviewer.model:
            print(f"  ✓ LLM initialized: {reviewer.model._model_name if hasattr(reviewer.model, '_model_name') else 'Available'}")
        else:
            print("  ⚠️  No LLM model available (quota/API issue)")
    except Exception as e:
        print(f"  ⚠️  LLM error: {e}")
else:
    print("  ⚠️  No API key configured")

print("\n" + "=" * 60)
print("Component Test Complete!")
print("=" * 60)

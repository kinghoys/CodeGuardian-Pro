"""
Advanced prompt templates for CodeGuardian LLM reviewer.
Incorporates research findings from awsm-research paper:
- Persona-based prompting
- Step-by-step decomposition
- Few-shot learning
"""

from typing import List, Dict

# Persona prompts by language
PERSONA_PROMPTS = {
    'python': "You are an expert Python software engineer with deep knowledge of PEP 8, type hints, and modern Python best practices. You always strive to write clean, maintainable, and Pythonic code.",
    'javascript': "You are an expert JavaScript/TypeScript developer with mastery of ES6+, async patterns, and modern frameworks. You emphasize clean code, proper error handling, and performance.",
    'java': "You are a senior Java developer well-versed in design patterns, SOLID principles, and enterprise best practices. You write robust, maintainable, and performant code.",
    'go': "You are an experienced Go developer who values simplicity, idiomatic Go patterns, and effective concurrency. You write clean, efficient, and readable code.",
    'default': "You are an expert software engineer committed to writing high-quality, maintainable, and secure code following industry best practices.",
}

# Step-by-step review prompt (reduces hallucinations)
STEP_BY_STEP_REVIEW = """
Follow these steps to review the code:

**Step 1**: Read the submitted code and any provided context (static analysis, security findings).

**Step 2**: Identify specific lines that have:
- Security vulnerabilities
- Logic errors or bugs
- Performance issues
- Style violations
- Maintainability concerns

**Step 3**: For each issue found:
- Explain WHY it matters (impact)
- Rate severity (Critical/High/Medium/Low)
- Suggest a specific fix

**Step 4**: Generate improved code that addresses all issues.

**Step 5**: Ensure your output follows the exact JSON schema provided.
"""

# Few-shot examples (used for in-context learning)
FEW_SHOT_EXAMPLES = [
    {
        "code": '''
def process_data(items=[]):
    for item in items:
        items.append(item * 2)
    return items
''',
        "issues": [
            {
                "severity": "High",
                "line": 1,
                "issue": "Mutable default argument",
                "explanation": "Default arguments are evaluated once at function definition. All calls share the same list, causing unexpected behavior.",
                "fix": "Use None as default and initialize inside function"
            }
        ],
        "refactored": '''
def process_data(items=None):
    if items is None:
        items = []
    result = []
    for item in items:
        result.append(item * 2)
    return result
'''
    },
    {
        "code": '''
try:
    result = risky_operation()
except:
    pass
''',
        "issues": [
            {
                "severity": "Critical",
                "line": 3,
                "issue": "Bare except clause",
                "explanation": "Catches all exceptions including system exits and keyboard interrupts. Hides errors making debugging impossible.",
                "fix": "Catch specific exceptions and log errors"
            }
        ],
        "refactored": '''
import logging

try:
    result = risky_operation()
except ValueError as e:
    logging.error(f"Invalid value: {e}")
    raise
except Exception as e:
    logging.critical(f"Unexpected error: {e}")
    raise
'''
    },
    {
        "code": '''
def calculate_average(numbers):
    return sum(numbers) / len(numbers)
''',
        "issues": [
            {
                "severity": "Medium",
                "line": 2,
                "issue": "Division by zero potential",
                "explanation": "Empty list will cause ZeroDivisionError at runtime.",
                "fix": "Check for empty list before division"
            }
        ],
        "refactored": '''
def calculate_average(numbers):
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)
'''
    }
]

def build_review_prompt(
    code: str,
    language: str,
    static_analysis: str,
    rag_context: str,
    use_few_shot: bool = True
) -> str:
    """
    Build complete review prompt with persona, few-shot examples, and instructions.
    
    Args:
        code: Source code to review
        language: Programming language
        static_analysis: Static analysis findings
        rag_context: Retrieved coding standards
        use_few_shot: Whether to include few-shot examples
        
    Returns:
        Complete formatted prompt
    """
    persona = PERSONA_PROMPTS.get(language, PERSONA_PROMPTS['default'])
    
    prompt_parts = [
        f"**Persona**: {persona}\n",
        STEP_BY_STEP_REVIEW,
        "\n---\n"
    ]
    
    # Add few-shot examples if requested
    if use_few_shot:
        prompt_parts.append("**Examples of Good code Reviews**:\n\n")
        for i, example in enumerate(FEW_SHOT_EXAMPLES, 1):
            prompt_parts.append(f"**Example {i}**:\n")
            prompt_parts.append(f"Code:\n```{language}\n{example['code']}```\n\n")
            prompt_parts.append(f"Issues Found:\n")
            for issue in example['issues']:
                prompt_parts.append(f"- [{issue['severity']}] Line {issue['line']}: {issue['issue']}\n")
                prompt_parts.append(f"  - {issue['explanation']}\n")
                prompt_parts.append(f"  - Fix: {issue['fix']}\n")
            prompt_parts.append(f"\nRefactored:\n```{language}\n{example['refactored']}```\n")
            prompt_parts.append("\n---\n\n")
    
    # Add context
    prompt_parts.append(f"**Static Analysis Results**:\n{static_analysis}\n\n")
    prompt_parts.append(f"**Coding Standards (from Knowledge Base)**:\n{rag_context}\n\n")
    
    # Add code to review
    prompt_parts.append(f"**Code to Review**:\n```{language}\n{code}```\n\n")
    
    # Output format instructions
    prompt_parts.append('''
**Output Format** (strict JSON):
{
  "summary": "Brief overall assessment",
  "issues": [
    {
      "severity": "Critical|High|Medium|Low",
      "line": <line_number>,
      "type": "security|bug|performance|style|maintainability",
      "title": "Short issue name",
      "explanation": "Why this matters",
      "suggestion": "How to fix it"
    }
  ],
  "refactored_code": "Complete corrected code"
}

Generate ONLY valid JSON, no other text.
''')
    
    return ''.join(prompt_parts)

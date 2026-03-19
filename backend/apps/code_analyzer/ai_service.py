"""
Code AI Service - with Mock fallback for development
"""
import json
from django.conf import settings


def get_client():
    from openai import OpenAI
    return OpenAI(api_key=settings.OPENAI_API_KEY)


MOCK_CODE_RESULT = {
    "quality_score": 74,
    "summary": "The code is functional but has some issues. There are potential bugs and improvements that can be made for better performance and readability.",
    "bugs": [
        {"line": 12, "severity": "high", "description": "Potential null pointer exception", "fix": "Add null check before accessing the variable"},
        {"line": 25, "severity": "medium", "description": "Loop could cause infinite iteration", "fix": "Add a break condition to prevent infinite loop"}
    ],
    "security_issues": [
        {"type": "Input Validation", "severity": "medium", "description": "User input not sanitized", "fix": "Validate and sanitize all user inputs before processing"}
    ],
    "optimizations": [
        {"type": "performance", "description": "Nested loops causing O(n²) complexity", "suggestion": "Use a hash map to reduce to O(n)"},
        {"type": "readability", "description": "Long function should be split", "suggestion": "Extract logic into smaller, focused functions"}
    ],
    "best_practices": [
        {"rule": "Single Responsibility Principle", "passed": False, "note": "Function does too many things"},
        {"rule": "Error Handling", "passed": False, "note": "Missing try-catch blocks"},
        {"rule": "Naming Conventions", "passed": True, "note": "Variable names are clear and descriptive"}
    ],
    "refactored_code": "# Refactored version would appear here with improvements applied"
}


def analyze_code(code: str, language: str, context: str = '') -> dict:
    mock_mode = getattr(settings, 'MOCK_AI', False)
    if mock_mode:
        return MOCK_CODE_RESULT

    client = get_client()
    system = """You are a senior software engineer and code review expert.
Analyze the code and return ONLY valid JSON:
{"quality_score":<0-100>,"summary":"<2-3 sentences>",
"bugs":[{"line":<int|null>,"severity":"critical|high|medium|low","description":"<d>","fix":"<f>"}],
"security_issues":[{"type":"<t>","severity":"critical|high|medium|low","description":"<d>","fix":"<f>"}],
"optimizations":[{"type":"performance|readability|memory","description":"<d>","suggestion":"<s>"}],
"best_practices":[{"rule":"<r>","passed":<true|false>,"note":"<n>"}],
"refactored_code":"<refactored version>"}"""

    user_msg = f"Language: {language}\n\nCode:\n```{language}\n{code[:8000]}\n```"
    if context:
        user_msg += f"\nContext: {context}"

    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{'role':'system','content':system},{'role':'user','content':user_msg}],
        temperature=0.2, max_tokens=2000,
        response_format={'type':'json_object'},
    )
    return json.loads(response.choices[0].message.content)
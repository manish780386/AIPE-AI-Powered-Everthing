"""
Resume AI Service - with Mock fallback for development
Set MOCK_AI=True in .env to use mock responses (no OpenAI credit needed)
"""
import json
from io import BytesIO
from django.conf import settings


def get_client():
    from openai import OpenAI
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def extract_text_from_pdf(file_obj) -> str:
    try:
        import PyPDF2
        text = []
        reader = PyPDF2.PdfReader(BytesIO(file_obj.read()))
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text.append(t.strip())
        return '\n'.join(text)
    except Exception:
        return "Could not extract text from PDF."


MOCK_RESUME_RESULT = {
    "score": 78,
    "ats_score": 72,
    "summary": "This is a solid resume with good experience. Some improvements can be made to better highlight achievements and add more relevant keywords.",
    "strengths": [
        "Clear work experience section",
        "Good educational background",
        "Relevant technical skills listed"
    ],
    "weaknesses": [
        "Missing quantifiable achievements",
        "Summary section could be stronger",
        "Some keywords missing for ATS"
    ],
    "suggestions": [
        {"title": "Add metrics to achievements", "detail": "Quantify your impact e.g. 'Increased performance by 40%'", "priority": "high"},
        {"title": "Improve summary section", "detail": "Write a compelling 2-3 line professional summary", "priority": "high"},
        {"title": "Add more keywords", "detail": "Include industry-specific keywords relevant to your target role", "priority": "medium"}
    ],
    "missing_keywords": ["agile", "scrum", "CI/CD", "microservices", "REST API"],
    "section_scores": {
        "contact": 90,
        "summary": 60,
        "experience": 80,
        "education": 85,
        "skills": 75,
        "formatting": 70
    }
}


def analyze_resume(raw_text: str, target_role: str = '') -> dict:
    mock_mode = getattr(settings, 'MOCK_AI', False)
    if mock_mode:
        return MOCK_RESUME_RESULT

    client = get_client()
    system = """You are an expert career coach and ATS specialist.
Analyze the resume and return ONLY valid JSON:
{"score":<0-100>,"ats_score":<0-100>,"summary":"<2-3 sentences>",
"strengths":["<s1>"],"weaknesses":["<w1>"],
"suggestions":[{"title":"<t>","detail":"<d>","priority":"high|medium|low"}],
"missing_keywords":["<k>"],
"section_scores":{"contact":<0-100>,"summary":<0-100>,"experience":<0-100>,"education":<0-100>,"skills":<0-100>,"formatting":<0-100>}}"""

    user_msg = f"Resume:\n{raw_text[:6000]}"
    if target_role:
        user_msg += f"\nTarget Role: {target_role}"

    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{'role':'system','content':system},{'role':'user','content':user_msg}],
        temperature=0.3, max_tokens=1500,
        response_format={'type':'json_object'},
    )
    return json.loads(response.choices[0].message.content)
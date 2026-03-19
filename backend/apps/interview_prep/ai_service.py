"""
Interview AI Service - with Mock fallback for development
"""
import json
from django.conf import settings


def get_client():
    from openai import OpenAI
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def generate_first_question(role, interview_type, difficulty, company='') -> str:
    mock_mode = getattr(settings, 'MOCK_AI', False)
    if mock_mode:
        company_str = f" at {company}" if company else ""
        return (f"Welcome! I'll be interviewing you today for the {role} position{company_str}. "
                f"This will be a {difficulty} {interview_type} interview. "
                f"Let's start — can you tell me about yourself and your background?")

    client = get_client()
    company_str = f" at {company}" if company else ''
    prompt = (f"You are a technical interviewer for {role}{company_str}. "
              f"This is a {difficulty} {interview_type} interview. "
              f"Start with a warm greeting and ask your first question. Be concise.")
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{'role':'user','content':prompt}],
        temperature=0.7, max_tokens=300,
    )
    return response.choices[0].message.content.strip()


def evaluate_answer_and_followup(role, interview_type, difficulty, conversation_history, user_answer) -> dict:
    mock_mode = getattr(settings, 'MOCK_AI', False)
    if mock_mode:
        return {
            "score": 75,
            "feedback": "Good answer! You covered the main points well.",
            "next_question": "That's a solid response. Now, can you tell me about a challenging technical problem you solved recently and how you approached it?",
            "is_complete": len(conversation_history) >= 10
        }

    client = get_client()
    system = (f"You are interviewing for {role}. {difficulty} {interview_type} interview.\n"
              f"Evaluate the answer and ask next question.\n"
              f'Return ONLY JSON: {{"score":<0-100>,"feedback":"<1-2 sentences>","next_question":"<response + question>","is_complete":<true|false>}}')
    messages = [{'role':'system','content':system}]
    for msg in conversation_history:
        messages.append({'role':msg['role'],'content':msg['content']})
    messages.append({'role':'user','content':user_answer})

    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=messages,
        temperature=0.5, max_tokens=500,
        response_format={'type':'json_object'},
    )
    return json.loads(response.choices[0].message.content)


def generate_session_feedback(role, messages) -> dict:
    mock_mode = getattr(settings, 'MOCK_AI', False)
    if mock_mode:
        return {
            "overall_score": 76,
            "feedback_summary": "Good performance overall. You demonstrated solid technical knowledge and communicated well. Focus on providing more specific examples and quantifying your achievements.",
            "strengths": ["Clear communication", "Good technical knowledge", "Confident responses"],
            "improvements": ["Add more specific examples", "Quantify achievements", "Ask more clarifying questions"]
        }

    client = get_client()
    transcript = '\n'.join([f"[{m['role'].upper()}]: {m['content']}" for m in messages])
    prompt = (f"Review this interview for {role}. "
              f'Return ONLY JSON: {{"overall_score":<0-100>,"feedback_summary":"<2-3 sentences>","strengths":["<s>"],"improvements":["<i>"]}} '
              f'\n\nTranscript:\n{transcript[:6000]}')
    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{'role':'user','content':prompt}],
        temperature=0.3, max_tokens=600,
        response_format={'type':'json_object'},
    )
    return json.loads(response.choices[0].message.content)
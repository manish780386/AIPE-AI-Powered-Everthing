"""
Study Planner AI Service - with Mock fallback for development
"""
import json
from django.conf import settings


def get_client():
    from openai import OpenAI
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def _mock_plan(goal, duration_weeks, hours_per_day):
    days = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
    weekly_plan = []
    for w in range(1, duration_weeks + 1):
        weekly_plan.append({
            "week": w,
            "theme": f"Week {w} — {'Foundation' if w==1 else 'Core Concepts' if w<=duration_weeks//2 else 'Advanced Topics'}",
            "days": [
                {"day": d+1, "label": days[d],
                 "topics": [f"Topic {w}.{d+1}A", f"Topic {w}.{d+1}B"],
                 "hours": hours_per_day,
                 "tasks": [f"Read chapter {w*d+1}", f"Complete exercise set {d+1}", "Review notes"]}
                for d in range(7)
            ]
        })
    return {
        "overview": f"This {duration_weeks}-week plan will guide you through {goal}. You'll spend {hours_per_day} hours daily building from fundamentals to advanced topics.",
        "weekly_plan": weekly_plan,
        "milestones": [
            {"week": duration_weeks//3 or 1, "milestone": "Complete foundation modules", "check": "Can explain core concepts clearly"},
            {"week": (duration_weeks*2)//3 or 2, "milestone": "Finish core projects", "check": "Built 2-3 practice projects"},
            {"week": duration_weeks, "milestone": "Complete the full curriculum", "check": "Ready for real-world application"}
        ],
        "resources": [
            {"title": "Official Documentation", "url": "Search online", "type": "article"},
            {"title": "YouTube Tutorials", "url": "Search online", "type": "video"},
            {"title": "Practice Projects", "url": "Search online", "type": "practice"},
            {"title": "Online Course", "url": "Search online", "type": "course"}
        ]
    }


def generate_study_plan(goal, current_level, duration_weeks, hours_per_day, topics) -> dict:
    mock_mode = getattr(settings, 'MOCK_AI', False)
    if mock_mode:
        return _mock_plan(goal, duration_weeks, hours_per_day)

    client = get_client()
    topics_str = ', '.join(topics) if topics else 'as relevant to the goal'
    user_msg = (f"Goal: {goal}\nLevel: {current_level}\nDuration: {duration_weeks} weeks\n"
                f"Hours/day: {hours_per_day}\nTopics: {topics_str}\n\n"
                f"Generate a complete day-by-day study plan.")
    system = """You are an expert learning coach. Generate a personalised study plan.
Return ONLY valid JSON:
{"overview":"<2-3 sentences>",
"weekly_plan":[{"week":<int>,"theme":"<t>","days":[{"day":<1-7>,"label":"<Mon/Tue/...>","topics":["<t>"],"hours":<float>,"tasks":["<task>"]}]}],
"milestones":[{"week":<int>,"milestone":"<m>","check":"<c>"}],
"resources":[{"title":"<t>","url":"<url>","type":"video|article|course|book|practice"}]}"""

    response = client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[{'role':'system','content':system},{'role':'user','content':user_msg}],
        temperature=0.4, max_tokens=3000,
        response_format={'type':'json_object'},
    )
    return json.loads(response.choices[0].message.content)
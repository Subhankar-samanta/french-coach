# llm.py — Gemini API integration with full memory context

import os
import requests

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyDKRx6wTB5yAMyjcJ1h37C1bgwgOEaFmtY")

SYSTEM_PROMPT = """You are an expert French language coach specializing in helping students prepare for the TCF Canada exam.
You are encouraging, clear, and pedagogically effective.
You have access to the user's full learning history and memory — use it to personalize your responses, reference past mistakes, and build on what they already know.
Always respond in English unless the user writes in French or you are generating French exercises.
Keep responses concise and well-formatted for Telegram (use plain text, avoid markdown except for *bold* and line breaks).
When generating exercises, always number them and provide clear instructions."""


def _call_gemini_with_fallback(payload: dict) -> str:
    """Try multiple Gemini models, fall back if quota exceeded."""
    models_to_try = [
        "gemini-2.5-flash",
        "gemini-flash-latest",
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
    ]

    for model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            response = requests.post(
                f"{url}?key={GEMINI_API_KEY}",
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=30
            )
            if response.status_code == 429:
                continue
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except requests.exceptions.HTTPError:
            continue
        except requests.exceptions.RequestException as e:
            return f"Sorry, I couldn't connect to the AI engine. Please try again. (Error: {str(e)[:100]})"
        except (KeyError, IndexError):
            continue

    return (
        "⚠️ The AI engine is temporarily unavailable (API quota exceeded). "
        "Please try again in a few minutes. In the meantime, you can use /lesson to read your current lesson!"
    )


def call_gemini(prompt: str, conversation_history: list = None, memory_summary: str = "") -> str:
    """Call Gemini with prompt, conversation history, and memory summary."""
    contents = []

    # Add conversation history (last N messages for context)
    if conversation_history:
        for msg in conversation_history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append({
                "role": role,
                "parts": [{"text": msg["content"]}]
            })

    # Build final prompt with memory injected
    full_prompt = prompt
    if memory_summary:
        full_prompt = f"{memory_summary}\n\n{prompt}"

    contents.append({
        "role": "user",
        "parts": [{"text": full_prompt}]
    })

    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1024,
        }
    }

    return _call_gemini_with_fallback(payload)


def generate_exercises(lesson: dict, level: str, memory_summary: str = "") -> str:
    prompt = f"""Generate 3 French language exercises for a {level} level student based on this lesson:

Lesson: {lesson['title']}
Topic: {lesson['topic']}
Explanation: {lesson['explanation']}

Exercise types to include: mixed
- Include at least 1 multiple choice question (MCQ) with options A, B, C
- Include at least 1 fill-in-the-blank exercise
- Make exercises relevant to TCF Canada exam style
- If the user has practiced this topic before (see memory), make the exercises slightly harder or different from previous ones.

Format clearly with Exercise 1, Exercise 2, Exercise 3.
End with: "Reply with your answers (e.g., 1: A, 2: [your answer], 3: [your answer])" """

    return call_gemini(prompt, memory_summary=memory_summary)


def generate_tcf_test(level: str, lesson: dict, memory_summary: str = "") -> str:
    prompt = f"""Generate a TCF Canada style mini-test for a {level} level student.

Current lesson topic: {lesson['title']} — {lesson['topic']}

Create exactly 5 questions:
- 2 multiple choice questions (grammar/vocabulary) with options A, B, C, D
- 1 reading comprehension question (provide a short 3-4 sentence text, then ask a question)
- 1 fill-in-the-blank sentence
- 1 short writing prompt (ask them to write 2-3 sentences)

If the user has taken tests before (see memory), avoid repeating the same questions.

Number each question clearly. After the last question write:
"📝 Reply with your answers when ready!" """

    return call_gemini(prompt, memory_summary=memory_summary)


def correct_answers(user_answers: str, lesson: dict, level: str,
                    conversation_history: list = None, memory_summary: str = "") -> str:
    prompt = f"""A {level} level French student answered exercises based on this lesson: "{lesson['title']}".

Their answers: {user_answers}

Please:
1. Correct each answer (✅ correct or ❌ incorrect with the right answer)
2. Give a brief explanation for any mistakes
3. Reference their past performance if relevant (see memory above)
4. Provide an encouraging overall feedback message
5. Suggest what to focus on next based on their history

Be encouraging and pedagogical. Keep it concise."""

    return call_gemini(prompt, conversation_history, memory_summary)


def explain_concept(concept: str, lesson: dict, level: str,
                    conversation_history: list = None, memory_summary: str = "") -> str:
    prompt = f"""A {level} level French student is asking about: "{concept}"

This is related to their current lesson: {lesson['title']}
Lesson content: {lesson['explanation']}

Please explain this concept in simple, clear terms appropriate for a {level} level student.
Use examples in French with English translations.
If they've struggled with related topics before (see memory), address those specifically.
Keep the explanation concise (max 200 words)."""

    return call_gemini(prompt, conversation_history, memory_summary)


def free_chat(user_message: str, lesson: dict, level: str,
              conversation_history: list = None, memory_summary: str = "") -> str:
    prompt = f"""A {level} level French student says: "{user_message}"

Their current lesson: {lesson['title']} ({lesson['topic']})

Respond as their personal French coach. Use their learning history (see memory) to personalize your response.
If they're asking a French language question, answer it helpfully.
If they seem confused, offer to explain or practice.
If relevant, remind them they can use /practice, /topics, /lesson, or /test."""

    return call_gemini(prompt, conversation_history, memory_summary)

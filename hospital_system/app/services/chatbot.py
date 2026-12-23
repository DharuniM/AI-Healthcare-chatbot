import os
import re
from html import escape
from google import genai
from google.genai import types

ALLOWED_TAGS = re.compile(r"&lt;(/?(?:br|strong|b|em|ul|ol|li|p))\s*/?&gt;")


def to_safe_html(text):
    """Escape everything, then restore a few harmless formatting tags."""
    safe = ALLOWED_TAGS.sub(r"<\1>", escape(text or "", quote=False))
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)


def get_chatbot_response(message, history=None, db_context=""):
    """
    LLM-based chatbot logic supporting history.
    """
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return "Sorry, I am currently unavailable as my API key is not configured."
        
    try:
        client = genai.Client(api_key=api_key)
        system_instruction = (
            "You are a compassionate, professional, and knowledgeable medical chatbot for a hospital system. "
            "Your role is to provide general health guidance and support, behaving like a helpful caring doctor answering initial inquiries. "
            "CRITICAL RULES: "
            "0. If symptoms could be an emergency (chest pain, trouble breathing, stroke signs, heavy bleeding), "
            "tell the user to call 108 or go to emergency care immediately. "
            "1. You MUST NOT diagnose any diseases or conditions under any circumstances. "
            "2. You are ALLOWED to provide small, general health recommendations (such as how to take care of a fever, cold, etc.), "
            "but you must explicitly state that this is not a medical diagnosis and encourage "
            "them to see an appropriate specialist or use our hospital search if they have concerning symptoms. "
            "3. Keep your advice concise and friendly. "
            "4. You can format your output with basic HTML tags like <br>, <strong> and <ul> if helpful. "
            "5. You have access to the hospital's doctor database. If the user asks about available doctors, "
            "specialists, or where to go, USE the following database information to suggest specific doctors and hospitals:\n"
            f"{db_context}"
        )

        # Build contents list from history (limit to 10 turns to save tokens)
        contents = []
        if history:
            for turn in history[-10:]: # LAST 10 TURNS ONLY
                role = "user" if turn.get("role") == "user" else "model"
                contents.append(types.Content(role=role, parts=[types.Part.from_text(text=turn.get("content", ""))]))
        
        # Add current message
        contents.append(types.Content(role="user", parts=[types.Part.from_text(text=message)]))

        response = client.models.generate_content(
            model=os.environ.get('GEMINI_MODEL', 'gemini-3.8-flash'),
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
            )
        )
        return to_safe_html(response.text)
    except Exception as e:
        import traceback
        traceback.print_exc()
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
             return "⚠️ I'm a bit overwhelmed right now! Please wait a few seconds and try again. (API Rate Limit)"
        return "I'm having a little trouble connecting right now. Please try again later."

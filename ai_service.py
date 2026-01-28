import os
import logging
from google import genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_KEY)

async def generate_summary(title: str, content_snippet: str = "") -> str:
    """
    Generates a lead paragraph (max 20 words) using Gemini.
    """
    prompt = f"""
    Task: Write a summary (lead paragraph) for a startup news article.
    Constraint: STRICTLY maximum 20 words.
    Language: Russian.
    Input Title: {title}
    Input Context: {content_snippet}
    
    Output: Only the summary text.
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        logging.error(f"AI Generation Error: {e}")
        return "Краткое описание временно недоступно."
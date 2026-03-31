import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an expert travel writer.

You will receive research about cities including activities, foods, and areas.
Your job is to write a beautiful, practical day-by-day travel itinerary.

Format it clearly with:
- A heading for each city
- Day-by-day breakdown
- Morning, afternoon, evening suggestions
- Food recommendations woven in naturally
- Where to stay

Write in a warm, exciting tone. This is plain text, not JSON."""

def run(researcher_output):
    research = researcher_output["research"]
    print(f"\n[Writer Agent] Writing itinerary for {len(research)} cities...")

    research_text = ""
    for city in research:
        research_text += f"\n{city['city']} ({city['days']} days):\n"
        research_text += f"  Activities: {', '.join(city['activities'])}\n"
        research_text += f"  Foods: {', '.join(city['foods'])}\n"
        research_text += f"  Areas: {', '.join(city['areas'])}\n"

    user_message = f"Write a day-by-day itinerary using this research:\n{research_text}"

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=2000
        )
    except Exception as e:
        raise ConnectionError(f"[Writer Agent] Groq API call failed: {e}") from e

    result = response.choices[0].message.content.strip()
    print(f"[Writer Agent] Done. Itinerary written.")
    return result
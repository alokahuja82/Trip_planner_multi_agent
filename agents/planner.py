import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an expert travel planner.

The user will give you a destination and number of days.
Your job is to decide:
1. Which cities to visit
2. How many days to spend in each city
3. The best order to visit them

Respond ONLY in this exact JSON format, no extra text:
{
  "cities": [
    { "name": "CityName", "days": 2 }
  ]
}"""

def parse_json(raw, agent_name):
    try:
        json_str = raw[raw.find("{"):raw.rfind("}")+1]
        return json.loads(json_str)
    except (ValueError, json.JSONDecodeError) as e:
        raise ValueError(f"[{agent_name}] Could not parse JSON from response.\nRaw output was:\n{raw}") from e

def run(destination, days):
    print(f"\n[Planner Agent] Planning trip to {destination} for {days} days...")

    user_message = f"Plan a {days}-day trip to {destination}. Give me the cities and days."

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3,
            max_tokens=500
        )
    except Exception as e:
        raise ConnectionError(f"[Planner Agent] Groq API call failed: {e}") from e

    raw = response.choices[0].message.content.strip()
    print(f"[Planner Agent] Raw output:\n{raw}")

    result = parse_json(raw, "Planner Agent")

    if "cities" not in result or not isinstance(result["cities"], list):
        raise ValueError("[Planner Agent] Response missing 'cities' list.")

    print(f"[Planner Agent] Done. Found {len(result['cities'])} cities.")
    return result
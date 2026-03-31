import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are an expert travel researcher.

You will receive a list of cities with the number of days to spend in each.
For each city, find the top things to do, must-eat foods, and best areas to stay.

Respond ONLY in this exact JSON format, no extra text:
{
  "research": [
    {
      "city": "CityName",
      "days": 2,
      "activities": ["activity 1", "activity 2", "activity 3"],
      "foods": ["food 1", "food 2"],
      "areas": ["area 1", "area 2"]
    }
  ]
}"""

def parse_json(raw, agent_name):
    try:
        json_str = raw[raw.find("{"):raw.rfind("}")+1]
        return json.loads(json_str)
    except (ValueError, json.JSONDecodeError) as e:
        raise ValueError(f"[{agent_name}] Could not parse JSON from response.\nRaw output was:\n{raw}") from e

def run(planner_output):
    cities = planner_output["cities"]
    print(f"\n[Researcher Agent] Researching {len(cities)} cities...")

    city_list = "\n".join(
        [f"- {c['name']}: {c['days']} days" for c in cities]
    )

    user_message = f"Research these cities for my trip:\n{city_list}"

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3,
            max_tokens=1500
        )
    except Exception as e:
        raise ConnectionError(f"[Researcher Agent] Groq API call failed: {e}") from e

    raw = response.choices[0].message.content.strip()
    print(f"[Researcher Agent] Raw output:\n{raw}")

    result = parse_json(raw, "Researcher Agent")

    if "research" not in result or not isinstance(result["research"], list):
        raise ValueError("[Researcher Agent] Response missing 'research' list.")

    print(f"[Researcher Agent] Done. Researched {len(result['research'])} cities.")
    return result
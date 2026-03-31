# Trip Planner — Multi-Agent AI System

A multi-agent AI system that transforms a simple travel request into a complete day-by-day itinerary by coordinating three specialized AI agents in a sequential pipeline.

---

## Overview

Most AI applications use a single LLM to handle everything. This project takes a different approach — it breaks the problem into focused sub-tasks and assigns each to a dedicated agent. The result is higher quality output, clearer reasoning, and a system that's easy to extend.

You type: `"Japan, 5 days"`
You get: A complete, structured, day-by-day travel itinerary saved to a file.

---

## Architecture
```
┌─────────────────────────────────────────────────────────┐
│                        User Input                        │
│                  "Japan, 5 days"                         │
└─────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│                     Orchestrator                         │
│                      main.py                             │
│         Controls flow · Passes data · Handles errors     │
└──────┬───────────────┬──────────────────┬───────────────┘
       │               │                  │
       ▼               ▼                  ▼
┌──────────────┐              (sequential, not parallel)
│    Agent 1   │
│   Planner    │  ── picks cities + day splits ──►  JSON
└──────┬───────┘
       │
       ▼
┌──────────────┐
│    Agent 2   │
│  Researcher  │  ── finds activities, food, areas ──►  JSON
└──────┬───────┘
       │
       ▼
┌──────────────┐
│    Agent 3   │
│    Writer    │  ── formats day-by-day itinerary ──►  Plain text
└──────┬───────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│                    Final Output                          │
│         Printed to terminal + saved to .txt file         │
└─────────────────────────────────────────────────────────┘
```

---

## Agent Design

Each agent is an independent module with a single responsibility. They communicate exclusively through structured JSON — the output of one becomes the input of the next. The Writer, being the last agent, returns natural text since its output goes directly to the user.

### Planner Agent
**Role:** Converts a vague user request into a structured city plan.  
**Input:** Destination string + number of days  
**Output:** JSON list of cities with day allocations  
**Why it exists:** The Researcher needs clean structured data, not raw human input. The Planner bridges that gap.
```json
{
  "cities": [
    { "name": "Tokyo", "days": 3 },
    { "name": "Kyoto", "days": 2 }
  ]
}
```

### Researcher Agent
**Role:** Enriches the city plan with travel-specific knowledge.  
**Input:** Planner's JSON output  
**Output:** JSON with activities, foods, and areas per city  
**Why it exists:** Separating research from writing keeps each agent focused. The Writer doesn't need to think — it just formats.
```json
{
  "research": [
    {
      "city": "Tokyo",
      "days": 3,
      "activities": ["Shibuya Crossing", "Meiji Shrine", "Tokyo Skytree"],
      "foods": ["Sushi", "Ramen", "Yakitori"],
      "areas": ["Shibuya", "Shinjuku", "Asakusa"]
    }
  ]
}
```

### Writer Agent
**Role:** Transforms raw research into a readable, engaging itinerary.  
**Input:** Researcher's JSON output  
**Output:** Formatted plain text itinerary  
**Why it exists:** Writing quality improves significantly when the agent only has to focus on tone and structure, not on deciding what to include.

---

## Key Design Decisions

**Structured JSON between agents**  
Agents don't pass freeform text to each other — they pass typed JSON. This makes the pipeline reliable and easy to debug. If an agent returns unexpected output, it fails loudly with a clear error rather than silently corrupting downstream results.

**Low temperature for logic, higher for creativity**  
The Planner and Researcher use `temperature=0.3` — they need to be precise and consistent. The Writer uses `temperature=0.7` — it benefits from more expressive language.

**Orchestrator owns the flow**  
Agents never call each other directly. `main.py` is the single source of truth for execution order and data passing. This makes it trivial to add, remove, or reorder agents without touching agent code.

**Error handling at every layer**  
Every API call is wrapped in a try/except. JSON parsing validates structure after parsing. User input is validated before any agent runs. Failures surface with the agent name and raw output so debugging is fast.

---

## Project Structure
```
trip-planner/
│
├── main.py                 # Orchestrator — runs the full pipeline
├── app.py                  # Streamlit web UI
├── requirements.txt
├── .env                    # API key (not committed)
│
├── agents/
│   ├── __init__.py
│   ├── planner.py          # Agent 1
│   ├── researcher.py       # Agent 2
│   └── writer.py           # Agent 3
│
└── itineraries/            # Auto-created, stores generated trips
    └── Japan_5days_2024-01-15_14-30.txt
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.x |
| LLM Inference | Groq API — Llama 3.3 70B |
| Agent Orchestration | Custom pipeline (main.py) |
| Web UI | Streamlit |
| Environment | python-dotenv |

---

## Concepts Demonstrated

- **Multi-agent pipeline pattern** — sequential agent chaining with clean handoffs
- **Structured LLM output** — enforcing JSON responses for reliable agent communication
- **Separation of concerns** — each agent owns exactly one responsibility
- **Orchestrator pattern** — centralised flow control and data routing
- **Prompt engineering** — system prompts that give each agent a distinct identity and output contract
- **Production error handling** — failures caught and surfaced at every layer

---

## Setup
```bash
git clone https://github.com/your-username/trip-planner-multi-agent.git
cd trip-planner-multi-agent
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Add your Groq API key to a `.env` file:
```
GROQ_API_KEY=your_key_here
```

Get a free key at [console.groq.com](https://console.groq.com)

**Run CLI:**
```bash
python main.py
```

**Run Web UI:**
```bash
streamlit run app.py
```
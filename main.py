from agents.planner import run as planner_run
from agents.researcher import run as researcher_run
from agents.writer import run as writer_run
from datetime import datetime
import os

def save_itinerary(destination, days, itinerary):
    os.makedirs("itineraries", exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"itineraries/{destination.replace(' ', '_')}_{days}days_{date_str}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"Trip to {destination} — {days} days\n")
        f.write(f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}\n")
        f.write("="*50 + "\n\n")
        f.write(itinerary)

    print(f"\n[Saved] Itinerary saved to: {filename}")
    return filename

def get_user_input():
    destination = input("Where do you want to go? ").strip()
    if not destination:
        raise ValueError("Destination cannot be empty.")

    days_input = input("How many days? ").strip()
    if not days_input.isdigit() or int(days_input) < 1:
        raise ValueError("Number of days must be a positive number.")

    return destination, int(days_input)

def run_trip_planner(destination, days):
    print(f"\n{'='*50}")
    print(f"Trip Planner: {destination} for {days} days")
    print(f"{'='*50}")

    planner_output = planner_run(destination, days)
    researcher_output = researcher_run(planner_output)
    final_itinerary = writer_run(researcher_output)

    print(f"\n{'='*50}")
    print("YOUR ITINERARY")
    print(f"{'='*50}")
    print(final_itinerary)

    save_itinerary(destination, days, final_itinerary)

    return final_itinerary

if __name__ == "__main__":
    try:
        destination, days = get_user_input()
        run_trip_planner(destination, days)
    except ValueError as e:
        print(f"\n[Input Error] {e}")
    except ConnectionError as e:
        print(f"\n[API Error] {e}")
        print("Check your Groq API key in .env and your internet connection.")
    except Exception as e:
        print(f"\n[Unexpected Error] {e}")
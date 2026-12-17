import json
import sys
import os

# Allow importing from core/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.memory import store_memory


def seed():
    with open("data/seed_deals.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    print("1. Seeding Playbook Memory (playbook_global)...")
    for item in data["playbook_memories"]:
        text = (
            f"[{item['outcome']}] {item['deal_name']} ({item['arr']}) | "
            f"Objection: {item['objection']} | Competitor: {item['competitor']} | "
            f"Tactic Used: {item['tactic_used']} | Lesson: {item['lesson']}"
        )
        res = store_memory("playbook_global", text, metadata={"outcome": item["outcome"], "deal": item["deal_name"]})
        print(f"   -> {item['deal_name']}: {res['status']}")

    deal = data["active_deal"]
    deal_id = deal["deal_id"]
    print(f"\n2. Seeding Active Deal Memory ({deal_id} - {deal['company']})...")
    for call in deal["calls"]:
        text = (
            f"Call {call['call_number']} ({call['date']}) with {call['stakeholder']}: "
            f"{call['summary']}"
        )
        res = store_memory(deal_id, text, metadata={"call_number": call["call_number"], "stakeholder": call["stakeholder"]})
        print(f"   -> Call {call['call_number']}: {res['status']}")

    print("\nSeeding complete! Your Hindsight memory banks are ready.")


if __name__ == "__main__":
    seed()
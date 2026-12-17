# DealMem AI

**A B2B sales assistant that actually remembers your last call.**

Built for **HackwithHyderabad 4.0** using **Hindsight** persistent memory and **Groq**.

---

## Why I Built This
In B2B sales, deals rarely happen in a single call. By Call 4, critical details are scattered across notes, emails, and different stakeholders—who approved the budget, what security asked for, which competitor came up, and what timeline was promised.

Most AI sales tools only summarize one call at a time. They forget what happened two weeks ago, and they don't learn which responses actually help close deals. I built **DealMem AI** to fix that by giving the agent persistent memory across the entire deal cycle.

---

## What It Does
DealMem AI uses two separate **Hindsight** memory banks to give reps context-aware advice before their next call:

1. **Account Memory (`account_novapay`)**  
   Keeps track of every call, stakeholder, budget number, timeline, and competitor for a specific prospect.
2. **Playbook Memory (`playbook_global`)**  
   Stores winning and losing tactics from past deals so the agent can recommend strategies that actually worked instead of generic textbook advice.

To make it easy to test and resilient during live demos, `core/memory.py` syncs with Hindsight Cloud and keeps a local JSON mirror (`data/local_memory_store.json`).

---

## Key Features
* **Memory vs. No-Memory Comparison (Tab 1):** Run the exact same sales question side-by-side. The stateless LLM gives generic advice, while DealMem AI recalls Call 1's $50,000 Q3 budget, Call 2's SOC 2 and Competitor X concerns, and recommends a proven 2-phase pilot tactic from a past win (*FinEdge Analytics*).
* **Cross-Call Contradiction & Risk Detection (Tab 2):** Paste notes from a new call and let the agent check them against earlier memories. If a stakeholder contradicts an earlier budget or timeline commitment, it flags the risk (`LOW` / `MEDIUM` / `HIGH`) and saves the update.
* **Hindsight Memory Explorer (Tab 3):** A live, transparent view of everything currently stored in both `account_novapay` and `playbook_global`.
* **Fallback-Safe Groq Engine:** Runs on Groq with automatic model fallback and clean error handling so the UI doesn't break if a call times out.

---

## Project Structure
```text
dealmem-ai/
├── .env                  # Local API keys (ignored by Git)
├── .gitignore            # Keeps .env, venv/, and __pycache__/ out of GitHub
├── requirements.txt      # Python dependencies
├── README.md             # Project overview and setup
├── app.py                # 3-tab Streamlit dashboard
├── data/
│   └── seed_deals.json   # Synthetic 5-call B2B sales dataset (NovaPay Systems)
├── core/
│   ├── memory.py         # Hindsight Cloud wrapper + local JSON backup
│   ├── agent.py          # Groq reasoning engine & contradiction detector
│   └── prompts.py        # System prompts for each mode
└── scripts/
    └── seed_hindsight.py # Seeds Account and Playbook memory banks

Run It Locally
1. Clone the repository

Bash
git clone [https://github.com/chethan871/dealmem-ai.git](https://github.com/chethan871/dealmem-ai.git)
cd dealmem-ai
2. Set up a virtual environment

Bash
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Mac / Linux
source venv/bin/activate
3. Install dependencies

Bash
pip install -r requirements.txt
4. Add your API keys

Create a .env file in the root folder:

Code snippet
GROQ_API_KEY=your_groq_api_key_here
HINDSIGHT_API_KEY=your_hindsight_api_key_here
HINDSIGHT_BASE_URL=[https://api.hindsight.vectorize.io](https://api.hindsight.vectorize.io)
5. Seed the memory banks and launch the app

Bash
python scripts/seed_hindsight.py
streamlit run app.py
Then open http://localhost:8501 in your browser.

Tech Stack
Memory: Hindsight Cloud

LLM:Grok

UI:Streamlit

Backend:Python, Requests, Pydantic, Python-Dotenv


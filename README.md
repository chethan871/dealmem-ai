# DealMem AI

**A conversational B2B sales agent that remembers every call and takes action.**

Built for **HackwithHyderabad 4.0** using **Hindsight** persistent memory and **Groq**.

---

## Why I Built This
In B2B sales, deals rarely happen in a single call. By Call 4, key details are scattered across notes, emails, and different stakeholders—who approved the budget, what security asked for, which competitor came up, and what timeline was promised.

Most AI sales tools only summarize one call at a time and behave like static forms. They forget what happened two weeks ago, and they don't learn which responses actually help close deals. I built **DealMem AI** as an interactive, task-driven sales agent with persistent memory across the entire deal cycle.

---

## How It Works
Instead of switching between separate forms, you talk to **DealMem AI** directly through a conversational chat interface—or trigger one-click **Quick Agent Tasks** from the sidebar.

Under the hood, the agent uses two separate **Hindsight** memory banks:
1. **Account Memory (`account_novapay`)**  
   Tracks every call, stakeholder, budget number, timeline, and competitor for the active prospect.
2. **Playbook Memory (`playbook_global`)**  
   Stores winning and losing tactics from past deals so the agent recommends strategies that actually worked instead of generic textbook advice.

To stay fast and resilient during live demos, `core/memory.py` syncs with Hindsight Cloud and maintains a local JSON mirror (`data/local_memory_store.json`).

---

## Key Features
- **Conversational Chat Interface:** Ask questions naturally about your active deal (*NovaPay Systems — $50,000 ARR*) and inspect the exact Hindsight memories recalled inside each response.
- **One-Click Quick Agent Tasks:**
  - **Brief me before Call 4:** Generates a concise pre-call briefing from all prior calls.
  - **Handle 20% Discount Objection:** Recommends a proven playbook tactic (like a 2-phase pilot) instead of a flat discount.
  - **Log Call & Detect Risk:** Automatically checks new call notes against earlier memories for cross-call contradictions (`LOW` / `MEDIUM` / `HIGH`) and saves the update into Hindsight.
  - **Draft Follow-Up Email:** Writes a tailored, context-aware email to stakeholders.
- **Live Hindsight Memory Banks (Sidebar):** Expandable view showing everything currently stored in `account_novapay` and `playbook_global`.
- **Fallback-Safe Groq Engine:** Runs on Groq with automatic model fallback and clean error handling so the UI stays responsive.

---

## Project Structure
```text
dealmem-ai/
├── .env                  # Local API keys (ignored by Git)
├── .gitignore            # Keeps .env, venv/, and __pycache__/ out of GitHub
├── requirements.txt      # Python dependencies
├── README.md             # Project overview and setup
├── app.py                # Conversational Streamlit agent UI & Quick Tasks
├── data/
│   ├── seed_deals.json   # Synthetic 5-call B2B sales dataset (NovaPay Systems)
│   └── local_memory_store.json # Local mirror for fast, resilient memory lookup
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

LLM: Groq

UI: Streamlit

Backend: Python, Requests, Pydantic, Python-Dotenv

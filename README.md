# Digital Twin Career Engine

## 5-Layer Architecture

### Layer 1 — Platform (MCP Integration)
- Antigravity IDE installed and connected to NotebookLM via `notebooklm-mcp-server`
- MCP config at `C:\Users\Lenovo\.gemini\antigravity\mcp_config.json`
- `run_mcp.py` wrapper suppresses startup banner for clean JSON-RPC communication
- Antigravity agent queries the NotebookLM notebook directly using the shared notebook URL
- Extracted skills feed into `data/your_skills.json` for the ML layer
- UI dashboard was vibe-coded and iterated using Antigravity's agent-assisted mode

### Layer 2 — Model
- `scikit-learn` TF-IDF vectorizer converts skill strings into vectors
- Cosine similarity compares user vector against 20 real job profiles
- Outputs `career_predictions.json`: top 3 jobs + missing skills per role

### Layer 3 — Agent
- Autonomous loop: reads missing skills → DuckDuckGo search → fetches top 3 pages
- BeautifulSoup parses HTML; GPT-4o selects the best resource per skill gap
- Outputs `learning_resources.json` with URLs and rationale

### Layer 4 — Application
- Streamlit dashboard with 4 modules:
  - Balance Wheel: Plotly radar charts for hard vs soft skills
  - RPG Tech Tree: Visual job match scores + locked skill nodes
  - Live Coach Chatbot: GPT-4o chat with Roast Mode toggle
  - Semester Wrapped: Shareable card + LinkedIn caption generator

### Layer 5 — Infrastructure
| Component | Runs on |
|---|---|
| Streamlit server | Local CPU |
| ML scripts (scikit-learn) | Local CPU |
| PDF extraction (pdfplumber) | Local CPU |
| GPT-4o API calls | OpenAI cloud |
| DuckDuckGo web search | Remote HTTP |
| BeautifulSoup parsing | Local CPU |

## Setup
```bash
pip install openai scikit-learn pandas numpy plotly streamlit \
            python-dotenv requests beautifulsoup4 pdfplumber pillow
```

Add your key to `.env`:
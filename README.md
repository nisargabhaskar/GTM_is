# GTM Intelligence Platform

AI-powered customer insight analyzer that converts raw feedback into actionable Go-To-Market strategy.

## What it does

- **Input**: Paste or upload customer transcripts, reviews, support tickets, interview notes
- **Extracts**: Key themes, pain points, product opportunities
- **Outputs**: GTM positioning, ICP signals, messaging angles, sales enablement talking points, enterprise outreach email templates

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

On Windows:
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Run the server

```bash
uvicorn main:app --reload --port 8000
```

### 4. Open the app

Navigate to: http://localhost:8000

## Usage

1. **Paste text** — Drop in customer feedback, support tickets, interview transcripts, G2/Capterra reviews
2. **Or upload a file** — `.txt`, `.csv`, `.md`, `.json` up to ~50KB
3. **Add context** (optional) — e.g. "B2B SaaS, HR automation platform targeting mid-market"
4. Click **Generate GTM Insights**

## Output sections

| Section | Description |
|---|---|
| Executive Summary | High-level narrative of what customers are experiencing |
| Key Themes | Recurring topics with frequency weighting |
| Pain Points | Critical/major/minor issues with severity and affected segments |
| Product Opportunities | GTM-relevant gaps with urgency signals |
| GTM Recommendations | Positioning, ICP signals, messaging angles, sales talking points, competitive wedges |
| Outreach Template | Ready-to-use enterprise email with subject, opening, value prop, CTA |

## API endpoints

- `POST /api/analyze` — JSON body: `{ "text": "...", "context": "..." }`
- `POST /api/analyze-file` — Multipart form: `file` + `context`
- `GET /docs` — Interactive API docs (FastAPI Swagger UI)

## Stack

- **Backend**: Python, FastAPI, Anthropic SDK (Claude Opus)
- **Frontend**: Vanilla HTML/CSS/JS (single file, no build step)
- **LLM**: Claude Opus via structured JSON prompt engineering

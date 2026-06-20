# Regulatory PDF Intelligence Agent

> **Google 5-Day AI Agents Intensive — Capstone Hackathon Project**  
> Author: Corinne Bergès | Atos France, Toulouse / Data & AI
> June 20, 2026

---

## What it does

This agent autonomously finds publicly available regulatory and normative documents, extracts structured compliance rules from them, and outputs a machine-readable JSON catalogue ready to be injected into any rule engine.

**Business problem:** Organizations operating in regulated industries (railway, energy, cybersecurity, finance, healthcare) must continuously track normative requirements scattered across hundreds of PDF documents. Manual extraction is slow, error-prone, and expensive. This agent automates the full pipeline.

**Example:** Ask the agent to extract cybersecurity rules from NIST standards → it downloads the PDFs, extracts every normative sentence (SHALL, MUST, REQUIRED), classifies each rule by category and criticality, and saves a structured `rules_output.json` — in under 30 seconds.

---

## Demonstrated course concepts

| Concept | How it is demonstrated |
|---|---|
| ✅ **Antigravity** | Used for interactive agent sessions with `/browser` capability (see demo video) |
| ✅ **Agent Skills** | `GEMINI.md` defines the agent's role, behavior, output schema, and security rules |
| ✅ **MCP Server** | `.antigravity/settings.json` configures `mcp-server-fetch` for document retrieval |
| ✅ **Security** | Domain allowlist + user confirmation required before any file is written |
| ✅ **Deployability** | Python virtual environment + `requirements.txt` for reproducible setup |

---

## Architecture

```
User query: "Extract cybersecurity rules from NIST SP 800-82"
        ↓
[Agent Orchestrator] — run_agent()
        ↓
Tool 1: fetch_pdf_text()       ← MCP-style tool: downloads PDF from allowed domains only
        ↓
Tool 2: extract_rules_from_text()  ← Agent skill: detects normative sentences (SHALL/MUST)
        ↓
Tool 3: save_rules()           ← Security: asks user confirmation before writing
        ↓
Output: rules_output.json
```

---

## Quickstart

```bash
# 1. Clone the repo
git clone https://github.com/corinne3/regulatory-pdf-agent.git
cd regulatory-pdf-agent

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the agent
python regulatory_agent.py
```

The agent will:
1. Download 2 public NIST PDFs (NIST SP 800-82 Rev.3 and NIST CSF 2.0)
2. Extract normative rules automatically
3. Ask for your confirmation before saving
4. Write `rules_output.json` with all extracted rules

---

## Output format

Each extracted rule follows this schema:

```json
{
  "rule_id": "NIST-SP-800-82-Rev3-006",
  "source_document": "NIST SP 800-82 Rev.3",
  "section": "Auto-extracted",
  "rule_text": "OT security objectives typically prioritize integrity and availability, followed by confidentiality, but also must consider safety as an overarching priority.",
  "category": "Safety",
  "criticality": "High"
}
```

| Field | Description |
|---|---|
| `rule_id` | Unique identifier: `{standard}-{sequence}` |
| `source_document` | Source standard name and version |
| `section` | Section reference (auto-extracted or manual) |
| `rule_text` | Full normative sentence from the document |
| `category` | Safety / Security / Quality / Process / Technical |
| `criticality` | High (SHALL/MUST) / Medium (SHOULD) / Low |

---

## Security design

- **Domain allowlist:** the agent only fetches from pre-approved official domains (nvlpubs.nist.gov, cisa.gov, eur-lex.europa.eu, etc.)
- **Confirmation gate:** the agent always asks for user confirmation before writing any file
- **No credentials stored:** no API keys, no passwords anywhere in the codebase
- **Read-only by default:** the agent never modifies existing files without explicit approval

---

## Business value for Atos

This demonstrator is directly transferable to any Atos client in a regulated sector:

- **Railway (SNCF, DB, Infrabel):** extract rules from EN 50128, EN 50129, EN 50159
- **Energy:** extract rules from IEC 62443, NERC CIP
- **Healthcare:** extract rules from MDR 2017/745, ISO 13485
- **Finance:** extract rules from DORA, Basel III, MiFID II
- **Cybersecurity:** extract rules from NIS2, ISO 27001, NIST CSF

The rule engine output (JSON) is designed to feed directly into automated compliance validation pipelines — such as the Mistral NG documentary coherence validation system developed at Atos SmartSI.

---

## Files

| File | Description |
|---|---|
| `regulatory_agent.py` | Main agent script |
| `GEMINI.md` | Agent skill definition (Antigravity) |
| `rules_output.json` | Sample output with 31 extracted rules |
| `requirements.txt` | Python dependencies |
| `.antigravity/settings.json` | MCP server configuration |

---

## Dependencies

- Python 3.11+
- `pdfplumber` — PDF text extraction

"""
Regulatory PDF Intelligence Agent
==================================
Finds public regulatory documents, extracts structured rules, outputs JSON.
Hackathon: Google 5-Day AI Agents Intensive - Capstone Project
Author: Corinne / Atos SmartSI
"""

import json
import re
import urllib.request
import urllib.parse
import tempfile
import os
from pathlib import Path
from datetime import datetime
import pdfplumber

# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────

OUTPUT_FILE = "rules_output.json"
LOG_FILE = "agent_log.txt"

PUBLIC_SOURCES = {
    "NIST SP 800-82": {
        "url": "https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-82r3.pdf",
        "domain": "Industrial Control Systems Security",
        "standard": "NIST SP 800-82 Rev.3"
    },
    "NIST CSF": {
        "url": "https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf",
        "domain": "Cybersecurity Framework",
        "standard": "NIST CSF 2.0"
    }
}

ALLOWED_DOMAINS = [
    "nvlpubs.nist.gov",
    "csrc.nist.gov",
    "cisa.gov",
    "eur-lex.europa.eu",
    "publications.europa.eu",
    "legifrance.gouv.fr",
]


def is_allowed_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return any(parsed.netloc.endswith(domain) for domain in ALLOWED_DOMAINS)


def log(message: str):
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def fetch_pdf_text(url: str, max_pages: int = 30) -> str:
    """MCP-style tool: downloads a PDF and extracts clean text using pdfplumber."""
    if not is_allowed_url(url):
        raise ValueError(f"SECURITY: Domain not in allowlist for URL: {url}")

    log(f"FETCH → {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "RegulatoryAgent/1.0"})

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw = response.read()

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(raw)
            tmp_path = tmp.name

        log(f"PDF downloaded ({len(raw)//1024} KB), extracting text...")

        text_pages = []
        with pdfplumber.open(tmp_path) as pdf:
            for i, page in enumerate(pdf.pages[:max_pages]):
                page_text = page.extract_text()
                if page_text:
                    text_pages.append(page_text)

        os.unlink(tmp_path)
        full_text = "\n".join(text_pages)
        log(f"EXTRACTED {len(full_text)} chars from {len(text_pages)} pages")
        return full_text

    except Exception as e:
        log(f"FETCH ERROR: {e}")
        return ""


def extract_rules_from_text(text: str, standard_name: str, domain: str) -> list:
    """Agent skill: identifies normative rule sentences in regulatory text."""
    log(f"EXTRACT RULES from {standard_name} ({len(text)} chars)")

    rules = []
    rule_counter = 1
    seen_texts = set()

    sentences = re.split(r'(?<=[.!?])\s+', text)

    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 40 or len(sentence) > 500:
            continue
        if not re.search(r'\b(shall|must|is required|are required|should)\b', sentence, re.IGNORECASE):
            continue

        key = sentence[:80].lower()
        if key in seen_texts:
            continue
        seen_texts.add(key)

        s_lower = sentence.lower()
        if re.search(r'\b(shall|must|is required|are required)\b', s_lower):
            criticality = "High"
        elif "should" in s_lower:
            criticality = "Medium"
        else:
            criticality = "Low"

        if any(w in s_lower for w in ["authenticat", "password", "access control", "encrypt", "cyber", "credential"]):
            category = "Security"
        elif any(w in s_lower for w in ["safety", "hazard", "risk", "emergency", "incident"]):
            category = "Safety"
        elif any(w in s_lower for w in ["document", "record", "report", "audit", "log"]):
            category = "Quality"
        elif any(w in s_lower for w in ["process", "procedure", "manage", "govern"]):
            category = "Process"
        else:
            category = "Technical"

        rule_id = f"{standard_name.replace(' ', '-').replace('.', '')}-{rule_counter:03d}"

        rules.append({
            "rule_id": rule_id,
            "source_document": standard_name,
            "section": "Auto-extracted",
            "rule_text": sentence,
            "category": category,
            "criticality": criticality
        })

        rule_counter += 1
        if rule_counter > 25:
            break

    log(f"EXTRACTED {len(rules)} rules from {standard_name}")
    return rules


def save_rules(rules: list, output_path: str, require_confirmation: bool = True) -> bool:
    """Security feature: asks for user confirmation before writing file."""
    print(f"\n{'='*60}")
    print(f"AGENT: Ready to save {len(rules)} rules to '{output_path}'")
    print(f"Preview of first rule:")
    print(json.dumps(rules[0], indent=2, ensure_ascii=False))
    print(f"{'='*60}")

    if require_confirmation:
        answer = input("\nConfirm writing output file? (yes/no): ").strip().lower()
        if answer not in ("yes", "y", "oui", "o"):
            log("SAVE CANCELLED by user.")
            return False

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2, ensure_ascii=False)

    log(f"SAVED {len(rules)} rules → {output_path}")
    return True


def run_agent(query: str = "Extract cybersecurity rules from public NIST standards"):
    """
    Main agent loop:
    1. Select relevant public sources
    2. Fetch PDFs (MCP-style tool)
    3. Extract rules (agent skill)
    4. Save with confirmation (security)
    """
    log("="*50)
    log(f"AGENT START: {query}")
    log("="*50)

    all_rules = []

    for source_name, source_info in PUBLIC_SOURCES.items():
        log(f"\n── Processing: {source_name} ──")

        text = fetch_pdf_text(source_info["url"])
        if not text:
            log(f"SKIP: could not fetch {source_name}")
            continue

        rules = extract_rules_from_text(
            text,
            standard_name=source_info["standard"],
            domain=source_info["domain"]
        )
        all_rules.extend(rules)

    if all_rules:
        saved = save_rules(all_rules, OUTPUT_FILE, require_confirmation=True)
        if saved:
            print(f"\n✅ Done! {len(all_rules)} rules saved to {OUTPUT_FILE}")
    else:
        log("No rules extracted. Check sources or network access.")

    log("AGENT END")
    return all_rules


if __name__ == "__main__":
    run_agent()

    
"""
AI Financial Due Diligence Assistant
Portfolio-safe helper script for local document screening.

Features:
- Reads .txt files from a folder
- Extracts source-backed snippets by risk category
- Scores financial red flags
- Generates a JSON due diligence output
- Optional Gemini API prompt template included, but the script works without an API key

This is not investment advice. Use analyst review before relying on any output.
"""

import argparse
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple


RISK_KEYWORDS = {
    "revenue_quality": [
        "revenue recognition", "customer concentration", "one-time revenue",
        "churn", "deferred revenue", "contract asset"
    ],
    "margin_pressure": [
        "margin decline", "gross margin", "ebitda margin", "pricing pressure",
        "cost inflation", "high discounting"
    ],
    "debt_liquidity": [
        "debt covenant", "liquidity", "cash flow", "working capital",
        "refinancing", "going concern"
    ],
    "related_party": [
        "related party", "promoter entity", "associate company",
        "arm's length", "director interest"
    ],
    "legal_regulatory": [
        "litigation", "regulatory", "penalty", "investigation",
        "compliance", "license"
    ],
    "audit_quality": [
        "qualified opinion", "emphasis of matter", "internal control weakness",
        "material weakness", "auditor resignation"
    ],
}


def read_documents(folder: Path) -> List[Dict]:
    docs = []
    for path in sorted(folder.glob("*.txt")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        docs.append({"source": path.name, "text": text})
    return docs


def split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
    return [p.strip() for p in parts if len(p.strip()) > 20]


def find_snippets(docs: List[Dict]) -> Dict[str, List[Dict]]:
    findings: Dict[str, List[Dict]] = {k: [] for k in RISK_KEYWORDS}
    for doc in docs:
        sentences = split_sentences(doc["text"])
        for category, keywords in RISK_KEYWORDS.items():
            for sent in sentences:
                low = sent.lower()
                matched = [kw for kw in keywords if kw in low]
                if matched:
                    findings[category].append({
                        "source": doc["source"],
                        "matched_keywords": matched,
                        "snippet": sent[:500]
                    })
    return findings


def score_findings(findings: Dict[str, List[Dict]]) -> List[Dict]:
    scored = []
    for category, hits in findings.items():
        count = len(hits)
        severity = 3 if count >= 3 else 2 if count >= 1 else 1
        likelihood = 3 if count >= 5 else 2 if count >= 2 else 1
        scored.append({
            "category": category,
            "hit_count": count,
            "severity": severity,
            "likelihood": likelihood,
            "score": severity * likelihood,
            "top_sources": sorted({h["source"] for h in hits})[:5],
            "sample_snippets": hits[:3]
        })
    return sorted(scored, key=lambda x: x["score"], reverse=True)


def build_summary(scored: List[Dict]) -> Dict:
    critical = [x for x in scored if x["score"] >= 6]
    return {
        "overall_status": "Needs Analyst Review" if critical else "Low Initial Red-Flag Density",
        "critical_categories": [x["category"] for x in critical],
        "top_questions_for_management": [
            "What explains recent revenue and margin movement?",
            "Are there any customer, supplier, partner-bank or promoter concentration risks?",
            "Are all related-party transactions on arm's-length terms and board-approved?",
            "What is the liquidity runway under downside scenarios?",
            "Are there any pending regulatory, legal, audit or compliance matters?"
        ]
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", default="sample_dd_docs", help="Folder containing .txt files")
    parser.add_argument("--out", default="dd_output.json", help="Output JSON file")
    args = parser.parse_args()

    folder = Path(args.docs)
    if not folder.exists():
        raise FileNotFoundError(f"Document folder not found: {folder}")

    docs = read_documents(folder)
    if not docs:
        raise ValueError(f"No .txt files found in {folder}")

    findings = find_snippets(docs)
    scored = score_findings(findings)
    summary = build_summary(scored)

    output = {
        "document_count": len(docs),
        "summary": summary,
        "risk_scores": scored,
        "note": "Keyword-based first pass only. Validate all findings manually before use."
    }

    Path(args.out).write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Saved due diligence output to {args.out}")


if __name__ == "__main__":
    main()

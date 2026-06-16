# Project 3 — AI Financial Due Diligence Assistant

## Case

Build a finance-focused due diligence assistant that helps analysts screen deal documents quickly while keeping source citations and human review.

## What This Pack Contains

- Excel workbook with:
  - DD workflow
  - Source tracker
  - Company snapshot
  - Financial red-flag scoring
  - Management commentary extraction template
  - Investment committee memo template
  - Prompt library
  - Dashboard
- Python helper script:
  - Reads local `.txt` documents
  - Extracts keyword-based financial red flags
  - Produces a basic due diligence summary
  - Supports optional Gemini prompting through environment variable

## Run

```bash
pip install -r requirements_ib_due_diligence.txt
python ib_project_3_ai_due_diligence_assistant.py --docs sample_dd_docs --out dd_output.json
```

## Portfolio Safety

Use only public or synthetic documents. Do not upload confidential client or company documents to public LLM tools.

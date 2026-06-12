# 📄 Resume Analyzer AI

An AI-powered resume analyzer that runs 100% locally — no internet, no API costs, no data leaves your machine.

## Stack
- **Flask** — Python web framework
- **Ollama + Llama 3.2** — local AI (same as chatbot project)
- **pdfplumber / PyPDF2** — PDF text extraction
- **Vanilla JS** — streaming UI with drag & drop

## What it analyzes
- ✅ Overall score (X/10)
- ✅ Strengths
- ✅ Weaknesses
- ✅ Missing keywords for your target role
- ✅ Rewrites weak bullet points
- ✅ Top 3 actionable recommendations
- ✅ ATS (Applicant Tracking System) score

## Setup

```bash
pip install -r requirements.txt
python app.py
```
Open: **http://localhost:5000**

Requires Ollama running with llama3.2:1b model.
If not installed: https://ollama.com/download → `ollama pull llama3.2:1b`

## For your resume/portfolio
> "Built a local AI resume analyzer using Flask, Ollama, and pdfplumber. Features PDF parsing, streaming AI feedback, ATS scoring, and a drag-and-drop UI — with zero data leaving the user's machine."

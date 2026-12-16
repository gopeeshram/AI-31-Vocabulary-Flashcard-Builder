# AI-31 — Vocabulary Flashcard Builder

A Streamlit vocabulary-learning app built for the T.I.M.E. Generative AI Mini-Project 31 assignment.

## Problem statement
Students preparing for aptitude and verbal tests need a simple way to turn a vocabulary list into study-ready flashcards, example sentences and revision quizzes.

## Dataset
`data/word_list.csv` contains 60 synthetic vocabulary records. Required columns: `word`, `part_of_speech`, `meaning`, `level`, `learned`. Meanings are concise study definitions; verify against a trusted dictionary before formal publication.

## Features
- CSV upload, validation and preview
- Pandas filters for level and learned status; Pandas computes totals and progress
- Groq-powered two-sentence flashcards, synonyms/antonyms JSON and fill-in-the-blank quiz
- Session-state flashcard flip and quiz state
- Meaning-used field and conservative normalized comparison to flag possible mismatches
- Mark words learned and download updated CSV

## Tech stack
Python, Streamlit, Pandas, Groq API, python-dotenv.

## Setup
1. Install Python 3.10+.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`.
5. Add your Groq API key to `.env` as `GROQ_API_KEY=...`.
6. Run: `streamlit run app.py`

Never commit `.env` or Streamlit secrets. `.gitignore` excludes them.

## AI workflow and prompts
The app sends only the selected word, part of speech and meaning to Groq for a flashcard. Quiz generation sends at most 10 selected word/meaning pairs. Prompts are stored in `prompts/`. The model is configurable through `GROQ_MODEL`; default: `llama-3.3-70b-versatile`.

## Critical meaning-consistency check
The model must return `meaning_used`. The app compares this with the CSV meaning using normalized text containment/equality. A mismatch or uncertain paraphrase is flagged for human review. This is a heuristic, not a semantic guarantee; manually verify examples.

## Testing
See `test-log.md`. Run `python -m unittest discover -s tests -v` for the local validation tests. Live Groq integration tests require a valid API key and should be completed before submission.

## Responsible AI
- Review synonyms/antonyms against a trusted dictionary for at least 10 words.
- Avoid offensive examples and review generated content before use.
- Do not upload personal or confidential data.
- AI output may be inaccurate; verify it.

## Deployment
Deploy this repository on Streamlit Community Cloud. Add `GROQ_API_KEY` under the app's Settings → Secrets (TOML format):
```toml
GROQ_API_KEY = "your_real_key"
GROQ_MODEL = "llama-3.3-70b-versatile"
```
Then add the public Streamlit app URL below.

**Live app:** TODO — add your Streamlit Community Cloud URL.

## GitHub
Create a public repository named `AI-31-Vocabulary-Flashcard-Builder`, then push this project. Do not upload `.env` or any real API key.

import json
import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from validation import validate_words, meaning_matches

load_dotenv()

st.set_page_config(page_title="Vocabulary Flashcard Builder", page_icon="📚", layout="wide")
def get_client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            key = None
    if not key:
        raise RuntimeError("Groq API key not found. Add GROQ_API_KEY to .env or Streamlit app Secrets.")
    return Groq(api_key=key)

def call_groq(prompt: str):
    client = get_client()
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a careful English vocabulary tutor. Follow the requested JSON schema exactly. Never invent a different meaning for the target word."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content
    if not content:
        raise ValueError("The AI returned an empty response.")
    return json.loads(content)

def meaning_matches(csv_meaning: str, ai_meaning: str):
    # Conservative normalized comparison: the app flags uncertain paraphrases for human review.
    norm = lambda s: re.sub(r"[^a-z0-9 ]", "", str(s).lower()).strip()
    a, b = norm(csv_meaning), norm(ai_meaning)
    return a == b or (a in b) or (b in a)

def make_flashcard(row):
    prompt = f"""Create one vocabulary flashcard as JSON.
Return exactly this structure:
{{"word":"...", "meaning_used":"...", "example_sentences":["...","..."], "synonyms":["..."], "antonyms":["..."]}}
Target word: {row['word']}
Part of speech: {row['part_of_speech']}
The ONLY intended meaning is: {row['meaning']}
Rules:
- Write exactly 2 natural example sentences using the target word in the given part of speech and ONLY the intended meaning.
- Return the meaning you actually used in meaning_used, using the same meaning as the CSV (you may lightly rephrase it).
- Include 3-5 suitable synonyms and 2-4 antonyms where genuine antonyms exist; use an empty list if none are appropriate.
- Do not add any other meanings.
"""
    data = call_groq(prompt)
    if not isinstance(data.get("example_sentences"), list) or len(data["example_sentences"]) != 2:
        raise ValueError("AI output must contain exactly two example sentences.")
    if not isinstance(data.get("synonyms"), list) or not isinstance(data.get("antonyms"), list):
        raise ValueError("AI synonyms and antonyms must be JSON arrays.")
    data["meaning_match"] = meaning_matches(row["meaning"], data.get("meaning_used", ""))
    return data

def make_quiz(rows):
    compact = [{"word": r["word"], "meaning": r["meaning"]} for _, r in rows.iterrows()]
    prompt = f"""Create a fill-in-the-blank vocabulary quiz as JSON.
Return {{"questions":[{{"sentence":"...", "answer":"...", "hint":"..."}}]}}.
Create one question for each supplied word. The sentence must clearly use the supplied meaning, and answer must exactly match one supplied word. Avoid giving away the answer in the sentence.
Words and meanings: {json.dumps(compact, ensure_ascii=False)}
"""
    data = call_groq(prompt)
    questions = data.get("questions")
    allowed = set(rows["word"].astype(str))
    if not isinstance(questions, list) or not questions:
        raise ValueError("AI returned no quiz questions.")
    for q in questions:
        if not isinstance(q, dict) or q.get("answer") not in allowed or not q.get("sentence"):
            raise ValueError("Quiz output contained an invalid answer or question.")
    return questions

st.title("📚 Vocabulary Flashcard Builder")
st.caption("Upload a word list, learn with meaning-aware AI flashcards, and test your progress.")

with st.sidebar:
    st.header("Your word list")
    uploaded = st.file_uploader("Upload word_list.csv", type=["csv"])
    sample_path = Path(__file__).parent / "data" / "word_list.csv"
    use_sample = st.checkbox("Use the included 60-word sample", value=uploaded is None)
    st.info("CSV columns: word, part_of_speech, meaning, level, learned")

df = st.session_state.get("working_df")
try:
    if uploaded is not None:
        df = pd.read_csv(uploaded)
        st.session_state["working_df"] = df.copy()
    elif df is None and use_sample and sample_path.exists():
        df = pd.read_csv(sample_path)
        st.session_state["working_df"] = df.copy()
except Exception as exc:
    st.error(f"Could not read the CSV: {exc}")

if df is not None:
    valid, message = validate_words(df)
    if not valid:
        st.error(message)
        st.stop()
    df["learned"] = df["learned"].astype(str).str.title()
    st.success(message)
    st.subheader("Dataset preview")
    st.dataframe(df, use_container_width=True, hide_index=True)
    total = int(len(df))
    learned_count = int((df["learned"] == "Yes").sum())
    progress = learned_count / total if total else 0
    m1, m2, m3 = st.columns(3)
    m1.metric("Total words", total)
    m2.metric("Learned", learned_count)
    m3.metric("Remaining", total - learned_count)
    st.progress(progress, text=f"Learning progress: {progress:.0%}")

    st.divider()
    st.subheader("Find a flashcard")
    f1, f2 = st.columns(2)
    with f1:
        level = st.selectbox("Difficulty", ["All", "Basic", "Intermediate", "Advanced"])
    with f2:
        status = st.selectbox("Learning status", ["All", "Unlearned", "Learned"])
    filtered = df.copy()
    if level != "All":
        filtered = filtered[filtered["level"] == level]
    if status == "Unlearned":
        filtered = filtered[filtered["learned"] == "No"]
    elif status == "Learned":
        filtered = filtered[filtered["learned"] == "Yes"]
    st.caption(f"{len(filtered)} word(s) match your filters.")
    if filtered.empty:
        st.info("No words match these filters.")
    else:
        labels = [f"{r.word} — {r.level}" for r in filtered.itertuples()]
        chosen_label = st.selectbox("Choose a word", labels)
        chosen_index = labels.index(chosen_label)
        row = filtered.iloc[chosen_index]
        key = f"card_{row['word']}"
        if key not in st.session_state:
            st.session_state[key] = False
        left, right = st.columns([1, 1])
        with left:
            if st.button("🔄 Flip flashcard", use_container_width=True):
                st.session_state[key] = not st.session_state[key]
        with right:
            if st.button("✨ Generate / refresh AI details", use_container_width=True):
                try:
                    st.session_state[f"ai_{row['word']}"] = make_flashcard(row)
                    st.session_state[f"err_{row['word']}"] = ""
                except Exception as exc:
                    st.session_state[f"err_{row['word']}"] = str(exc)
        if st.session_state[key]:
            st.markdown(f"### {row['word']}")
            st.write(f"**Meaning:** {row['meaning']}")
            st.write(f"**Part of speech:** {row['part_of_speech']}")
            st.write(f"**Level:** {row['level']}")
        else:
            st.markdown("### 🃏 Flashcard")
            st.write("The card is face down. Click **Flip flashcard** to reveal the meaning.")
        ai_data = st.session_state.get(f"ai_{row['word']}")
        ai_error = st.session_state.get(f"err_{row['word']}")
        if ai_error:
            st.error(f"AI request failed: {ai_error}")
        if ai_data:
            if ai_data["meaning_match"]:
                st.success("Meaning check: AI meaning matches the CSV meaning (normalized text check).")
            else:
                st.warning("Meaning mismatch / uncertain paraphrase. Review these examples before studying.")
            st.write("**Meaning used by AI:**", ai_data.get("meaning_used", "Not supplied"))
            st.write("**Example sentences**")
            for sentence in ai_data["example_sentences"]:
                st.write("• " + sentence)
            st.write("**Synonyms:** " + ", ".join(ai_data["synonyms"]))
            st.write("**Antonyms:** " + (", ".join(ai_data["antonyms"]) or "No clear antonym"))
        if row["learned"] == "No":
            if st.button("✅ Mark as learned", type="primary"):
                df.loc[df["word"] == row["word"], "learned"] = "Yes"
                st.session_state["working_df"] = df.copy()
                st.rerun()
        else:
            st.success("This word is marked as learned.")

    st.divider()
    st.subheader("Revision quiz")
    quiz_rows = filtered.head(10)
    if st.button("Generate fill-in-the-blank quiz"):
        if quiz_rows.empty:
            st.warning("Select at least one word before generating a quiz.")
        else:
            try:
                st.session_state["quiz"] = make_quiz(quiz_rows)
                st.session_state["quiz_error"] = ""
            except Exception as exc:
                st.session_state["quiz_error"] = str(exc)
    if st.session_state.get("quiz_error"):
        st.error(st.session_state["quiz_error"])
    if st.session_state.get("quiz"):
        answers = {}
        with st.form("quiz_form"):
            for i, q in enumerate(st.session_state["quiz"]):
                st.write(f"**{i+1}.** {q['sentence']}")
                answers[i] = st.text_input("Your answer", key=f"quiz_answer_{i}")
            submitted = st.form_submit_button("Check answers")
        if submitted:
            score = sum(answers[i].strip().lower() == q["answer"].strip().lower()
                        for i, q in enumerate(st.session_state["quiz"]))
            st.success(f"You scored {score} / {len(st.session_state['quiz'])}.")
            for i, q in enumerate(st.session_state["quiz"]):
                if answers[i].strip().lower() != q["answer"].strip().lower():
                    st.write(f"Question {i+1}: correct answer — **{q['answer']}**")

    st.divider()
    st.subheader("Export progress")
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download updated word_list.csv", csv_bytes,
                       file_name="word_list_updated.csv", mime="text/csv")
else:
    st.info("Upload a CSV or select the included sample word list to get started.")

st.caption("AI-generated language suggestions can be imperfect. Verify meanings and synonyms with a trusted dictionary.")

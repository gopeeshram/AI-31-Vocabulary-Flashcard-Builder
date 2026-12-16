import re
import pandas as pd

REQUIRED_COLUMNS = ["word", "part_of_speech", "meaning", "level", "learned"]
VALID_LEVELS = {"Basic", "Intermediate", "Advanced"}

def validate_words(df: pd.DataFrame):
    if df is None or df.empty:
        return False, "The CSV is empty. Please upload a file containing vocabulary rows."
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return False, "Missing required column(s): " + ", ".join(missing)
    if df[REQUIRED_COLUMNS].isnull().any().any() or (df[REQUIRED_COLUMNS].astype(str).apply(lambda col: col.str.strip() == "")).any().any():
        return False, "Required fields contain blank values. Please correct the CSV and upload it again."
    if (df["word"].astype(str).str.strip() == "").any():
        return False, "The word column contains an empty word."
    bad_levels = sorted(set(df["level"].astype(str)) - VALID_LEVELS)
    if bad_levels:
        return False, "Invalid level value(s): " + ", ".join(bad_levels)
    bad_learned = sorted(set(df["learned"].astype(str).str.title()) - {"Yes", "No"})
    if bad_learned:
        return False, "The learned column must contain only Yes or No."
    return True, "CSV validated successfully."

def meaning_matches(csv_meaning: str, ai_meaning: str):
    norm = lambda s: re.sub(r"[^a-z0-9 ]", "", str(s).lower()).strip()
    a, b = norm(csv_meaning), norm(ai_meaning)
    return bool(a and b and (a == b or a in b or b in a))

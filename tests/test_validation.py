import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validation import validate_words, meaning_matches, REQUIRED_COLUMNS

class ProjectValidationTests(unittest.TestCase):
    def setUp(self):
        self.valid = pd.DataFrame([{"word":"abate","part_of_speech":"Verb","meaning":"To become less intense or widespread.","level":"Intermediate","learned":"No"}])
    def test_01_valid_csv_schema(self): self.assertTrue(validate_words(self.valid)[0])
    def test_02_empty_dataframe_rejected(self): self.assertFalse(validate_words(pd.DataFrame())[0])
    def test_03_missing_column_rejected(self): self.assertFalse(validate_words(self.valid.drop(columns=["meaning"]))[0])
    def test_04_blank_required_value_rejected(self):
        d=self.valid.copy(); d.loc[0,"meaning"]=""; self.assertFalse(validate_words(d)[0])
    def test_05_invalid_level_rejected(self):
        d=self.valid.copy(); d.loc[0,"level"]="Expert"; self.assertFalse(validate_words(d)[0])
    def test_06_invalid_learned_value_rejected(self):
        d=self.valid.copy(); d.loc[0,"learned"]="Maybe"; self.assertFalse(validate_words(d)[0])
    def test_07_exact_meaning_match(self): self.assertTrue(meaning_matches("To become less intense.","To become less intense."))
    def test_08_normalized_meaning_match(self): self.assertTrue(meaning_matches("A lack of interest.","a lack of interest"))
    def test_09_mismatch_flagged(self): self.assertFalse(meaning_matches("To become less intense.","To praise enthusiastically."))
    def test_10_sample_has_at_least_60_rows(self):
        d=pd.read_csv(Path(__file__).resolve().parents[1]/"data"/"word_list.csv")
        self.assertGreaterEqual(len(d),60); self.assertEqual(list(d.columns), REQUIRED_COLUMNS)

if __name__ == "__main__": unittest.main()

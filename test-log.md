# Test Log

Local automated validation tests: all 10 test cases in `tests/test_validation.py` passed in this environment.

| # | Test input / case | Expected result | Status |
|---|---|---|---|
| 1 | Valid CSV schema | Accepted | PASS |
| 2 | Empty DataFrame | Rejected with clear message | PASS |
| 3 | Missing required column | Rejected | PASS |
| 4 | Blank required field | Rejected | PASS |
| 5 | Invalid difficulty level | Rejected | PASS |
| 6 | Invalid learned value | Rejected | PASS |
| 7 | Exact meaning comparison | Match | PASS |
| 8 | Punctuation/case-normalized meaning | Match | PASS |
| 9 | Different meaning | Mismatch flagged | PASS |
| 10 | Sample CSV row count and columns | At least 60 rows and required columns | PASS |

Run with: `python -m unittest discover -s tests -v`

## Manual / live integration checks still required
- Groq API success, invalid key, rate limit and malformed response.
- Verify synonyms and antonyms against a trusted dictionary for 10 words.
- Test ambiguous word `bank` and a misspelling.
- Record the one prompt change and compare before/after output.
- Test Streamlit Community Cloud deployment.

Do not report these manual checks as passed until you actually perform them.

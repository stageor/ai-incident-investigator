# AI Incident Investigator

When an app breaks, the error message shows the line where it broke. Often the real mistake is on a different line. This project finds the guilty line, explains the reason in simple words and suggests a fix.

**[Try the live page](https://stageor.github.io/ai-incident-investigator/)**: pick a break, guess the guilty line, then see what the Investigator found.

It runs on a laptop with a free local model. There is no API key and no cost, and the code never leaves the computer.

## Example

A library member borrows a book for 14 days. Later, the page that shows the days left crashes.

| | Line | Code |
|---|---|---|
| Error message points to | 58 | `days_left = loan["days"] - 1` |
| Investigator points to | 51 | `loans[member_name] = {"book": book_id, "days": days}` |

Line 58 is fine. The mistake is on line 51, where the number of days was saved as text. The Investigator suggested `int(days)` on that line.

## Results

The final exam is a library app that was not used while building the Investigator. The right answers were committed before the test ran, in the commit "write final exam before running it".

| Final exam, 12 breaks | Easy | Hard | Total |
|---|---|---|---|
| Simple rules, no AI | 6 of 6 | 0 of 6 | 6 of 12 |
| Older question to the model | 3 of 6 | 5 of 6 | 8 of 12 |
| **Final version** | **6 of 6** | **6 of 6** | **12 of 12** |

- Easy: the line that broke is the guilty line.
- Hard: the guilty line is somewhere else.
- Simple rules: always blame the last line of the app named in the error.

The fixes are weaker than the lines. When all 12 suggested fixes were put into the app, 9 worked, 2 pages still crashed, and 1 fix repaired its page but broke another one.

On the 12 practice breaks used while building it, the final version found 11 of 12. One answer takes about 9 seconds on a MacBook Air with 24 GB of memory.

## How it works

```mermaid
flowchart TD
    A[App breaks] --> B[recorder.py saves the error and the values]
    B --> C[investigator.py keeps only the lines that matter]
    C --> D[Local model reads them with the app code]
    D --> E[Guilty line, reason and fix]
```

Any FastAPI app can be connected with one line:

```python
from recorder import watch_app

watch_app(my_app)
```

## Run it

1. Install [Ollama](https://ollama.com/download) and open it.
2. Download the model, about 8 GB:

```
ollama pull gemma4:12b
```

3. Install the libraries:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

4. Break the library app in 12 ways and score the Investigator:

```
.venv/bin/python make_breaks.py final_exam.json
.venv/bin/python score.py final_exam.json
```

5. Investigate only the newest break:

```
.venv/bin/python investigator.py
```

6. Check which suggested fixes work:

```
.venv/bin/python check_fixes.py
```

7. Run the tests:

```
.venv/bin/python -m pytest
```

## What I learned

- **Speed:** the first version took almost 4 minutes for each answer. Turning off the model's long thinking brought it down to about 10 seconds with the same score.
- **Regressions:** one better question fixed two answers and broke another, so every change is now tested on all breaks, not only the failed ones.
- **Change one thing at a time:** comparing questions that differ in only one way showed that one clear rule raised the practice score from 8 to 11 of 12.
- **Evidence:** without the saved values, the model gave advice that would charge a customer 102 instead of 12.

- **Privacy:** hiding a value by its name was not enough. The same password was also in the page address and in the error message. The old recorder failed 5 of the 6 privacy tests, and the new one passes all 6.

The full story, with the failures, is in [notes.md](notes.md).

## Limits

- It is tested on two small apps, each under 130 lines, with breaks written for the test. Real apps will be harder.
- The score checks the guilty line, not the fix. 3 of the 12 fixes did not work.
- The live page replays saved answers from a real run, because the model runs on a laptop.
- The whole app is sent to the model each time, so a big app would not fit.
- The recorder hides passwords, emails, phone numbers and card numbers, but not people's names. It can miss private data that has an unusual name and an unusual shape.

## Files

| File | What it does |
|---|---|
| `recorder.py` | Saves each break with its error and values |
| `investigator.py` | Asks the model for the guilty line |
| `test_recorder.py` | Checks that private values are hidden, useful clues stay and no break is lost |
| `score.py` | Marks the answers against the answer sheet |
| `make_breaks.py` | Breaks the apps on purpose |
| `check_fixes.py` | Puts each suggested fix into the app and tests it |
| `make_demo.py` and `docs/` | Build and hold the live page |
| `practice_shop.py` and `answer_sheet.json` | Practice app and its right answers |
| `library.py` and `final_exam.json` | Final exam app and its right answers |
| `questions/` | Each version of the question to the model |
| `results/` | Every answer the model gave |
| `notes.md` | What broke and how I fixed it |

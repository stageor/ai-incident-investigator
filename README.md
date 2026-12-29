# AI Incident Investigator

[![test](https://github.com/stageor/ai-incident-investigator/actions/workflows/test.yml/badge.svg)](https://github.com/stageor/ai-incident-investigator/actions/workflows/test.yml)

When an app breaks, the error message shows the line where it broke. Often the real mistake is on a different line. This project finds the guilty line and explains the reason in simple words. Then an agent writes a repair, tests it in a closed box and tries again if it does not work.

It runs on a laptop with a free local model. There is no API key and no cost, and the code never leaves the computer.

**[Try the live page](https://stageor.github.io/ai-incident-investigator/)** | **[How it works](#how-it-works)** | **[What broke and how I fixed it](notes.md)**

<a href="https://stageor.github.io/ai-incident-investigator/"><img src="docs/picture.png" width="760" alt="The error message points to line 58. The Investigator points to line 51, where the number of days was saved as text"></a>

*The error message points to line 58. The guilty line is 51.*

## In short

| Exam on code it had never seen | Simple rules, no AI | This project |
|---|---|---|
| Find the guilty line: library app, 12 breaks | 6 | **12, 12 and 12** |
| Find the guilty line: app by Real Python, 11 breaks | 5 | **11, 10 and 11** |
| Repair the app: cinema app, 20 breaks | not tested | **18, 18 and 19** |

Every exam ran three times, and the right answers were committed before the first run.

### Built with

| Tool | What it does here |
|---|---|
| Python | the whole program |
| FastAPI | the apps that get broken, and the recorder that watches them |
| gemma4:12b | the AI model that finds the line and writes the repair |
| Ollama | runs this model on a laptop, free |
| Docker | the closed box where new code is tested |
| pytest | 29 tests. GitHub runs them after every push, but not the ones that need the closed box |

## The problem in plain words

Think of a wet spot on the kitchen ceiling. The kitchen is where you see the problem, but the leak is in the bathroom above. Painting the ceiling does not help.

Errors in code are often like this. One line saves a wrong value, and nothing happens. Much later, another line uses this value and the app breaks there. The error message names the second line, because it only knows where the app stopped. A developer then has to walk back through the code, line by line, to find where the wrong value came from.

This project does that walk. It answers three questions:

1. **Where** is the line that made the value wrong?
2. **Why** did it break, in words that a beginner can read?
3. **How** can it be repaired, and does the repair really work?

## Example

A library member borrows a book for 14 days. Later, the page that shows the days left crashes.

| | Line | Code |
|---|---|---|
| Error message points to | 58 | `days_left = loan["days"] - 1` |
| Investigator points to | 51 | `loans[member_name] = {"book": book_id, "days": days}` |

Line 58 is fine. The mistake is on line 51, where the number of days was saved as text. The Investigator suggested `int(days)` on that line.

### What happens with this break, step by step

1. The page crashes. At the same moment, `recorder.py` saves the error, the address that was opened and the values inside the functions. Passwords, emails, phone numbers and card numbers are hidden before anything is saved.
2. `app_files.py` collects the code that belongs to the app.
3. `investigator.py` gives all of this to the model with one clear rule: the guilty line must be the same line that the fix changes.
4. The model sees that `days` was the text "14" and not the number 14. It looks for the line that saved this text, and names line 51.
5. A person reads the answer: the guilty line, the reason and the corrected line.

The saved values make a real difference. Without them, the model can only guess what was inside `days`. This happened in my practice shop: the model guessed wrong, and its advice would have charged a customer 102 in place of 12.

## Results

The final exam is a library app that was not used while building the Investigator. The right answers were committed before the test ran, in the commit "write final exam before running it".

| Final exam, 12 breaks | Easy | Hard | Total |
|---|---|---|---|
| Simple rules, no AI | 6 of 6 | 0 of 6 | 6 of 12 |
| Older question to the model | 3 of 6 | 5 of 6 | 8 of 12 |
| **Final version** | **6 of 6** | **6 of 6** | **12 of 12** |

The exam ran three times, and every score was the same each time. The final version named the same 12 lines in all three runs.

- Easy: the line that broke is the guilty line.
- Hard: the guilty line is somewhere else.
- Simple rules: always blame the last line of the app named in the error.

The fixes are weaker than the lines. When all 12 suggested fixes were put into the app, 9 worked, 2 pages still crashed, and 1 fix repaired its page but broke another one.

On the 12 practice breaks used while building it, the final version found 11 of 12. One answer takes about 7 to 9 seconds on a MacBook Air with 24 GB of memory.

<details>
<summary><b>An app I did not write: 32 of 33 answers right</b></summary>

The last exam is a [URL shortener by Real Python](https://github.com/realpython/materials/tree/master/fastapi-url-shortener), with 7 files of code and a database. A program tried 139 small mistakes in it. 86 of them broke a page, and it picked 11 by chance. The right answers were committed before the test ran, in the commit "write real app exam before running it".

| Real app, 11 breaks, three runs | Easy | Hard | Total |
|---|---|---|---|
| Simple rules, no AI | 5 of 5 | 0 of 6 | 5 of 11 |
| **The Investigator** | **5, 4 and 5 of 5** | **6, 6 and 6 of 6** | **11, 10 and 11 of 11** |

It named the right file and the right line 32 times out of 33. All 32 suggested fixes worked when they were put into the app. One answer takes about 36 seconds.

There is only one mistake in the app at a time. The gym app below has several mistakes at the same time, and it is harder.

</details>

<details>
<summary><b>Apps with many files: practice, not an exam</b></summary>

A small gym app, split into 6 files, was used to teach the Investigator to work across files. Here it must name the right file and the right line. This is practice, not an exam: the question to the model was improved while looking at these 8 breaks.

| Practice, 8 breaks in 6 files | Easy | Hard | Total |
|---|---|---|---|
| Simple rules, no AI | 3 of 3 | 0 of 5 | 3 of 8 |
| First question to the model, one run | 3 of 3 | 3 of 5 | 6 of 8 |
| **Final version, three runs** | **3, 3 and 3 of 3** | **4, 4 and 3 of 5** | **7, 7 and 6 of 8** |

The model does not always give the same answer to the same question, so a difference of one break can be luck. The gain over the first question is small and not proven yet. In this app it always misses a function that forgets to return its result, but it found the same kind of mistake in the real app. One answer takes about 25 seconds.

</details>

### What these numbers mean

- **The hard breaks are the interesting ones.** On easy breaks, the error message already points to the right line, so simple rules find them too. On hard breaks, simple rules found 0 in both exams. Nearly all of the gain comes from there.
- **Finding the line is easier than repairing it.** In the library app, all 12 lines were right, but only 9 of the 12 fixes worked. This is why the next part, the agent, tests every repair.
- **The breaks are small and there is one at a time.** The numbers show that the idea works on small apps. They do not promise the same result on a big one.

### Repairing the app

An agent repairs the app by itself. It writes new code, puts it in a copy of the app and opens the pages. If something is wrong, it reads the problem and tries again, up to four times.

The exam is a cinema app with 6 files and 20 breaks that the agent had never seen. It was committed before the test ran, in the commit "write repair exam before running it".

| Repair exam, 20 breaks, three runs | Easy | Hard | Total |
|---|---|---|---|
| After the first try | 8, 8 and 9 of 10 | 9, 9 and 9 of 10 | 17, 17 and 18 of 20 |
| **After trying again** | **8, 8 and 9 of 10** | **10, 10 and 10 of 10** | **18, 18 and 19 of 20** |

Together, 55 of 60 repairs were right. The agent gave up one time. The other 4 are the dangerous ones: the page stopped breaking, but its answer was wrong. Example: a garden has 30 seats and no rows, and the agent invented one row so that the page works again.

The agent can not see these 4 mistakes. Hidden checks in the exam found them. So a person must read each repair before it is used.

Trying again repaired only one break more in each run. One answer takes about 17 seconds.

The code from the model runs in a Docker container with no internet, no rights to change files, and limits on time and memory.

## How it works

The project has two parts. The **Investigator** finds the line and explains it. The **agent** repairs it. They can be used one without the other.

**Part 1, finding the line.** The recorder sits quietly inside the app and does nothing while all goes well. When a page breaks, it writes down everything that a developer would like to know: which address was opened, where the code stopped, what the error says and what was inside each value. Then `app_files.py` follows the app from file to file and collects its code. The model gets the code, the error and the values in one question. Before it answers, it has to work in four short steps: which value was wrong, which lines touch this value, which of these lines are correct, and which one made it wrong first.

**Part 2, repairing it.** The agent asks the model for new code, but it does not believe that the code is good. It makes a copy of the app, puts the repair in, and opens the pages inside a closed box. If the broken page still breaks, or a page that worked before now answers something else, the agent sends this problem back to the model and asks again. After four tries it stops and says that it gave up.

```mermaid
flowchart TD
    A[App breaks] --> B[recorder.py saves the error and the values]
    B --> C[app_files.py finds the files of the app]
    C --> D[investigator.py asks the local model]
    D --> E[Guilty line, reason and fix]
    C --> F[fix_agent.py asks for a repair]
    F --> G[fix_tester.py tests it in a closed box]
    G -->|does not work| F
    G -->|works| H[Repair for a person to read]
```

Any FastAPI app can be connected with one line:

```python
from recorder import watch_app

watch_app(my_app)
```

### Why it is built this way

| Choice | Reason | What I left out |
|---|---|---|
| The recorder saves the break at the moment it happens | The values are gone a second later, and without them the model guesses | Reading only the log |
| The model runs on the laptop | The code and the values of the app never leave the computer | A bigger model online |
| New code runs only in a closed box | Nobody has read this code yet. The box has no internet, no rights to change files and 256 MB of memory | Running it directly on the computer |
| The program tests the repair, not the model | A model can say that its own repair is fine when it is not | Asking the model "are you sure?" |
| Four tries, then it stops | In the exam, more tries helped only a little | Trying until it works |
| A person reads every repair | 4 of 60 repairs passed the test and were still wrong | Putting repairs into the app by itself |

**What a big company would need:** a list of breaks that wait, so that a hundred breaks in one minute do not start a hundred repairs. The same break should be repaired once, not each time it happens. And only the files that matter should go to the model, because a big app does not fit into one question.

## Where this could be used

- **A developer who gets an error from a customer.** The values are saved at the moment of the break, so nobody has to ask the customer to try it again.
- **A person who is new in a team.** The answer names the file and the line and gives the reason in simple words, so it is also a way to learn the code.
- **A company that can not send its code to an online service.** The model runs on the same computer, so code and values stay inside.

In all three cases it is a helper. It makes the search shorter, and a person still decides.

## Limits

- It is tested on five small apps. The biggest one has 233 lines. Bigger apps will be harder.
- In the real app exam, a program made the mistakes, one at a time. Mistakes made by people can be harder to find.
- The first exams check the guilty line, not the fix. In the library app, 3 of the 12 fixes did not work.
- I wrote the cinema app and its 20 mistakes myself, and some are the same kind as in the practice.
- The agent only knows that pages which worked before must answer the same. It does not know if a new answer is true.
- The live page replays saved answers from a real run, because the model runs on a laptop.
- Only about 9,000 letters of code are sent for an app with many files. Files that do not fit are left out, and their names are printed.
- The recorder hides passwords, emails, phone numbers and card numbers, but not people's names. It can miss private data that has an unusual name and an unusual shape.

## What I would build next

- Send only the files that matter to the model, so that bigger apps fit into one question.
- Hide people's names in the saved values, not only passwords, emails, phone numbers and card numbers.
- Test the agent on an app that somebody else wrote. Its exam used my own cinema app.

## Run it

1. Install [Ollama](https://ollama.com/download) and open it.
2. Download the model, about 8 GB:

```
ollama pull gemma4:12b
```

   Then make a version that can read longer questions. It downloads nothing:

```
ollama create gemma4-long -f Modelfile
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

5. Do the same with the gym app, which has many files:

```
.venv/bin/python make_breaks.py many_files.json
.venv/bin/python score.py many_files.json
```

6. Put 11 mistakes into the real app, score the Investigator, then test the fixes from the three saved runs:

```
.venv/bin/python make_breaks.py real_app_exam.json
.venv/bin/python score.py real_app_exam.json
.venv/bin/python check_real_fixes.py
```

7. Investigate only the newest break:

```
.venv/bin/python investigator.py
```

8. Check which fixes work in the library app:

```
.venv/bin/python check_fixes.py
```

9. Repair the cinema app. This needs [Docker](https://www.docker.com/products/docker-desktop/):

```
docker build -t incident-box box
.venv/bin/python make_breaks.py repair_exam.json
.venv/bin/python fix_agent.py repair_exam.json my_run
```

10. Run the tests:

```
.venv/bin/python -m pytest
```

<details>
<summary><b>What I learned</b></summary>

- **Speed:** the first version took almost 4 minutes for each answer. Turning off the model's long thinking brought it down to about 10 seconds with the same score.
- **Regressions:** one better question fixed two answers and broke another, so every change is now tested on all breaks, not only the failed ones.
- **Change one thing at a time:** comparing questions that differ in only one way showed that one clear rule raised the practice score from 8 to 11 of 12.
- **Evidence:** without the saved values, the model gave advice that would charge a customer 102 instead of 12.
- **Think first, answer second:** on the gym app, five new questions did not beat the first one. The best scores came from two things together: the model writes four short steps before its answer, and it sees the shared data as it was when the app broke.
- **Run it more than once:** the same test gave 7, 7 and 6 of 8, so one run is not enough to trust a small difference.
- **Real code shows real problems:** the first try on an app I did not write found three problems in my own tool before the model answered anything. One was that a database error has many lines, and the tool sent only the last one.
- **A page that works can still be wrong:** in the repair exam, 4 of 60 repairs passed the test of the agent and gave a false answer. Three times it was the same one, an invented row of seats.
- **Privacy:** hiding a value by its name was not enough. The same password was also in the page address and in the error message. The old recorder failed 5 of the 6 privacy tests, and the new one passes all 6.

The full story, with the failures, is in [notes.md](notes.md).

</details>

<details>
<summary><b>What each file does</b></summary>

| File | What it does |
|---|---|
| `recorder.py` | Saves each break with its error and values |
| `app_files.py` | Finds all files that the app uses |
| `investigator.py` | Asks the model for the guilty line |
| `test_recorder.py` | Checks that private values are hidden, useful clues stay and no break is lost |
| `test_app_files.py` | Checks that the right files are found |
| `score.py` | Marks the answers against the answer sheet |
| `make_breaks.py` | Breaks the apps on purpose |
| `check_fixes.py` | Puts each suggested fix into the app and tests it |
| `fix_agent.py` | Asks for a repair, reads what went wrong and tries again |
| `fix_tester.py` and `box/` | Put the repair in a copy of the app and test it in a closed box |
| `test_fix_agent.py` | Checks the agent, and that the box has no internet and can not change files |
| `make_demo.py`, `make_repair_demo.py` and `docs/` | Build and hold the live page |
| `practice_shop.py` and `answer_sheet.json` | Practice app and its right answers |
| `library.py` and `final_exam.json` | Final exam app and its right answers |
| `gym/` and `many_files.json` | Practice app with many files and its right answers |
| `shortener_app/` and `real_app_exam.json` | App by Real Python and its right answers |
| `cinema/` and `repair_exam.json` | Exam app for repairs, with its hidden checks |
| `fix_practice.json` | 24 breaks used for practice while building the agent |
| `fix_runs/` | Every repair that the agent wrote |
| `make_mistakes.py` | Puts small mistakes into the real app and picks 11 by chance |
| `real_app.py` and `use_shortener.py` | Copy the real app and use it like a normal user |
| `check_real_fixes.py` | Tests each suggested fix in the real app |
| `Modelfile` | Settings for the model that reads longer questions |
| `questions/` | Each version of the question to the model |
| `results/` | Every answer the model gave |
| `notes.md` | What broke and how I fixed it |

</details>

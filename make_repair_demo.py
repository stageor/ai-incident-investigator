import json
import os

from fix_agent import is_really_right
from fix_tester import describe_answer, make_copy, prepare_app, run_in_box

# visitor can look at these four repairs from first exam run
stories = {
    "price function forgets adults": "A 30 year old wants to know the ticket price. The page crashes.",
    "booked seats saved as text": "Ravi booked 2 seats. The page where he pays crashes.",
    "room has no rows": "The garden has 30 seats but no rows. The page about its rows crashes.",
    "start hour typed with letters": "Someone types 8pm as start hour. The page crashes.",
}

# hidden check knows why answer is wrong, visitor needs it in words
why_wrong = {
    "room has no rows": "The AI invented a row. Nobody ever said that the garden has one, so 30 seats in a row is not true.",
    "start hour typed with letters": "8pm is 20:00. The film ends at 21:56, not at 9:56.",
}

with open("repair_exam.json") as exam_file:
    exam = json.load(exam_file)
with open("fix_runs/exam_1.json") as run_file:
    saved_runs = json.load(run_file)["runs"]

app_file = "cinema/main.py"
app = prepare_app(app_file, exam["apps"][app_file]["app_name"])
repairs = []

for break_name in stories:
    for one_case in exam["breaks"]:
        if one_case["break_name"] == break_name:
            case = one_case
    for one_run in saved_runs:
        if one_run["break_name"] == break_name:
            run = one_run
    visit = case["open_first"] + [case["address"]]

    make_copy(app["files"])
    error = run_in_box(app, [visit])[0][-1]["error"]
    make_copy(app["files"], run["tries"][-1]["changed_files"])
    last_answer = describe_answer(run_in_box(app, [visit])[0][-1])

    tries = []
    for one_try in run["tries"]:
        reason = one_try["ai_answer"].splitlines()[0].replace("Reason: ", "")
        tries.append({"reason": reason, "changes": one_try["changes"], "problem": one_try["problem"]})

    repairs.append({
        "story": stories[break_name], "open_first": case["open_first"], "address": case["address"],
        "error": error, "tries": tries, "last_answer": last_answer,
        "right": is_really_right(app, run["tries"][-1], case), "why_wrong": why_wrong.get(break_name, ""),
    })

os.makedirs("docs", exist_ok=True)
with open("docs/repairs.js", "w") as data_file:
    data_file.write("const repairs = " + json.dumps(repairs, indent=1) + ";\n")

print("saved", len(repairs), "repairs for demo page")

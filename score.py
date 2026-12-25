import json
import os
import sys
import time
from datetime import datetime

from investigator import ask_ai, best_question, many_files_question, model_name, read_incident, thinking_level
from real_app import find_saved_break, project_folder

# old question is here too, to see how much better new one is
questions_to_test = ["1_current", best_question]

# word after score.py says which exam to use
exam_file = "answer_sheet.json"
if len(sys.argv) > 1:
    exam_file = sys.argv[1]
if exam_file in ["many_files.json", "real_app_exam.json"]:
    questions_to_test = [many_files_question]


# ai can correct itself, so its last answer is one that counts
def find_last_answer(ai_answer, words):
    start = ai_answer.lower().rfind(words)
    if start == -1:
        return ""
    return ai_answer[start:].splitlines()[0]


# finds first number after given words
def find_line_number(text, words_before):
    small_text = text.lower()
    start = small_text.find(words_before)
    if start == -1:
        return 0

    digits = ""
    for letter in small_text[start:]:
        if letter.isdigit():
            digits = digits + letter
        elif digits != "":
            break

    if digits == "":
        return 0
    return int(digits)


# app with many files needs right file and right line, other apps need only right line
def is_right(text, line_number, case):
    # ai can write only crud.py in place of shortener_app/crud.py, that is fine
    right_file = os.path.basename(case.get("right_file", ""))
    return right_file in text and line_number in case["right_lines"]


# finds newest saved break for one address in one app
def find_incident(app_file, address):
    newest_match = "not found"
    for incident_name in sorted(os.listdir("incidents")):
        if incident_name.endswith(".json"):
            with open("incidents/" + incident_name) as incident_file:
                incident = json.load(incident_file)
            if incident.get("main_file", incident.get("app_file")) == app_file and incident["address"] == address:
                newest_match = incident_name
    return newest_match


# each copy of real app is in its own folder, other apps are in main folder
def go_to_app_folder(case):
    os.chdir(os.path.join(project_folder, case.get("app_folder", ".")))


def print_score(name, easy_right, hard_right):
    print(name.ljust(18), "easy", easy_right, "out of", how_many["easy"], "  hard", hard_right, "out of", how_many["hard"], "  total", easy_right + hard_right, "out of", len(answer_sheet))


with open(exam_file) as sheet_file:
    answer_sheet = json.load(sheet_file)

how_many = {"easy": 0, "hard": 0}
rules_right = {"easy": 0, "hard": 0}
all_clues = []

for case in answer_sheet:
    if "app_folder" in case:
        incident_name = find_saved_break(case["app_folder"])
    else:
        incident_name = find_incident(case["app_file"], case["address"])
    if incident_name in ["", "not found"]:
        print("no saved break for", case["break_name"], "so run make_breaks.py first")
        raise SystemExit

    go_to_app_folder(case)
    clues = read_incident(incident_name)
    os.chdir(project_folder)
    all_clues.append(clues)
    how_many[case["kind"]] = how_many[case["kind"]] + 1
    if is_right(clues["where_it_broke"], find_line_number(clues["where_it_broke"], "line"), case):
        rules_right[case["kind"]] = rules_right[case["kind"]] + 1

ai_right = {}
saved_answers = []

os.makedirs("results", exist_ok=True)
result_file_name = "results/" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".json"

for question_name in questions_to_test:
    print("question:", question_name)
    ai_right[question_name] = {"easy": 0, "hard": 0}

    for case_number in range(len(answer_sheet)):
        case = answer_sheet[case_number]
        start_time = time.time()
        go_to_app_folder(case)
        ai_answer, question_length = ask_ai(all_clues[case_number], question_name)
        os.chdir(project_folder)
        seconds_taken = round(time.time() - start_time)
        ai_line = find_line_number(find_last_answer(ai_answer, "guilty line"), "guilty line")

        result = "wrong"
        if is_right(find_last_answer(ai_answer, "guilty file"), ai_line, case):
            result = "right"
            ai_right[question_name][case["kind"]] = ai_right[question_name][case["kind"]] + 1

        print("  ", result, " ", case["kind"], " ", str(seconds_taken).rjust(3), "seconds  ", case["break_name"])
        saved_answers.append({
            "question": question_name,
            "break_name": case["break_name"],
            "kind": case["kind"],
            "right_lines": case["right_lines"],
            "ai_line": ai_line,
            "result": result,
            "seconds": seconds_taken,
            "question_length": question_length,
            "ai_answer": ai_answer,
        })
        # saved after each answer, so nothing is lost if test is stopped in middle
        with open(result_file_name, "w") as result_file:
            json.dump({"exam": exam_file, "model": model_name, "thinking": thinking_level, "answers": saved_answers}, result_file, indent=4)
    print()

print("full answers saved in", result_file_name)
print()
print_score("simple rules", rules_right["easy"], rules_right["hard"])
for question_name in questions_to_test:
    print_score(question_name, ai_right[question_name]["easy"], ai_right[question_name]["hard"])

import json
import os
import sys
import time
from datetime import datetime

from investigator import ask_ai, best_question, model_name, read_incident, thinking_level

# old question is here too, to see how much better new one is
questions_to_test = ["1_current", best_question]

# word after score.py says which exam to use
exam_file = "answer_sheet.json"
if len(sys.argv) > 1:
    exam_file = sys.argv[1]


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


# finds newest saved break for one address in one app
def find_incident(app_file, address):
    newest_match = "not found"
    for incident_name in sorted(os.listdir("incidents")):
        if incident_name.endswith(".json"):
            with open("incidents/" + incident_name) as incident_file:
                incident = json.load(incident_file)
            if incident.get("app_file") == app_file and incident["address"] == address:
                newest_match = incident_name
    return newest_match


def print_score(name, easy_right, hard_right):
    print(name.ljust(18), "easy", easy_right, "out of", how_many["easy"], "  hard", hard_right, "out of", how_many["hard"], "  total", easy_right + hard_right, "out of", len(answer_sheet))


with open(exam_file) as sheet_file:
    answer_sheet = json.load(sheet_file)

how_many = {"easy": 0, "hard": 0}
rules_right = {"easy": 0, "hard": 0}
all_clues = []

for case in answer_sheet:
    incident_name = find_incident(case["app_file"], case["address"])
    if incident_name == "not found":
        print("no saved break for", case["address"], "so run make_breaks.py first")
        raise SystemExit

    clues = read_incident(incident_name)
    all_clues.append(clues)
    how_many[case["kind"]] = how_many[case["kind"]] + 1
    if find_line_number(clues["where_it_broke"], "line") in case["right_lines"]:
        rules_right[case["kind"]] = rules_right[case["kind"]] + 1

ai_right = {}
saved_answers = []

for question_name in questions_to_test:
    print("question:", question_name)
    ai_right[question_name] = {"easy": 0, "hard": 0}

    for case_number in range(len(answer_sheet)):
        case = answer_sheet[case_number]
        start_time = time.time()
        ai_answer = ask_ai(all_clues[case_number], question_name)
        seconds_taken = round(time.time() - start_time)
        ai_line = find_line_number(ai_answer, "guilty line")

        result = "wrong"
        if ai_line in case["right_lines"]:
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
            "ai_answer": ai_answer,
        })
    print()

# keep every answer, so wrong ones can be read later
os.makedirs("results", exist_ok=True)
result_file_name = "results/" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".json"
with open(result_file_name, "w") as result_file:
    json.dump({"exam": exam_file, "model": model_name, "thinking": thinking_level, "answers": saved_answers}, result_file, indent=4)

print("full answers saved in", result_file_name)
print()
print_score("simple rules", rules_right["easy"], rules_right["hard"])
for question_name in questions_to_test:
    print_score(question_name, ai_right[question_name]["easy"], ai_right[question_name]["hard"])

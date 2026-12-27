import json
import os
import sys
import time

from openai import APIConnectionError

from fix_tester import BoxProblem, make_copy, prepare_app, read_changes, run_in_box, try_changes
from investigator import fill_question, find_incident, local_ai, long_model_name, read_incident, thinking_level

fix_question = "13_fix_and_test"
most_tries = 4

# what ai reads after change that did not work
try_again = """That change does not work.
PROBLEM

The app is unchanged again, so line numbers are same as at the start. Think about what was wrong with your change, then send a different one in the same form."""


def ask_with_history(messages):
    answer = local_ai.chat.completions.create(
        model=long_model_name,
        reasoning_effort=thinking_level,
        temperature=0,
        # stops answer that never ends, normal answer is much shorter
        max_tokens=1000,
        messages=messages,
    )
    return answer.choices[0].message.content or ""


# ai suggests change, program tests it, ai reads what happened and tries again
def repair(app, clues, broken_visit, healthy_visits):
    make_copy(app["files"])
    healthy_before = run_in_box(app, healthy_visits)

    messages = [{"role": "user", "content": fill_question(clues, fix_question)}]
    tries = []
    while len(tries) < most_tries:
        start_time = time.time()
        ai_answer = ask_with_history(messages)
        seconds = round(time.time() - start_time, 1)

        changed_files = {}
        changes, problem = read_changes(ai_answer, app["files"])
        if problem == "":
            for old_try in tries:
                if old_try["changes"] == changes:
                    problem = "You already tried exactly this. " + old_try["problem"]
        if problem == "":
            problem, changed_files = try_changes(app, changes, broken_visit, healthy_visits, healthy_before)

        tries.append({
            "ai_answer": ai_answer, "changes": changes, "problem": problem,
            "changed_files": changed_files, "seconds": seconds,
        })
        if problem == "":
            break
        messages.append({"role": "assistant", "content": ai_answer})
        messages.append({"role": "user", "content": try_again.replace("PROBLEM", problem)})
    return tries


# ai never sees this check. page can stop breaking and still give wrong answer
def is_really_right(app, last_try, case):
    if last_try["problem"] != "":
        return False
    make_copy(app["files"], last_try["changed_files"])
    # more checks open page with other values, so repair for only one value is noticed
    checks = [{"visit": case["open_first"] + [case["address"]], **case}] + case.get("more_checks", [])
    visits = []
    for check in checks:
        visits.append(check["visit"])
    all_answers = run_in_box(app, visits)

    for number in range(len(checks)):
        answer = all_answers[number][-1]
        if answer["status"] >= 500:
            return False
        for words in checks[number].get("must_have", []):
            if words not in answer["text"]:
                return False
        for words in checks[number].get("must_not_have", []):
            if words in answer["text"]:
                return False
    return True


# this part runs only when this file is started directly
if __name__ == "__main__":
    exam_file = "fix_practice.json"
    if len(sys.argv) > 1:
        exam_file = sys.argv[1]
    run_name = "last"
    if len(sys.argv) > 2:
        run_name = sys.argv[2]

    with open(exam_file) as sheet_file:
        exam = json.load(sheet_file)

    os.makedirs("fix_runs", exist_ok=True)
    first_try_right = 0
    last_try_right = 0
    gave_up = 0
    not_noticed = 0
    saved_runs = []

    for case in exam["breaks"]:
        app = prepare_app(case["app_file"], exam["apps"][case["app_file"]]["app_name"])
        healthy_visits = exam["apps"][case["app_file"]]["healthy_visits"]
        incident_name = find_incident(case["app_file"], case["address"])
        if incident_name == "not found":
            sys.exit("no saved break for " + case["break_name"] + ". run make_breaks.py " + exam_file + " first")

        try:
            tries = repair(app, read_incident(incident_name), case["open_first"] + [case["address"]], healthy_visits)
            first_is_right = is_really_right(app, tries[0], case)
            last_is_right = is_really_right(app, tries[-1], case)
        except BoxProblem as problem:
            sys.exit("box does not work: " + str(problem))
        except APIConnectionError:
            sys.exit("ai is not running. open ollama app and start again.")

        result = "repaired"
        if tries[-1]["problem"] != "":
            result = "gave up"
            gave_up = gave_up + 1
        elif not last_is_right:
            # worst result: tool says it is repaired, but answer of page is wrong
            result = "wrong answer"
            not_noticed = not_noticed + 1
        if first_is_right:
            first_try_right = first_try_right + 1
        if last_is_right:
            last_try_right = last_try_right + 1

        print(result.ljust(13), len(tries), "tries  ", case["break_name"])
        for one_try in tries:
            if one_try["problem"] != "":
                print("              ", one_try["problem"][:150])
        saved_runs.append({"break_name": case["break_name"], "result": result, "first_try_right": first_is_right, "tries": tries})
        # saved after each break, so nothing is lost if program stops
        with open("fix_runs/" + run_name + ".json", "w") as run_file:
            json.dump({"exam": exam_file, "model": long_model_name, "runs": saved_runs}, run_file, indent=2)

    print()
    how_many = len(exam["breaks"])
    print("right after first try:   ", first_try_right, "out of", how_many)
    print("right after all tries:   ", last_try_right, "out of", how_many)
    print("gave up:                 ", gave_up)
    print("says fixed, but is wrong:", not_noticed)

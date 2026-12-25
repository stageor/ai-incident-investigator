import json
import os

from real_app import break_real_app

# careful: this runs code written by ai, use it only on practice apps
results_files = ["2026-12-25_09-27-26.json", "2026-12-25_09-34-17.json", "2026-12-25_09-40-35.json"]

with open("real_app_exam.json") as exam_file:
    exam = json.load(exam_file)


# puts any line in app and gives back what each page answered
def use_app_with_line(case, new_line):
    changed_case = dict(case)
    changed_case["new_line"] = new_line
    changed_case["app_folder"] = "real_app_copies/try"
    return break_real_app(changed_case)


healthy_answers = use_app_with_line(exam[0], exam[0]["old_line"])

for results_file in results_files:
    with open(os.path.join("results", results_file)) as saved_file:
        answers = json.load(saved_file)["answers"]

    working_fixes = 0
    for case_number in range(len(exam)):
        case = exam[case_number]
        answer = answers[case_number]
        check = "wrong line"

        if answer["result"] == "right":
            fix = answer["ai_answer"].split("Fix:")[-1].strip()
            spaces_before = len(case["old_line"]) - len(case["old_line"].lstrip())
            check = "does not work"
            # fix works only if every page answers same as in healthy app
            if use_app_with_line(case, " " * spaces_before + fix) == healthy_answers:
                check = "works"
                working_fixes = working_fixes + 1
        print(check.ljust(14), case["break_name"])

    print(results_file, "working fixes:", working_fixes, "out of", len(exam))
    print()

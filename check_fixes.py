import json

from fastapi.testclient import TestClient

results_file = "results/2026-12-25_06-53-01.json"

# these pages worked before, so fix must not break them
healthy_addresses = ["/book/dune", "/copies/dune", "/shelf/1", "/borrow/liam/emma/7", "/register/mary-smith", "/member/nobody"]


# careful: this runs code written by ai, use it only on practice apps
def open_addresses(code_lines, addresses):
    code_text = "\n".join(code_lines)
    # recorder is switched off here, so test breaks are not saved
    code_text = code_text.replace("watch_app(library_app)", "pass")
    app_parts = {}
    exec(code_text, app_parts)
    browser = TestClient(app_parts["library_app"], raise_server_exceptions=False)

    status_codes = []
    for address in addresses:
        status_codes.append(browser.get(address).status_code)
    return status_codes


# takes text after "Fix:" and removes line number if ai wrote one
def read_fix(ai_answer):
    fix = ai_answer.split("Fix:")[1].strip()
    first_word = fix.split(" ")[0]
    if first_word.replace(":", "").isdigit():
        fix = fix[len(first_word):].strip()
    return fix


with open("library.py") as code_file:
    original_lines = code_file.read().splitlines()

with open("final_exam.json") as exam_file:
    final_exam = json.load(exam_file)

with open(results_file) as saved_file:
    answers = json.load(saved_file)["answers"]

checks = {}
working_fixes = 0

for case in final_exam:
    for answer in answers:
        if answer["question"] == "4_with_values" and answer["break_name"] == case["break_name"]:
            guilty_line = answer["ai_line"]
            fix = read_fix(answer["ai_answer"])

    old_line = original_lines[guilty_line - 1]
    spaces_before = len(old_line) - len(old_line.lstrip())
    fixed_lines = list(original_lines)
    fixed_lines[guilty_line - 1] = " " * spaces_before + fix

    broken_page = open_addresses(fixed_lines, case["open_first"] + [case["address"]])
    other_pages = open_addresses(fixed_lines, healthy_addresses)

    if broken_page[-1] != 200:
        check = "page still breaks"
    elif 500 in other_pages:
        check = "page works, but another page breaks"
    else:
        check = "works"
        working_fixes = working_fixes + 1

    checks[case["address"]] = check
    print(check.ljust(36), case["break_name"])

print()
print("working fixes:", working_fixes, "out of", len(final_exam))

with open("fix_check.json", "w") as check_file:
    json.dump(checks, check_file, indent=4)

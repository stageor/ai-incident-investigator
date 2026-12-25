import json
import os

results_file = "results/2026-12-25_06-53-01.json"

# what visitor reads first, without giving answer away
stories = {
    "/days-left/asha": "Asha borrowed a book. The page with her days left crashes.",
    "/longest-book": "The longest book page crashes.",
    "/member/liam": "Liam is a member, but his page crashes.",
    "/book/hamlet": "Someone looks for Hamlet, and the page crashes.",
    "/copies/ulysses": "The copies page works for Dune, but crashes for Ulysses.",
    "/reading-plan/dune": "The reading plan for Dune crashes.",
    "/register/prince": "A new member called Prince cannot register.",
    "/next-event": "The next event page crashes.",
    "/shelf/9": "Someone opens shelf 9, and the page crashes.",
    "/shortest-wait": "The shortest wait page crashes.",
    "/contact": "The contact page crashes.",
    "/reviews/dune": "The reviews for Dune do not load.",
}


# finds newest saved break for one address in library app
def find_incident(address):
    newest_match = None
    for incident_name in sorted(os.listdir("incidents")):
        if incident_name.endswith(".json"):
            with open("incidents/" + incident_name) as incident_file:
                incident = json.load(incident_file)
            if incident.get("app_file") == "library.py" and incident["address"] == address:
                newest_match = incident
    return newest_match


# error says: File "library.py", line 58, in show_days_left
def find_broken_line(error_lines):
    broken_line = 0
    for line in error_lines:
        if "library.py" in line:
            broken_line = int(line.split(", line ")[1].split(",")[0])
    return broken_line


# reads one part of ai answer, like Reason
def read_part(ai_answer, part_name):
    for line in ai_answer.splitlines():
        if line.startswith(part_name + ":"):
            return line[len(part_name) + 1:].strip()
    return ""


with open("library.py") as code_file:
    code_lines = code_file.read().splitlines()

with open("final_exam.json") as exam_file:
    final_exam = json.load(exam_file)

with open("fix_check.json") as check_file:
    fix_checks = json.load(check_file)

with open(results_file) as saved_file:
    answers = json.load(saved_file)["answers"]

breaks = []

for address in stories:
    for case in final_exam:
        if case["address"] == address:
            chosen_case = case

    for answer in answers:
        if answer["question"] == "4_with_values" and answer["break_name"] == chosen_case["break_name"]:
            chosen_answer = answer

    incident = find_incident(address)
    fix = read_part(chosen_answer["ai_answer"], "Fix")
    line_number_text = str(chosen_answer["ai_line"]) + ": "
    if fix.startswith(line_number_text):
        fix = fix[len(line_number_text):]

    breaks.append({
        "story": stories[address],
        "address": address,
        "open_first": chosen_case["open_first"],
        "error": incident["error_lines"][-1],
        "values": incident["values"],
        "broken_line": find_broken_line(incident["error_lines"]),
        "right_lines": chosen_case["right_lines"],
        "guilty_line": chosen_answer["ai_line"],
        "wrong_value": read_part(chosen_answer["ai_answer"], "Wrong value"),
        "reason": read_part(chosen_answer["ai_answer"], "Reason"),
        "fix": fix,
        "fix_check": fix_checks[address],
        "seconds": chosen_answer["seconds"],
    })

os.makedirs("docs", exist_ok=True)
with open("docs/data.js", "w") as data_file:
    data_file.write("const demo = " + json.dumps({"code": code_lines, "breaks": breaks}, indent=1) + ";\n")

print("saved", len(breaks), "breaks for demo page")

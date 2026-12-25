import ast
import json
import os
import random

from investigator import read_incident
from real_app import break_real_app, find_saved_break, project_folder

# program chooses mistakes, not me. same number gives same choice each time
random.seed(2026)
how_many_of_each_kind = 6
# without this, most easy ones would be wrong spelling only
most_of_same_mistake = 2


# changes one part of line and keeps everything else
def change_part(line, part, new_text):
    return line[:part.col_offset] + new_text + line[part.end_col_offset:]


# finds every small mistake that fits in one file
def find_possible_mistakes(file_name):
    with open(file_name) as code_file:
        code = code_file.read()
    code_lines = code.splitlines()
    mistakes = []

    for part in ast.walk(ast.parse(code)):
        # only parts that start and end on same line
        if not hasattr(part, "lineno") or part.lineno != part.end_lineno:
            continue
        line = code_lines[part.lineno - 1]
        old_text = line[part.col_offset:part.end_col_offset]
        found = []

        if isinstance(part, ast.Return) and part.value is not None:
            found.append(["return is forgotten", change_part(line, part, old_text.replace("return ", "", 1))])

        if isinstance(part, ast.Call) and old_text.endswith("()"):
            found.append(["brackets are forgotten", change_part(line, part, old_text[:-2])])

        if isinstance(part, ast.Attribute):
            found.append(["name is spelled wrong", change_part(line, part, old_text[:-1])])

        if isinstance(part, ast.Constant) and type(part.value) is int:
            found.append(["number is written as text", change_part(line, part, '"' + old_text + '"')])

        if isinstance(part, ast.Assign):
            found.append(["value is empty", change_part(line, part.value, "None")])

        if isinstance(part, ast.Call):
            values = list(part.args)
            for named_value in part.keywords:
                values.append(named_value.value)
            if len(values) == 2:
                first = line[values[0].col_offset:values[0].end_col_offset]
                second = line[values[1].col_offset:values[1].end_col_offset]
                # second one is changed first, so place of first one does not move
                new_line = change_part(line, values[1], first)
                new_line = change_part(new_line, values[0], second)
                found.append(["two values are swapped", new_line])

        for mistake_name, new_line in found:
            mistakes.append({
                "break_name": mistake_name,
                "right_file": file_name,
                "right_lines": [part.lineno],
                "old_line": line,
                "new_line": new_line,
            })
    return mistakes


all_mistakes = []
for file_name in sorted(os.listdir("shortener_app")):
    if file_name.endswith(".py"):
        all_mistakes = all_mistakes + find_possible_mistakes("shortener_app/" + file_name)
print("possible mistakes:", len(all_mistakes))

# keep only mistakes that really break page
breaks = {"easy": [], "hard": []}
for mistake in all_mistakes:
    mistake["app_folder"] = "real_app_copies/try"
    break_real_app(mistake)
    saved_break = find_saved_break(mistake["app_folder"])
    if saved_break == "":
        continue

    os.chdir(os.path.join(project_folder, mistake["app_folder"]))
    clues = read_incident(saved_break)
    os.chdir(project_folder)

    # easy means app broke on same line where mistake is
    guilty_place = mistake["right_file"] + '", line ' + str(mistake["right_lines"][0]) + ","
    mistake["kind"] = "hard"
    if guilty_place in clues["where_it_broke"]:
        mistake["kind"] = "easy"
    breaks[mistake["kind"]].append(mistake)

print("mistakes that break page:", len(breaks["easy"]), "easy and", len(breaks["hard"]), "hard")

exam = []
used_lines = []
for kind in ["easy", "hard"]:
    random.shuffle(breaks[kind])
    chosen = 0
    mistake_names = []
    for mistake in breaks[kind]:
        place = [mistake["right_file"], mistake["right_lines"]]
        too_many = mistake_names.count(mistake["break_name"]) >= most_of_same_mistake
        # one line is used only one time
        if chosen < how_many_of_each_kind and place not in used_lines and not too_many:
            used_lines.append(place)
            mistake_names.append(mistake["break_name"])
            chosen = chosen + 1
            mistake["app_folder"] = "real_app_copies/" + str(len(exam) + 1)
            exam.append(mistake)

with open("real_app_exam.json", "w") as exam_file:
    json.dump(exam, exam_file, indent=4)
print("saved", len(exam), "breaks in real_app_exam.json")

import itertools
import json
import os
import shutil
import subprocess

from app_files import find_app_files

project_folder = os.path.dirname(os.path.abspath(__file__))
copy_folder = os.path.join(project_folder, "fix_copies", "try")
box_name = "incident-box"

# practice apps import recorder, but in box nothing must be saved
empty_recorder = "def watch_app(app):\n    pass\n"


class BoxProblem(Exception):
    pass


# finds which file of app ai means, it can write only library.py in place of full name
def find_file(written_name, app_files):
    for app_file in app_files:
        if os.path.basename(app_file) == os.path.basename(written_name.strip(" `")):
            return app_file
    return ""


# reads all changes from answer of ai. each change has file, line numbers and new code
# second thing says what is wrong with answer
def read_changes(ai_answer, app_files):
    changes = []
    file_name = ""
    numbers = []
    new_lines = []
    inside_code = False

    for line in ai_answer.splitlines():
        if line.strip().startswith("```"):
            if inside_code:
                if file_name == "":
                    return [], "You did not name a file of this app."
                if len(numbers) == 0 or numbers[-1] < numbers[0]:
                    return [], "You did not say which lines to replace, for example: Lines: 12-14"
                change = {
                    "file": file_name, "first_line": numbers[0], "last_line": numbers[-1],
                    "new_lines": remove_numbers(new_lines),
                }
                # ai sometimes writes same change again after some thinking
                if change not in changes:
                    changes.append(change)
                # file can stay same, but each place needs own line numbers
                numbers = []
            new_lines = []
            inside_code = not inside_code
            continue

        if inside_code:
            new_lines.append(line)
            continue

        clean_line = line.replace("*", "").strip()
        if clean_line.lower().startswith("file:"):
            file_name = find_file(clean_line[5:], app_files)
        if clean_line.lower().startswith("lines:"):
            if "," in clean_line or "and" in clean_line:
                return [], "Each place needs its own Lines and its own code block."
            numbers = []
            for word in clean_line[6:].replace("-", " ").split():
                if word.isdigit() and int(word) > 0:
                    numbers.append(int(word))

    if len(changes) == 0:
        if file_name == "":
            return [], "You did not name a file of this app."
        return [], "Your new code must be between ``` and ```."

    for number in range(len(changes) - 1):
        for other_change in changes[number + 1:]:
            same_file = changes[number]["file"] == other_change["file"]
            if same_file and changes[number]["first_line"] <= other_change["last_line"] and other_change["first_line"] <= changes[number]["last_line"]:
                return [], "You changed the same line two times."
    return changes, ""


# ai sees code with line numbers and sometimes writes them back
def remove_numbers(new_lines):
    clean_lines = []
    for line in new_lines:
        number, two_dots, code = line.partition(":")
        if line.strip() == "":
            clean_lines.append("")
        elif two_dots == ":" and number.strip().isdigit():
            # number is followed by one space, other spaces belong to code
            clean_lines.append(code[1:])
        else:
            # one line without number means these are not line numbers
            return new_lines
    return clean_lines


def count_spaces(line):
    return len(line) - len(line.lstrip())


# ai often writes wrong number of spaces at start, in all lines or only in first one. this gives all possible versions
def repair_spaces(new_lines, spaces):
    if len(new_lines) == 0 or count_spaces(new_lines[0]) == spaces:
        return [new_lines]

    # all lines have some spaces too many
    extra_spaces = count_spaces(new_lines[0]) - spaces
    if extra_spaces > 0:
        moved_back = []
        for line in new_lines:
            moved_back.append(line[min(extra_spaces, count_spaces(line)):])
        return [new_lines, moved_back]
    if count_spaces(new_lines[0]) > 0:
        return [new_lines]

    all_moved = []
    for line in new_lines:
        all_moved.append((" " * spaces + line).rstrip())
    first_moved = [" " * spaces + new_lines[0]] + new_lines[1:]
    return [all_moved, first_moved, new_lines]


# gives new code of one file, or says why changes are not possible
def put_changes(code_lines, changes):
    # last place goes first, so line numbers of other places stay same
    changes = sorted(changes, key=lambda change: change["first_line"], reverse=True)
    all_versions = []
    for change in changes:
        if change["last_line"] > len(code_lines):
            return None, "The file has only " + str(len(code_lines)) + " lines."
        spaces = count_spaces(code_lines[change["first_line"] - 1])
        all_versions.append(repair_spaces(change["new_lines"], spaces))

    problem = ""
    # product gives each combination of versions
    for chosen_versions in itertools.product(*all_versions):
        changed_lines = list(code_lines)
        for number in range(len(changes)):
            changed_lines[changes[number]["first_line"] - 1:changes[number]["last_line"]] = chosen_versions[number]
        changed_code = "\n".join(changed_lines) + "\n"
        try:
            compile(changed_code, changes[0]["file"], "exec")
            return changed_code, ""
        except SyntaxError as error:
            # first version is most likely one, so ai reads about that one
            if problem == "":
                problem = "Python can not read the changed file. " + str(error.msg) + " in line " + str(error.lineno) + ": " + str(error.text).strip()
    return None, problem


# real app is never changed, only copy
def make_copy(app_files, changed_files={}):
    if os.path.exists(copy_folder):
        shutil.rmtree(copy_folder)
    for app_file in app_files:
        new_place = os.path.join(copy_folder, app_file)
        os.makedirs(os.path.dirname(new_place), exist_ok=True)
        shutil.copy(os.path.join(project_folder, app_file), new_place)
    for changed_file in changed_files:
        with open(os.path.join(copy_folder, changed_file), "w", encoding="utf-8") as code_file:
            code_file.write(changed_files[changed_file])
    with open(os.path.join(copy_folder, "recorder.py"), "w") as recorder_file:
        recorder_file.write(empty_recorder)


# code of ai runs here. box has no internet, can not change any file and stops by itself
def run_in_box(app, visits):
    job = {"module_name": app["module_name"], "app_name": app["app_name"], "visits": visits}
    command = [
        "docker", "run", "--rm", "--interactive",
        "--network", "none",
        "--read-only",
        "--memory", "256m",
        "--cpus", "1",
        "--pids-limit", "100",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--volume", copy_folder + ":/app:ro",
        "--volume", os.path.join(project_folder, "box") + ":/box:ro",
        box_name, "python", "/box/open_pages.py",
    ]
    try:
        result = subprocess.run(command, input=json.dumps(job), capture_output=True, text=True, timeout=120)
    except FileNotFoundError:
        raise BoxProblem("docker is not installed")
    except subprocess.TimeoutExpired:
        raise BoxProblem("box did not stop")
    if "ANSWERS" not in result.stdout:
        raise BoxProblem(result.stderr.strip()[-600:] or "box gave no answer")
    return json.loads(result.stdout.split("ANSWERS")[-1])


def describe_answer(answer):
    if answer["error"] != "":
        return "breaks with " + answer["error"]
    return "answers " + str(answer["status"]) + " " + answer["text"][:200]


# gives empty text if fix is fine, or tells ai what went wrong
def compare_answers(broken_visit, healthy_before, healthy_after):
    if broken_visit[-1]["status"] >= 500:
        return "The page " + broken_visit[-1]["address"] + " still breaks: " + broken_visit[-1]["error"]

    for visit_number in range(len(healthy_before)):
        before = healthy_before[visit_number]
        after = healthy_after[visit_number]
        for page_number in range(len(before)):
            # app that does not start gives only one answer
            if page_number >= len(after) or after[page_number]["address"] != before[page_number]["address"]:
                return "The app does not start any more: " + describe_answer(after[0])
            same_status = after[page_number]["status"] == before[page_number]["status"]
            if not same_status or after[page_number]["text"] != before[page_number]["text"]:
                return (
                    "The broken page works now, but your change broke another page. Before, "
                    + before[page_number]["address"] + " " + describe_answer(before[page_number])
                    + ". Now it " + describe_answer(after[page_number])
                )
    return ""


# puts changes in copy and opens pages. gives text for ai and new code of changed files
def try_changes(app, changes, broken_visit, healthy_visits, healthy_before):
    changed_files = {}
    for app_file in app["files"]:
        changes_in_file = []
        for change in changes:
            if change["file"] == app_file:
                changes_in_file.append(change)
        if len(changes_in_file) == 0:
            continue
        with open(os.path.join(project_folder, app_file), encoding="utf-8") as code_file:
            code_lines = code_file.read().splitlines()
        changed_code, problem = put_changes(code_lines, changes_in_file)
        if problem != "":
            return problem, {}
        changed_files[app_file] = changed_code

    make_copy(app["files"], changed_files)
    answers = run_in_box(app, [broken_visit] + healthy_visits)
    return compare_answers(answers[0], healthy_before, answers[1:]), changed_files


def prepare_app(app_file, app_name):
    return {
        "files": find_app_files(app_file, app_file),
        "module_name": app_file.replace(".py", "").replace("/", "."),
        "app_name": app_name,
    }

import os
import shutil
import subprocess
import sys

project_folder = os.path.dirname(os.path.abspath(__file__))


# makes fresh copy of app, puts one mistake in it, then uses app until it breaks
def break_real_app(case):
    app_folder = os.path.join(project_folder, case["app_folder"])
    if os.path.exists(app_folder):
        shutil.rmtree(app_folder)

    shutil.copytree("shortener_app", os.path.join(app_folder, "shortener_app"), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy("recorder.py", app_folder)
    shutil.copy("use_shortener.py", app_folder)

    # these lines go at end, so line numbers of app stay same
    with open(os.path.join(app_folder, "shortener_app", "main.py"), "a") as main_file:
        main_file.write("\n\nfrom recorder import watch_app\nwatch_app(app)\n")

    broken_file = os.path.join(app_folder, case["right_file"])
    with open(broken_file) as code_file:
        code_lines = code_file.read().splitlines()
    line_number = case["right_lines"][0]
    code_lines[line_number - 1] = case["new_line"]
    with open(broken_file, "w") as code_file:
        code_file.write("\n".join(code_lines) + "\n")

    # runs in its own process, so mistakes do not mix with each other
    try:
        result = subprocess.run([sys.executable, "use_shortener.py"], cwd=app_folder, capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return "app never stopped"
    return result.stdout


# gives name of saved break, or nothing if app did not break
def find_saved_break(app_folder):
    incident_folder = os.path.join(project_folder, app_folder, "incidents")
    if not os.path.exists(incident_folder):
        return ""
    saved_breaks = sorted(os.listdir(incident_folder))
    if len(saved_breaks) == 0:
        return ""
    return saved_breaks[-1]

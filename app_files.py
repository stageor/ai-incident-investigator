import ast
import os

# local model reads only about 4000 small pieces of text at once, more than this would be cut
most_letters = 9000


# finds which of our own files are imported inside one file
def find_imports(file_name):
    with open(file_name, encoding="utf-8") as code_file:
        # ast is part of python, it reads code without running it
        code_parts = ast.walk(ast.parse(code_file.read()))

    module_names = []
    for part in code_parts:
        # like: import gym.store
        if isinstance(part, ast.Import):
            for imported in part.names:
                module_names.append(imported.name)

        # like: from gym.store import bookings
        if isinstance(part, ast.ImportFrom):
            module_name = part.module or ""
            # dots at start mean same folder or folder above
            if part.level > 0:
                folder = os.path.dirname(file_name)
                for number in range(part.level - 1):
                    folder = os.path.dirname(folder)
                module_name = (folder.replace(os.sep, ".") + "." + module_name).strip(".")

            module_names.append(module_name)
            for imported in part.names:
                module_names.append((module_name + "." + imported.name).strip("."))

    our_files = []
    for module_name in module_names:
        possible_file = module_name.replace(".", os.sep) + ".py"
        # app can also be started from its own folder, so look there too
        for place in [possible_file, os.path.join(os.path.dirname(file_name), possible_file)]:
            if os.path.exists(place) and place not in our_files:
                our_files.append(place)
    return our_files


# file that broke comes first, then main file, then files they import
def find_app_files(broken_file, main_file):
    app_files = [broken_file]
    if main_file != broken_file:
        app_files.append(main_file)

    # new files are added while loop is running, so it checks them too
    for file_name in app_files:
        for imported_file in find_imports(file_name):
            if imported_file not in app_files and os.path.basename(imported_file) != "recorder.py":
                app_files.append(imported_file)
    return app_files


def add_line_numbers(file_name):
    with open(file_name, encoding="utf-8") as code_file:
        code_lines = code_file.read().splitlines()

    # put number before each line, so ai can say exact line
    numbered_code = ""
    for line_number in range(len(code_lines)):
        numbered_code = numbered_code + str(line_number + 1) + ": " + code_lines[line_number] + "\n"
    return numbered_code


# puts code of all files in one text, says which files did not fit
def read_app_code(app_files):
    if len(app_files) == 1:
        return add_line_numbers(app_files[0]), []

    app_code = ""
    left_out = []
    for file_name in app_files:
        file_code = "File " + file_name + "\n" + add_line_numbers(file_name) + "\n"
        # file that broke is always sent
        if app_code == "" or len(app_code) + len(file_code) <= most_letters:
            app_code = app_code + file_code
        else:
            left_out.append(file_name)
    return app_code, left_out

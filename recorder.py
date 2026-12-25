import inspect
import json
import os
import re
import traceback
from datetime import datetime

from fastapi.responses import PlainTextResponse

# value is hidden if its name has one of these words in it
private_words = [
    "password", "token", "secret", "key", "card", "email", "phone", "mobile",
    "address", "eircode", "postcode", "birth", "passport", "iban", "cookie", "authorization",
]

# short words must be whole part of name, because shipping also has pin in it
short_private_words = ["pin", "cvv", "otp", "pps", "dob"]

# these find private things by how they look, even if name says nothing
email_shape = r"[\w.+-]+@[\w-]+\.[\w.-]+"
# 9 or more digits, like phone or card number. date like 2026-12-25 is not hidden
long_number_shape = r"(?<![\w.])(?!\d{4}-\d\d-\d\d)\+?\d(?:[ -]?\d){8,}"
# parts like password='abc'
named_value_shape = r"(\w+) ?= ?('[^']*'|\"[^\"]*\"|\d+)"


def is_private(value_name):
    value_name = value_name.lower()
    for private_word in private_words:
        if private_word in value_name:
            return True
    for name_part in value_name.split("_"):
        if name_part in short_private_words:
            return True
    return False


# goes inside dictionaries and lists, hides private values there too
def hide_private(value_name, value, private_values, level):
    if is_private(value_name):
        # remember it, so it can be removed from error text also
        # key is normal word in python, very short values are in many places, so skip both
        if type(value) in [str, int] and len(str(value)) >= 4 and value_name != "key":
            private_values.append(str(value))
        return "hidden"

    # stops if value goes too deep or has itself inside
    if level > 5:
        return "more inside"

    if isinstance(value, dict):
        clean_dictionary = {}
        for inside_name in value:
            clean_dictionary[inside_name] = hide_private(str(inside_name), value[inside_name], private_values, level + 1)
        return clean_dictionary

    if type(value) in [list, tuple]:
        clean_list = []
        for item in value:
            clean_list.append(hide_private("", item, private_values, level + 1))
        return type(value)(clean_list)

    return value


# hides private things inside any text
def clean_text(text, private_values):
    for private_value in private_values:
        # only whole words, so password "shop" does not change file name practice_shop.py
        whole_word = r"(?<!\w)" + re.escape(private_value) + r"(?!\w)"
        text = re.sub(whole_word, "hidden", text)

    for found_part in re.finditer(named_value_shape, text):
        value_name = found_part.group(1)
        if is_private(value_name):
            text = text.replace(found_part.group(0), value_name + "=hidden")

    text = re.sub(email_shape, "hidden", text)
    text = re.sub(long_number_shape, "hidden", text)
    return text


def is_our_own_code(file_path):
    return os.getcwd() in file_path and "site-packages" not in file_path


# collects shared data of files that broke, because app can change it while running
def collect_shared_values(error, address, private_values):
    address_parts = address.split("/")
    shared_values = []
    names_done = []

    step = error.__traceback__
    while step is not None:
        if is_our_own_code(step.tb_frame.f_code.co_filename):
            for value_name, value in step.tb_frame.f_globals.items():
                is_data = type(value) in [dict, list, str, int, float]
                if not is_data or value_name.startswith("_") or value_name in names_done:
                    continue
                names_done.append(value_name)

                asked_items = []
                if type(value) is dict and not is_private(value_name):
                    for item_name in value:
                        if str(item_name) in address_parts:
                            asked_items.append(item_name)

                # address asks for one item, so save only that item
                for item_name in asked_items:
                    item = hide_private(str(item_name), value[item_name], private_values, 0)
                    shared_values.append(value_name + "[" + repr(item_name) + "] = " + repr(item))

                if len(asked_items) == 0:
                    # first 10 are enough to see what is inside
                    if type(value) is dict:
                        value = dict(list(value.items())[:10])
                    if type(value) is list:
                        value = value[:10]
                    shared_values.append(value_name + " = " + repr(hide_private(value_name, value, private_values, 0)))

        step = step.tb_next

    return shared_values


# collects what was inside our own functions when app broke
def collect_details(error, private_values):
    app_file = "not found"
    found_values = []

    step = error.__traceback__
    while step is not None:
        function = step.tb_frame.f_code

        if is_our_own_code(function.co_filename):
            # keeps folder in name too, like gym/store.py
            app_file = os.path.relpath(function.co_filename)
            for value_name, value in step.tb_frame.f_locals.items():
                name_text = "in " + function.co_name + ": " + value_name + " = "
                if is_private(value_name):
                    hide_private(value_name, value, private_values, 0)
                    found_values.append([name_text, "hidden", ""])
                else:
                    value_text = repr(hide_private(value_name, value, private_values, 0))
                    found_values.append([name_text, value_text, " (" + type(value).__name__ + ")"])

        step = step.tb_next

    # clean only after all private values are known
    saved_values = []
    for name_text, value_text, type_text in found_values:
        # long values are cut, so file stays small
        saved_values.append(name_text + clean_text(value_text, private_values)[:200] + type_text)

    return app_file, saved_values


# runs by itself each time app breaks, saves that break as one file
def save_incident(request, error):
    # %f is millionth part of second, so two breaks do not get same file name
    time_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    error_text = "".join(traceback.format_exception(error))

    # private values found in any place are removed from every place
    private_values = []
    raw_shared_values = collect_shared_values(error, request.url.path, private_values)
    app_file, saved_values = collect_details(error, private_values)

    # page can also break after our function is finished, when it gives back wrong thing
    page_function = inspect.unwrap(request.scope["endpoint"])
    page_file = os.path.relpath(page_function.__code__.co_filename)
    page_place = "after function " + page_function.__name__ + ' was finished, File "' + page_file + '", line ' + str(page_function.__code__.co_firstlineno)
    if app_file == "not found":
        app_file = page_file

    # some errors have many lines, so keep all of them
    what_went_wrong = "".join(traceback.format_exception_only(error)).strip()

    shared_values = []
    for shared_value in raw_shared_values:
        shared_values.append(clean_text(shared_value, private_values)[:300])

    incident = {
        "time": time_now,
        "address": clean_text(request.url.path, private_values),
        "app_file": app_file,
        "main_file": request.app.state.main_file,
        "page_place": page_place,
        "what_went_wrong": clean_text(what_went_wrong, private_values)[:600],
        "values": saved_values,
        "shared_values": shared_values,
        "error_lines": clean_text(error_text, private_values).splitlines(),
    }

    file_name = "incidents/incident_" + time_now + ".json"
    with open(file_name, "w") as incident_file:
        json.dump(incident, incident_file, indent=4)

    return PlainTextResponse("Internal Server Error", status_code=500)


# any app can use this with one line: watch_app(my_app)
def watch_app(app):
    os.makedirs("incidents", exist_ok=True)
    # remembers which file called this function, other files of app are found from there
    app.state.main_file = os.path.relpath(inspect.stack()[1].filename)
    app.add_exception_handler(Exception, save_incident)

import json
import os
import traceback
from datetime import datetime

from fastapi.responses import PlainTextResponse

# values with these words in their name are never saved
private_words = ["password", "token", "secret", "key", "card", "email", "phone"]


def is_private(value_name):
    for private_word in private_words:
        if private_word in value_name.lower():
            return True
    return False


# collects what was inside our own functions when app broke
def collect_details(error):
    project_folder = os.getcwd()
    app_file = "not found"
    saved_values = []

    step = error.__traceback__
    while step is not None:
        function = step.tb_frame.f_code
        our_own_code = project_folder in function.co_filename and ".venv" not in function.co_filename

        if our_own_code:
            app_file = os.path.basename(function.co_filename)
            for value_name, value in step.tb_frame.f_locals.items():
                if is_private(value_name):
                    value_text = "hidden"
                else:
                    # long values are cut, so file stays small
                    value_text = repr(value)[:200] + " (" + type(value).__name__ + ")"
                saved_values.append("in " + function.co_name + ": " + value_name + " = " + value_text)

        step = step.tb_next

    return app_file, saved_values


# runs by itself each time app breaks, saves that break as one file
def save_incident(request, error):
    time_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    error_text = "".join(traceback.format_exception(error))
    app_file, saved_values = collect_details(error)

    incident = {
        "time": time_now,
        "address": request.url.path,
        "app_file": app_file,
        "values": saved_values,
        "error_lines": error_text.splitlines(),
    }

    file_name = "incidents/incident_" + time_now + ".json"
    with open(file_name, "w") as incident_file:
        json.dump(incident, incident_file, indent=4)

    return PlainTextResponse("Internal Server Error", status_code=500)


# any app can use this with one line: watch_app(my_app)
def watch_app(app):
    os.makedirs("incidents", exist_ok=True)
    app.add_exception_handler(Exception, save_incident)

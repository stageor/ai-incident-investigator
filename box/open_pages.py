import importlib
import json
import multiprocessing
import sys
import traceback

from fastapi.testclient import TestClient

# this file runs only inside box. it opens pages of app and says what each page answered

# page that needs longer is stuck
most_seconds = 5


def open_pages(module_name, app_name, addresses):
    sys.path.insert(0, "/app")
    try:
        app = getattr(importlib.import_module(module_name), app_name)
    except Exception as error:
        return [{"address": "start of app", "status": 500, "text": "", "error": describe_error(error)}]

    browser = TestClient(app)
    answers = []
    for address in addresses:
        try:
            answer = browser.get(address)
            answers.append({"address": address, "status": answer.status_code, "text": answer.text, "error": ""})
        except Exception as error:
            answers.append({"address": address, "status": 500, "text": "", "error": describe_error(error)})
    return answers


# short text like: KeyError: 'dune' in library.py line 30
def describe_error(error):
    place = ""
    for part in traceback.extract_tb(error.__traceback__):
        if part.filename.startswith("/app/"):
            place = " in " + part.filename.replace("/app/", "") + " line " + str(part.lineno) + ": " + str(part.line)
    return type(error).__name__ + ": " + str(error)[:300] + place


if __name__ == "__main__":
    job = json.loads(sys.stdin.read())
    all_answers = []
    for addresses in job["visits"]:
        # each visit gets new process, so one visit can not change data of next one
        with multiprocessing.get_context("fork").Pool(1) as new_process:
            visit = new_process.apply_async(open_pages, (job["module_name"], job["app_name"], addresses))
            try:
                all_answers.append(visit.get(timeout=most_seconds))
            except multiprocessing.TimeoutError:
                all_answers.append([{"address": addresses[-1], "status": 500, "text": "", "error": "page never finished"}])
    # app can print too, so our answer starts after this word
    print("ANSWERS" + json.dumps(all_answers))

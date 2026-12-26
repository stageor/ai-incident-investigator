import json
import os

from openai import OpenAI

from app_files import find_app_files, read_app_code

model_name = "gemma4:12b"
# same model, but it can read two times more text. it is made from Modelfile
long_model_name = "gemma4-long"

# none is fast, high thinks longest before answer
thinking_level = "none"

# questions are saved in questions folder
best_question = "4_with_values"
many_files_question = "11_steps_first"

# full place of questions folder, so this works from folder of any app
questions_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions")

# ai runs on this laptop, so no real key is needed
local_ai = OpenAI(base_url="http://localhost:11434/v1", api_key="not-needed")


def read_incident(incident_name):
    with open("incidents/" + incident_name) as incident_file:
        incident = json.load(incident_file)

    app_file = incident["app_file"]
    error_lines = incident["error_lines"]
    where_it_broke = "not found"
    code_that_broke = "not found"

    # most lines are about library code, keep only ones about our app
    for line_number in range(len(error_lines)):
        line = error_lines[line_number]
        if app_file in line:
            where_it_broke = line.strip()
            code_that_broke = error_lines[line_number + 1].strip()

    if where_it_broke == "not found":
        where_it_broke = incident.get("page_place", "not found")

    values = incident.get("values", [])
    if len(values) == 0:
        values = ["no values were saved"]

    shared_values = incident.get("shared_values", [])
    if len(shared_values) == 0:
        shared_values = ["no shared data was saved"]

    # old saved breaks have no main file, so use file that broke
    main_file = incident.get("main_file", app_file)

    clues = {
        "app_files": find_app_files(app_file, main_file),
        "address": incident["address"],
        "where_it_broke": where_it_broke,
        "code_that_broke": code_that_broke,
        "what_went_wrong": incident.get("what_went_wrong", error_lines[-1]),
        "values": "\n".join(values),
        "shared_values": "\n".join(shared_values),
    }
    return clues


# finds newest saved break for one address in one app
def find_incident(app_file, address):
    newest_match = "not found"
    for incident_name in sorted(os.listdir("incidents")):
        if incident_name.endswith(".json"):
            with open("incidents/" + incident_name) as incident_file:
                incident = json.load(incident_file)
            if incident.get("main_file", incident.get("app_file")) == app_file and incident["address"] == address:
                newest_match = incident_name
    return newest_match


# puts real details in place of capital words
def fill_question(clues, question_name):
    with open(os.path.join(questions_folder, question_name + ".txt")) as question_file:
        question = question_file.read()

    app_code, left_out = read_app_code(clues["app_files"])
    if len(left_out) > 0:
        print("these files did not fit:", ", ".join(left_out))

    question = question.replace("ADDRESS", clues["address"])
    question = question.replace("WHERE_IT_BROKE", clues["where_it_broke"])
    question = question.replace("CODE_THAT_BROKE", clues["code_that_broke"])
    question = question.replace("WHAT_WENT_WRONG", clues["what_went_wrong"])
    question = question.replace("SAVED_VALUES", clues["values"])
    question = question.replace("SHARED_VALUES", clues["shared_values"])
    question = question.replace("APP_CODE", app_code)
    return question


def ask_ai(clues, question_name):
    question = fill_question(clues, question_name)

    chosen_model = model_name
    if len(clues["app_files"]) > 1:
        chosen_model = long_model_name

    answer = local_ai.chat.completions.create(
        model=chosen_model,
        reasoning_effort=thinking_level,
        # zero means same question should get same answer each time
        temperature=0,
        # stops answer that never ends, normal answer is much shorter
        max_tokens=800,
        messages=[{"role": "user", "content": question}],
    )
    answer_text = answer.choices[0].message.content
    if answer_text is None:
        answer_text = ""
    # second number says how long question was
    return answer_text, answer.usage.prompt_tokens


# this part runs only when this file is started directly
if __name__ == "__main__":
    # file names have time in them, so newest one comes last
    incident_files = sorted(os.listdir("incidents"))
    newest_file = incident_files[-1]
    clues = read_incident(newest_file)

    question_name = best_question
    if len(clues["app_files"]) > 1:
        question_name = many_files_question

    print("incident file:  ", newest_file)
    print("files in app:   ", ", ".join(clues["app_files"]))
    print("address opened: ", clues["address"])
    print("where it broke: ", clues["where_it_broke"])
    print("code that broke:", clues["code_that_broke"])
    print("what went wrong:", clues["what_went_wrong"])
    print()
    print("asking ai, please wait...")
    print()
    ai_answer, question_length = ask_ai(clues, question_name)
    print(ai_answer)

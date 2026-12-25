import json
import os

from openai import OpenAI

model_name = "gemma4:12b"

# none is fast, high thinks longest before answer
thinking_level = "none"

# questions are saved in questions folder
best_question = "4_with_values"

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

    values = incident.get("values", [])
    if len(values) == 0:
        values = ["no values were saved"]

    clues = {
        "app_file": app_file,
        "address": incident["address"],
        "where_it_broke": where_it_broke,
        "code_that_broke": code_that_broke,
        "what_went_wrong": error_lines[-1],
        "values": "\n".join(values),
    }
    return clues


def read_app_code(app_file):
    with open(app_file) as code_file:
        code_lines = code_file.read().splitlines()

    # put number before each line, so ai can say exact line
    numbered_code = ""
    for line_number in range(len(code_lines)):
        numbered_code = numbered_code + str(line_number + 1) + ": " + code_lines[line_number] + "\n"
    return numbered_code


def ask_ai(clues, question_name):
    with open("questions/" + question_name + ".txt") as question_file:
        question = question_file.read()

    # put real details in place of capital words
    question = question.replace("ADDRESS", clues["address"])
    question = question.replace("WHERE_IT_BROKE", clues["where_it_broke"])
    question = question.replace("CODE_THAT_BROKE", clues["code_that_broke"])
    question = question.replace("WHAT_WENT_WRONG", clues["what_went_wrong"])
    question = question.replace("SAVED_VALUES", clues["values"])
    question = question.replace("APP_CODE", read_app_code(clues["app_file"]))

    answer = local_ai.chat.completions.create(
        model=model_name,
        reasoning_effort=thinking_level,
        # zero means same question should get same answer each time
        temperature=0,
        messages=[{"role": "user", "content": question}],
    )
    answer_text = answer.choices[0].message.content
    if answer_text is None:
        answer_text = ""
    return answer_text


# this part runs only when this file is started directly
if __name__ == "__main__":
    # file names have time in them, so newest one comes last
    incident_files = sorted(os.listdir("incidents"))
    newest_file = incident_files[-1]
    clues = read_incident(newest_file)

    print("incident file:  ", newest_file)
    print("address opened: ", clues["address"])
    print("where it broke: ", clues["where_it_broke"])
    print("code that broke:", clues["code_that_broke"])
    print("what went wrong:", clues["what_went_wrong"])
    print()
    print("asking ai, please wait...")
    print()
    print(ask_ai(clues, best_question))

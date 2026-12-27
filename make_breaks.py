import json
import sys

from fastapi.testclient import TestClient

from cinema.main import cinema_app
from gym.main import gym_app
from library import library_app
from practice_shop import shop_app
from real_app import break_real_app

# test client opens addresses without starting real server
browsers = {
    "practice_shop.py": TestClient(shop_app, raise_server_exceptions=False),
    "library.py": TestClient(library_app, raise_server_exceptions=False),
    "cinema/main.py": TestClient(cinema_app, raise_server_exceptions=False),
    "gym/main.py": TestClient(gym_app, raise_server_exceptions=False),
}

# word after make_breaks.py says which exam to use
exam_file = "answer_sheet.json"
if len(sys.argv) > 1:
    exam_file = sys.argv[1]

with open(exam_file) as sheet_file:
    answer_sheet = json.load(sheet_file)

# file for fix agent has breaks inside, other files are only breaks
if "breaks" in answer_sheet:
    answer_sheet = answer_sheet["breaks"]

for case in answer_sheet:
    print("break:", case["break_name"])

    # real app has its own copy for each mistake
    if "app_folder" in case:
        print(break_real_app(case))
        continue

    browser = browsers[case["app_file"]]

    for address in case["open_first"]:
        print("  ", address, "->", browser.get(address).status_code)

    print("  ", case["address"], "->", browser.get(case["address"]).status_code)

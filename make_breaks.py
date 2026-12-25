import json
import sys

from fastapi.testclient import TestClient

from gym.main import gym_app
from library import library_app
from practice_shop import shop_app

# test client opens addresses without starting real server
browsers = {
    "practice_shop.py": TestClient(shop_app, raise_server_exceptions=False),
    "library.py": TestClient(library_app, raise_server_exceptions=False),
    "gym/main.py": TestClient(gym_app, raise_server_exceptions=False),
}

# word after make_breaks.py says which exam to use
exam_file = "answer_sheet.json"
if len(sys.argv) > 1:
    exam_file = sys.argv[1]

with open(exam_file) as sheet_file:
    answer_sheet = json.load(sheet_file)

for case in answer_sheet:
    browser = browsers[case["app_file"]]
    print("break:", case["break_name"])

    for address in case["open_first"]:
        print("  ", address, "->", browser.get(address).status_code)

    print("  ", case["address"], "->", browser.get(case["address"]).status_code)

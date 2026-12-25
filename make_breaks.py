import json
import time
import urllib.error
import urllib.request

shop_address = "http://127.0.0.1:8000"


def open_address(address):
    try:
        urllib.request.urlopen(shop_address + address)
        return "opened fine"
    except urllib.error.HTTPError as problem:
        return "broke with error " + str(problem.code)


with open("answer_sheet.json") as sheet_file:
    answer_sheet = json.load(sheet_file)

try:
    open_address("/")
except urllib.error.URLError:
    print("shop is not running, start it first")
    raise SystemExit

for case in answer_sheet:
    print("break:", case["break_name"])

    for address in case["open_first"]:
        print("  ", address, "->", open_address(address))

    print("  ", case["address"], "->", open_address(case["address"]))

    # file names use seconds, so wait to keep each file separate
    time.sleep(1.1)

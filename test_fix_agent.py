import subprocess

import pytest

import fix_agent
import fix_tester
from fix_tester import box_name, compare_answers, prepare_app, put_changes, read_changes, run_in_box

good_answer = """Reason: shop never checks product
File: shop.py
Lines: 2-3
```python
2:     price = prices.get(name)
3:     return price
```"""


def test_change_is_read_without_line_numbers():
    changes, problem = read_changes(good_answer, ["shop.py"])
    assert problem == ""
    assert changes == [{
        "file": "shop.py", "first_line": 2, "last_line": 3,
        "new_lines": ["    price = prices.get(name)", "    return price"],
    }]


def test_two_places_can_be_changed():
    two_places = "File: shop.py\nLines: 1\n```python\nlimit = 3\n```\nLines: 4\n```python\nif limit > 2:\n```"
    changes, problem = read_changes(two_places, ["shop.py"])
    assert problem == ""
    code_lines = ["max = 3", "", "def show():", "    if max > 2:", "        return 1"]
    changed_code, problem = put_changes(code_lines, changes)
    assert problem == ""
    assert changed_code == "limit = 3\n\ndef show():\n    if limit > 2:\n        return 1\n"


def test_one_block_for_two_places_is_explained():
    changes, problem = read_changes(good_answer.replace("2-3", "2, 9"), ["shop.py"])
    assert changes == []
    assert "own code block" in problem


def test_other_files_can_not_be_changed():
    changes, problem = read_changes(good_answer.replace("shop.py", "/etc/passwd"), ["shop.py"])
    assert changes == []
    assert "did not name a file" in problem


def test_answer_without_code_is_explained():
    changes, problem = read_changes("File: shop.py\nLines: 2\nprice = 1", ["shop.py"])
    assert changes == []
    assert "```" in problem


def test_missing_spaces_are_added():
    code_lines = ["def show():", "    price = prices[name]", "    return price"]
    # no line has its spaces
    change = {"file": "shop.py", "first_line": 2, "last_line": 2, "new_lines": ["if name == 1:", "    return 0", "price = 5"]}
    changed_code, problem = put_changes(code_lines, [change])
    assert problem == ""
    assert "    if name == 1:\n        return 0\n    price = 5\n    return price" in changed_code
    # only first line lost its spaces
    change["new_lines"] = ["if name == 1:", "        return 0", "    price = 5"]
    assert put_changes(code_lines, [change]) == (changed_code, "")


def test_one_space_too_many_is_removed():
    code_lines = ["def show():", "    for week in weeks:", "        print(week)", "    return 1"]
    change = {"file": "shop.py", "first_line": 2, "last_line": 3, "new_lines": ["     for week in days:", "         print(week)"]}
    changed_code, problem = put_changes(code_lines, [change])
    assert problem == ""
    assert changed_code == "def show():\n    for week in days:\n        print(week)\n    return 1\n"


def test_same_change_written_again_counts_once():
    changes, problem = read_changes(good_answer + "\nLet me check that again.\n" + good_answer, ["shop.py"])
    assert problem == ""
    assert len(changes) == 1


def test_code_that_python_can_not_read_is_explained():
    changed_code, problem = put_changes(["price = 1"], [{"file": "shop.py", "first_line": 1, "last_line": 1, "new_lines": ["price = = 1"]}])
    assert changed_code is None
    assert "can not read" in problem


def make_answer(address, status, text, error=""):
    return {"address": address, "status": status, "text": text, "error": error}


def test_other_pages_must_stay_same():
    before = [[make_answer("/tea", 200, "3")]]
    broken_visit = [make_answer("/cake", 404, "no cake")]
    assert compare_answers(broken_visit, before, before) == ""
    assert "broke another page" in compare_answers(broken_visit, before, [[make_answer("/tea", 200, "4")]])
    assert "still breaks" in compare_answers([make_answer("/cake", 500, "", "KeyError")], before, before)


# ai and box are replaced here, so this checks only loop
def test_agent_reads_problem_and_tries_again(monkeypatch):
    questions = []
    second_answer = good_answer.replace("prices.get(name)", "prices.get(name, 0)")
    ready_answers = ["i do not know", good_answer, good_answer, second_answer]

    def give_ready_answer(messages):
        questions.append(messages[-1]["content"])
        return ready_answers[len(questions) - 1]

    def test_change(app, changes, broken_visit, healthy_visits, healthy_before):
        if "0" in changes[0]["new_lines"][0]:
            return "", {}
        return "The page /cake still breaks: TypeError", {}

    monkeypatch.setattr(fix_agent, "ask_with_history", give_ready_answer)
    monkeypatch.setattr(fix_agent, "try_changes", test_change)
    monkeypatch.setattr(fix_agent, "fill_question", lambda clues, question_name: "repair it")
    monkeypatch.setattr(fix_agent, "make_copy", lambda files: None)
    monkeypatch.setattr(fix_agent, "run_in_box", lambda app, visits: [])

    tries = fix_agent.repair({"files": ["shop.py"]}, {}, ["/cake"], [])
    assert len(tries) == 4
    assert tries[-1]["problem"] == ""
    assert "did not name a file" in questions[1]
    assert "TypeError" in questions[2]
    assert "already tried exactly this" in questions[3]


def box_is_ready():
    try:
        return subprocess.run(["docker", "image", "inspect", box_name], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


needs_box = pytest.mark.skipif(not box_is_ready(), reason="box is not built or docker is closed")


# makes small app in copy folder and opens pages in real box
def use_small_app(monkeypatch, tmp_path, page_code):
    (tmp_path / "small.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n\n\n@app.get('/')\ndef show():\n" + page_code)
    (tmp_path / "small.py").chmod(0o644)
    tmp_path.chmod(0o755)
    monkeypatch.setattr(fix_tester, "copy_folder", str(tmp_path))
    return run_in_box({"module_name": "small", "app_name": "app"}, [["/"]])[0][0]


@needs_box
def test_endless_page_is_stopped(monkeypatch, tmp_path):
    assert use_small_app(monkeypatch, tmp_path, "    while True:\n        pass\n")["error"] == "page never finished"


@needs_box
def test_code_can_not_change_files(monkeypatch, tmp_path):
    answer = use_small_app(monkeypatch, tmp_path, "    open('/app/small.py', 'w')\n")
    assert "Read-only file system" in answer["error"] or "Permission denied" in answer["error"]
    assert "while" not in (tmp_path / "small.py").read_text()


@needs_box
def test_code_has_no_internet(monkeypatch, tmp_path):
    answer = use_small_app(monkeypatch, tmp_path, "    import socket\n    socket.create_connection(('1.1.1.1', 53), 2)\n")
    assert "unreachable" in answer["error"]


@needs_box
def test_real_break_is_seen_in_box():
    app = prepare_app("library.py", "library_app")
    fix_tester.make_copy(app["files"])
    broken, healthy = run_in_box(app, [["/borrow/asha/dune/14", "/days-left/asha"], ["/book/dune"]])
    assert "TypeError" in broken[1]["error"]
    assert "library.py line 58" in broken[1]["error"]
    assert healthy[0]["status"] == 200

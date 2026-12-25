from app_files import find_app_files, read_app_code


def test_all_files_of_gym_are_found():
    app_files = find_app_files("gym/coaches.py", "gym/main.py")
    # file that broke must be first, because it is most important
    assert app_files[0] == "gym/coaches.py"
    assert sorted(app_files) == [
        "gym/bookings.py", "gym/classes.py", "gym/coaches.py",
        "gym/main.py", "gym/prices.py", "gym/store.py",
    ]


def test_app_with_one_file_stays_one_file():
    assert find_app_files("library.py", "library.py") == ["library.py"]


# tmp_path is empty folder that pytest makes for each test
def test_dots_in_import_are_understood(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cafe" / "pages").mkdir(parents=True)
    (tmp_path / "cafe" / "main.py").write_text("from .pages import (\n    menu,\n)\n")
    (tmp_path / "cafe" / "pages" / "menu.py").write_text("from ..store import drinks\n")
    (tmp_path / "cafe" / "store.py").write_text("drinks = []\n")

    app_files = find_app_files("cafe/main.py", "cafe/main.py")
    assert app_files == ["cafe/main.py", "cafe/pages/menu.py", "cafe/store.py"]


def test_big_file_is_left_out_and_named(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "main.py").write_text("import big\nimport small\n")
    (tmp_path / "big.py").write_text("number = 1\n" * 2000)
    (tmp_path / "small.py").write_text("number = 1\n")

    app_code, left_out = read_app_code(find_app_files("main.py", "main.py"))
    assert left_out == ["big.py"]
    assert "File small.py" in app_code

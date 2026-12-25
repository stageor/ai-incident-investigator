import os

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from recorder import watch_app

# small app only for this test, every private value here is made up
little_app = FastAPI()
watch_app(little_app)
browser = TestClient(little_app, raise_server_exceptions=False)

# shared data, app can change it while running
snack_prices = {"tea": "10", "coffee": 4}
api_key = "made-up-key-55"


class Customer(BaseModel):
    name: str
    password: str
    pin: int


@little_app.get("/login/{member_name}/{password}")
def login(member_name, password):
    raise ValueError("wrong password " + password)


@little_app.get("/inside-dictionary")
def inside_dictionary():
    customers = [{"name": "asha", "login": {"password": "tiger-77", "pin": 4821}}]
    return customers[5]


@little_app.get("/inside-object")
def inside_object():
    customer = Customer(name="asha", password="tiger-77", pin=4821)
    return customer.town


@little_app.get("/inside-error")
def inside_error():
    members = {}
    return members["asha@example.com"]


@little_app.get("/inside-note")
def inside_note():
    note = "call asha on +353 87 000 1234, card 4000 0000 0000 0002"
    return note + 5


@little_app.get("/useful-clues")
def useful_clues():
    price = "10"
    shipping_cost = 2
    each_pays = 10 / 3
    event_day = "2026-12-25"
    return shipping_cost + price


@little_app.get("/snack/{snack_name}")
def snack_price(snack_name):
    return snack_prices[snack_name] + 1


# app promises number but gives back nothing, so it breaks after function is finished
@little_app.get("/wrong-answer", response_model=int)
def wrong_answer():
    return None


# breaks app, reads every file recorder saved, then removes those test files
def break_app(address, how_many_times):
    files_before = os.listdir("incidents")
    for number in range(how_many_times):
        browser.get(address)

    saved_texts = []
    for file_name in os.listdir("incidents"):
        if file_name not in files_before:
            with open("incidents/" + file_name) as incident_file:
                saved_texts.append(incident_file.read())
            os.remove("incidents/" + file_name)
    return saved_texts


def saved_text(address):
    saved_texts = break_app(address, 1)
    assert len(saved_texts) == 1
    return saved_texts[0]


def test_password_is_removed_everywhere():
    text = saved_text("/login/asha/tiger-77")
    assert "tiger-77" not in text


def test_private_values_inside_dictionary_are_hidden():
    text = saved_text("/inside-dictionary")
    assert "tiger-77" not in text
    assert "4821" not in text


def test_private_values_inside_object_are_hidden():
    text = saved_text("/inside-object")
    assert "tiger-77" not in text
    assert "4821" not in text


def test_email_inside_error_is_hidden():
    text = saved_text("/inside-error")
    assert "asha@example.com" not in text


def test_phone_and_card_number_inside_note_are_hidden():
    text = saved_text("/inside-note")
    assert "87 000 1234" not in text
    assert "4000 0000" not in text


def test_breaks_in_same_second_are_all_saved():
    saved_texts = break_app("/inside-error", 20)
    assert len(saved_texts) == 20


def test_only_asked_item_of_shared_data_is_saved():
    text = saved_text("/snack/tea")
    assert "snack_prices['tea'] = '10'" in text
    assert "coffee" not in text


def test_private_shared_data_is_hidden():
    text = saved_text("/snack/tea")
    assert "api_key" in text
    assert "made-up-key-55" not in text


def test_break_after_function_is_finished_is_explained():
    text = saved_text("/wrong-answer")
    assert "after function wrong_answer was finished" in text
    assert '"app_file": "test_recorder.py"' in text


# hiding too much is also bad, ai needs these clues
def test_useful_clues_stay():
    text = saved_text("/useful-clues")
    assert "price = '10' (str)" in text
    assert "shipping_cost = 2 (int)" in text
    assert "each_pays = 3.33" in text
    assert "2026-12-25" in text

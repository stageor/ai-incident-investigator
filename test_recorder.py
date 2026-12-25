import os

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from recorder import watch_app

# small app only for this test, every private value here is made up
little_app = FastAPI()
watch_app(little_app)
browser = TestClient(little_app, raise_server_exceptions=False)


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


# breaks app, reads what recorder saved, then removes that test file
def saved_text(address):
    files_before = os.listdir("incidents")
    browser.get(address)

    new_files = []
    for file_name in os.listdir("incidents"):
        if file_name not in files_before:
            new_files.append(file_name)
    assert len(new_files) == 1

    file_path = "incidents/" + new_files[0]
    with open(file_path) as incident_file:
        text = incident_file.read()
    os.remove(file_path)
    return text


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


# hiding too much is also bad, ai needs these clues
def test_useful_clues_stay():
    text = saved_text("/useful-clues")
    assert "price = '10' (str)" in text
    assert "shipping_cost = 2 (int)" in text
    assert "each_pays = 3.33" in text
    assert "2026-12-25" in text

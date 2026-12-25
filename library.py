import os
import urllib.request
from datetime import datetime

from fastapi import FastAPI

from recorder import watch_app

library_app = FastAPI()
watch_app(library_app)

books = {
    "dune": {"title": "Dune", "pages": 412, "copies": 2},
    "emma": {"title": "Emma", "pages": 474, "copies": 1},
    "ulysses": {"title": "Ulysses", "pages": 730},
}
members = [
    {"name": "asha", "joined": 2021},
    {"name": "liam", "joined": 2024},
]
shelves = ["history", "science", "poems"]
loans = {}
waiting_days = []
next_event_date = "2027-02-30"
max = 3


@library_app.get("/book/{book_id}")
def show_book(book_id):
    book = books[book_id]
    return {"title": book["title"], "pages": book["pages"]}


@library_app.get("/copies/{book_id}")
def show_copies(book_id):
    book = books[book_id]
    copies = book["copies"]
    return {"title": book["title"], "copies": copies}


@library_app.get("/shelf/{shelf_number}")
def show_shelf(shelf_number):
    shelf = shelves[int(shelf_number)]
    return {"shelf": shelf}


@library_app.get("/borrow/{member_name}/{book_id}/{days}")
def borrow_book(member_name, book_id, days):
    if len(loans) >= max:
        return {"message": "too many loans today"}
    loans[member_name] = {"book": book_id, "days": days}
    return {"member": member_name, "borrowed": book_id}


@library_app.get("/days-left/{member_name}")
def show_days_left(member_name):
    loan = loans[member_name]
    days_left = loan["days"] - 1
    return {"member": member_name, "days_left": days_left}


@library_app.get("/register/{full_name}")
def register_member(full_name):
    first_name, last_name = full_name.split("-")
    members.append({"name": first_name, "joined": 2026})
    return {"registered": first_name, "family_name": last_name}


def find_member(member_name):
    for member in members:
        if member["name"] == member_name:
            return member["name"]
    return {"name": member_name, "joined": 0}


@library_app.get("/member/{member_name}")
def show_member(member_name):
    member = find_member(member_name)
    return {"member": member_name, "joined": member["joined"]}


@library_app.get("/reading-plan/{book_id}")
def show_reading_plan(book_id):
    pages = books[book_id]["pages"]
    plan = {}
    for weeks in range(0, 4):
        plan[weeks] = pages / weeks
    return {"pages_each_week": plan}


@library_app.get("/longest-book")
def show_longest_book():
    page_counts = []
    for book_id in books:
        page_counts.append(books[book_id]["pages"])
    longest = max(page_counts)
    return {"longest_book_pages": longest}


@library_app.get("/shortest-wait")
def show_shortest_wait():
    shortest = min(waiting_days)
    return {"shortest_wait": shortest}


@library_app.get("/next-event")
def show_next_event():
    event_day = datetime.strptime(next_event_date, "%Y-%m-%d")
    return {"next_event": event_day.strftime("%d %B %Y")}


@library_app.get("/contact")
def show_contact():
    contact_address = os.environ["LIBRARY_CONTACT"]
    return {"contact": contact_address}


@library_app.get("/reviews/{book_id}")
def show_reviews(book_id):
    review_page = urllib.request.urlopen("http://127.0.0.1:9/reviews/" + book_id)
    return {"reviews": review_page.read().decode()}

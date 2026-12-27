from datetime import datetime

from fastapi import APIRouter

from cinema.store import members

member_pages = APIRouter()


def find_member(member_name):
    for name in members:
        if name == member_name:
            return members[name]


@member_pages.get("/join/{member_name}")
def join_club(member_name):
    members[member_name] = {"name": member_name, "point": 10}
    return {"welcome": member_name}


@member_pages.get("/points/{member_name}")
def show_points(member_name):
    member = find_member(member_name)
    return {"member": member["name"], "points": member["points"]}


@member_pages.get("/birthday/{member_name}")
def show_birthday(member_name):
    birthday = datetime.strptime(members[member_name]["birthday"], "%Y-%m-%d")
    return {"member": member_name, "birthday_month": birthday.month}


@member_pages.get("/use-points/{member_name}/{points}")
def use_points(member_name, points):
    points_left = members[member_name]["points"] - int(points)
    return {"member": member_name, "points_left": points_left}


# pages are found by name, so new page needs only one line here
def show_club_days():
    return {"club_days": ["monday", "thursday"]}


def show_club_gift():
    return {"gift": "poster"}


club_pages = {"days": show_club_days, "gift": show_club_gift()}


@member_pages.get("/club/{page_name}")
def show_club_page(page_name):
    show_page = club_pages[page_name]
    return show_page()

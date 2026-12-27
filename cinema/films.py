from fastapi import APIRouter

from cinema.store import films, rooms, show_hours, stars, trailers

film_pages = APIRouter()


@film_pages.get("/film/{film_name}")
def show_film(film_name):
    film = films[film_name]
    return {"title": film["title"], "room": film["room"]}


@film_pages.get("/stars/{film_name}")
def show_stars(film_name):
    film_stars = stars[film_name]
    average = sum(film_stars) / len(film_stars)
    return {"film": film_name, "average": average}


@film_pages.get("/trailer/{film_name}")
def show_trailer(film_name):
    trailer = trailers[film_name]
    return {"film": film_name, "watch_at": trailer["address"]}


@film_pages.get("/summary/{film_name}")
def show_summary(film_name):
    with open("summaries/" + film_name + ".txt") as summary_file:
        summary = summary_file.read()
    return {"film": film_name, "summary": summary}


@film_pages.get("/end-time/{film_name}/{start_hour}")
def show_end_time(film_name, start_hour):
    all_minutes = int(start_hour) * 60 + films[film_name]["minutes"]
    end_time = str(all_minutes // 60 % 24) + ":" + str(all_minutes % 60).zfill(2)
    return {"film": film_name, "ends_at": end_time}


@film_pages.get("/next-show/{hour}")
def show_next_show(hour):
    later_hours = []
    for show_hour in show_hours:
        if show_hour > int(hour):
            later_hours.append(show_hour)
    return {"next_show": later_hours[0]}


@film_pages.get("/seats/{film_name}")
def show_seats(film_name):
    room_name = films[film_name]["room"]
    seats = rooms[room_name]["seats"]
    return {"film": film_name, "seats": seats}


@film_pages.get("/seats-in-row/{room_name}")
def show_seats_in_row(room_name):
    room = rooms[room_name]
    return {"room": room_name, "seats_in_row": room["seats"] // room["rows"]}

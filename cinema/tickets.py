from fastapi import APIRouter

from cinema.prices import make_ticket, price_for_age
from cinema.store import bookings, films, ticket_prices

ticket_pages = APIRouter()

tickets_sold = 0


@ticket_pages.get("/ticket-prices")
def show_ticket_prices():
    return ticket_prices


@ticket_pages.get("/price/{age}")
def show_price(age):
    price = price_for_age(int(age))
    return {"age": int(age), "price_with_glasses": price + 2}


@ticket_pages.get("/ticket/{film_name}/{seat}")
def show_ticket(film_name, seat):
    ticket = make_ticket(int(seat), films[film_name]["title"])
    return {"ticket": ticket}


@ticket_pages.get("/sell-ticket")
def sell_ticket():
    tickets_sold = tickets_sold + 1
    return {"tickets_sold": tickets_sold}


@ticket_pages.get("/book/{person}/{film_name}/{seats}")
def book_seats(person, film_name, seats):
    bookings[person] = {"film": film_name, "seats": seats}
    return {"person": person, "booked": film_name}


@ticket_pages.get("/pay/{person}")
def show_pay(person):
    total = ticket_prices["adult"] * bookings[person]["seats"] + 1
    return {"person": person, "total_with_fee": total}


@ticket_pages.get("/cancel/{person}")
def cancel_booking(person):
    booking = bookings.pop(person)
    return {"cancelled": booking["film"]}


@ticket_pages.get("/cancel-film/{film_name}")
def cancel_film(film_name):
    for person in bookings:
        if bookings[person]["film"] == film_name:
            del bookings[person]
    return {"film": film_name, "bookings_left": len(bookings)}

from fastapi import FastAPI

from cinema.films import film_pages
from cinema.members import member_pages
from cinema.tickets import ticket_pages
from recorder import watch_app

cinema_app = FastAPI()
cinema_app.include_router(film_pages)
cinema_app.include_router(ticket_pages)
cinema_app.include_router(member_pages)
watch_app(cinema_app)

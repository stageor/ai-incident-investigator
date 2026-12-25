from fastapi import FastAPI

from gym.bookings import booking_pages
from gym.classes import class_pages
from gym.coaches import coach_pages
from recorder import watch_app

gym_app = FastAPI()
gym_app.include_router(class_pages)
gym_app.include_router(booking_pages)
gym_app.include_router(coach_pages)
watch_app(gym_app)

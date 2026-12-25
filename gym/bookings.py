from fastapi import APIRouter

from gym.prices import find_price
from gym.store import bookings, gym_classes, joining_fee

booking_pages = APIRouter()


@booking_pages.get("/places-left/{class_name}")
def show_places_left(class_name):
    places = gym_classes[class_name]["places"]
    booked = bookings.count(class_name)
    return {"class": class_name, "places_left": places - booked}


@booking_pages.get("/last-booking")
def show_last_booking():
    last_booking = bookings[-1]
    return {"last_booking": last_booking}


@booking_pages.get("/first-visit/{class_name}")
def show_first_visit(class_name):
    total = find_price(class_name) + joining_fee
    return {"class": class_name, "total": total}


@booking_pages.get("/share-cost/{class_name}/{friends}")
def share_cost(class_name, friends):
    each_pays = find_price(class_name) / int(friends)
    return {"class": class_name, "each_pays": each_pays}

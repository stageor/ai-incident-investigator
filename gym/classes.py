from fastapi import APIRouter

from gym.prices import price_for_group, student_price
from gym.store import gym_classes

class_pages = APIRouter()


@class_pages.get("/class/{class_name}")
def show_class(class_name):
    gym_class = gym_classes[class_name]
    return {"class": class_name, "price": gym_class["price"]}


@class_pages.get("/change-price/{class_name}/{new_price}")
def change_price(class_name, new_price):
    gym_classes[class_name]["price"] = new_price
    return {"class": class_name, "price": new_price}


@class_pages.get("/student-price/{class_name}")
def show_student_price(class_name):
    price = student_price(class_name)
    return {"class": class_name, "student_price": round(price, 2)}


@class_pages.get("/group-price/{class_name}/{group_size}")
def show_group_price(class_name, group_size):
    price = price_for_group(group_size, class_name)
    return {"class": class_name, "group_price": price}

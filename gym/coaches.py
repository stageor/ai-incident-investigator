from fastapi import APIRouter

from gym.store import gym_classes

coach_pages = APIRouter()


@coach_pages.get("/coach/{class_name}")
def show_coach(class_name):
    coach = gym_classes[class_name]["coach"]
    return {"class": class_name, "coach": coach}

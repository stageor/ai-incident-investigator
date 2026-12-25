from gym.store import gym_classes


def find_price(class_name):
    return gym_classes[class_name]["price"]


def student_price(class_name):
    price = find_price(class_name)
    lower_price = price * 0.8


def price_for_group(class_name, group_size):
    return find_price(class_name) * int(group_size)

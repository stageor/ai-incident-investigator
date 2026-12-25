import json
import os
import traceback
from datetime import datetime

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

shop_app = FastAPI()

product_prices = {"tea": 3, "coffee": 4, "sandwich": 6}

os.makedirs("incidents", exist_ok=True)


# runs by itself each time app breaks, saves that break as one file
@shop_app.exception_handler(Exception)
def save_incident(request, error):
    time_now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    error_text = "".join(traceback.format_exception(error))

    incident = {
        "time": time_now,
        "address": request.url.path,
        "error_lines": error_text.splitlines(),
    }

    file_name = "incidents/incident_" + time_now + ".json"
    with open(file_name, "w") as incident_file:
        json.dump(incident, incident_file, indent=4)

    return PlainTextResponse("Internal Server Error", status_code=500)


@shop_app.get("/")
def show_welcome():
    return {"message": "practice shop is open"}


@shop_app.get("/price/{product_name}")
def show_price(product_name):
    price = product_prices[product_name]
    return {"product": product_name, "price": price}


delivery_charge = 2


@shop_app.get("/bill/{product_name}")
def show_bill(product_name):
    price = product_prices[product_name]
    bill = price + delivery_charge
    return {"product": product_name, "bill": bill}


@shop_app.get("/set-price/{product_name}/{new_price}")
def set_price(product_name, new_price):
    product_prices[product_name] = new_price
    return {"product": product_name, "new_price": new_price}


@shop_app.get("/split-bill/{product_name}/{number_of_people}")
def split_bill(product_name, number_of_people):
    price = product_prices[product_name]
    each_person_pays = price / int(number_of_people)
    return {"product": product_name, "each_person_pays": each_person_pays}


@shop_app.get("/menu")
def show_menu():
    product_names = list(product_prices)
    menu = []
    for position in range(len(product_names) + 1):
        menu.append(product_names[position])
    return {"menu": menu}


orders = []


@shop_app.get("/order/{product_name}")
def place_order(product_name):
    orders.append(product_name)
    return {"ordered": product_name}


@shop_app.get("/last-order")
def show_last_order():
    last_order = orders[-1]
    return {"last_order": last_order}


customers = {}


@shop_app.get("/add-customer/{customer_name}/{town}")
def add_customer(customer_name, town):
    customers[customer_name] = {"name": customer_name, "adress": town}
    return {"customer": customer_name, "saved": True}


@shop_app.get("/customer/{customer_name}")
def show_customer(customer_name):
    customer = customers[customer_name]
    return {"name": customer["name"], "address": customer["address"]}


free_delivery_limit = "20"


@shop_app.get("/delivery/{product_name}")
def show_delivery(product_name):
    price = product_prices[product_name]
    if price > free_delivery_limit:
        return {"product": product_name, "delivery": 0}
    return {"product": product_name, "delivery": delivery_charge}


def make_receipt(product_name, price):
    receipt = product_name.upper() + " costs " + str(price)
    return receipt


@shop_app.get("/receipt/{product_name}")
def show_receipt(product_name):
    price = product_prices[product_name]
    receipt = make_receipt(price, product_name)
    return {"receipt": receipt}


def add_tax(price):
    price_with_tax = price * 1.23


@shop_app.get("/price-with-tax/{product_name}")
def show_price_with_tax(product_name):
    price_with_tax = add_tax(product_prices[product_name])
    rounded_price = round(price_with_tax, 2)
    return {"product": product_name, "price_with_tax": rounded_price}


@shop_app.get("/buy/{product_name}/{quantity}")
def buy_product(product_name, quantity):
    price = product_prices[product_name]
    total = price * int(quantity)
    return {"product": product_name, "total": total}


@shop_app.get("/opening-hours")
def show_opening_hours():
    with open("opening_hours.txt") as hours_file:
        opening_hours = hours_file.read()
    return {"opening_hours": opening_hours}

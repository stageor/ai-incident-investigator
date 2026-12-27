from cinema.store import ticket_prices


def price_for_age(age):
    if age < 12:
        return ticket_prices["child"]
    if age > 65:
        return ticket_prices["senior"]
    price = ticket_prices["adult"]


def make_ticket(title, seat):
    return title.upper() + " seat " + str(seat)

const repairs = [
 {
  "story": "A 30 year old wants to know the ticket price. The page crashes.",
  "open_first": [],
  "address": "/price/30",
  "error": "TypeError: unsupported operand type(s) for +: 'NoneType' and 'int' in cinema/tickets.py line 19: return {\"age\": int(age), \"price_with_glasses\": price + 2}",
  "tries": [
   {
    "reason": "The `price_for_age` function does not have a return statement for ages between 12 and 65, resulting in `None`.",
    "changes": [
     {
      "file": "cinema/prices.py",
      "first_line": 4,
      "last_line": 12,
      "new_lines": [
       "def price_for_age(age):",
       "    if age < 12:",
       "        return ticket_prices[\"child\"]",
       "    if age > 65:",
       "        return ticket_prices[\"senior\"]",
       "    return ticket_prices[\"adult\"]"
      ]
     }
    ],
    "problem": "The page start of app still breaks: ImportError: cannot import name 'make_ticket' from 'cinema.prices' (/app/cinema/prices.py) in cinema/tickets.py line 3: from cinema.prices import make_ticket, price_for_age"
   },
   {
    "reason": "The previous fix replaced the entire function block including `make_ticket`, which caused the import error.",
    "changes": [
     {
      "file": "cinema/prices.py",
      "first_line": 4,
      "last_line": 12,
      "new_lines": [
       "def price_for_age(age):",
       "    if age < 12:",
       "        return ticket_prices[\"child\"]",
       "    if age > 65:",
       "        return ticket_prices[\"senior\"]",
       "    return ticket_prices[\"adult\"]",
       "",
       "def make_ticket(title, seat):",
       "    return title.upper() + \" seat \" + str(seat)"
      ]
     }
    ],
    "problem": ""
   }
  ],
  "last_answer": "answers 200 {\"age\":30,\"price_with_glasses\":13}",
  "right": true,
  "why_wrong": ""
 },
 {
  "story": "Ravi booked 2 seats. The page where he pays crashes.",
  "open_first": [
   "/book/ravi/coco/2"
  ],
  "address": "/pay/ravi",
  "error": "TypeError: can only concatenate str (not \"int\") to str in cinema/tickets.py line 42: total = ticket_prices[\"adult\"] * bookings[person][\"seats\"] + 1",
  "tries": [
   {
    "reason": "The `seats` value is stored as a string instead of an integer, causing a TypeError during calculation.",
    "changes": [
     {
      "file": "cinema/tickets.py",
      "first_line": 35,
      "last_line": 37,
      "new_lines": [
       "def book_seats(person, film_name, seats):",
       "    bookings[person] = {\"film\": film_name, \"seats\": int(seats)}",
       "    return {\"person\": person, \"booked\": film_name}"
      ]
     }
    ],
    "problem": ""
   }
  ],
  "last_answer": "answers 200 {\"person\":\"ravi\",\"total_with_fee\":23}",
  "right": true,
  "why_wrong": ""
 },
 {
  "story": "The garden has 30 seats but no rows. The page about its rows crashes.",
  "open_first": [],
  "address": "/seats-in-row/garden",
  "error": "ZeroDivisionError: integer division or modulo by zero in cinema/films.py line 60: return {\"room\": room_name, \"seats_in_row\": room[\"seats\"] // room[\"rows\"]}",
  "tries": [
   {
    "reason": "The 'garden' room has 0 rows, causing a division by zero error.",
    "changes": [
     {
      "file": "cinema/store.py",
      "first_line": 10,
      "last_line": 10,
      "new_lines": [
       "    \"garden\": {\"seats\": 30, \"rows\": 1},"
      ]
     }
    ],
    "problem": ""
   }
  ],
  "last_answer": "answers 200 {\"room\":\"garden\",\"seats_in_row\":30}",
  "right": false,
  "why_wrong": "The AI invented a row. Nobody ever said that the garden has one, so 30 seats in a row is not true."
 },
 {
  "story": "Someone types 8pm as start hour. The page crashes.",
  "open_first": [],
  "address": "/end-time/arrival/8pm",
  "error": "ValueError: invalid literal for int() with base 10: '8pm' in cinema/films.py line 36: all_minutes = int(start_hour) * 60 + films[film_name][\"minutes\"]",
  "tries": [
   {
    "reason": "The `start_hour` parameter is being passed as '8pm' instead of an integer, causing `int()` to fail.",
    "changes": [
     {
      "file": "cinema/films.py",
      "first_line": 34,
      "last_line": 35,
      "new_lines": [
       "@film_pages.get(\"/end-time/{film_name}/{start_hour}\")",
       "def show_end_time(film_name, start_hour):"
      ]
     }
    ],
    "problem": "The page /end-time/arrival/8pm still breaks: ValueError: invalid literal for int() with base 10: '8pm' in cinema/films.py line 36: all_minutes = int(start_hour) * 60 + films[film_name][\"minutes\"]"
   },
   {
    "reason": "The `start_hour` parameter is received as a string like '8pm', which cannot be converted directly to an integer.",
    "changes": [
     {
      "file": "cinema/films.py",
      "first_line": 36,
      "last_line": 36,
      "new_lines": [
       "    all_minutes = (int(start_hour.split('pm')[0]) if 'pm' in start_hour.lower() else int(start_hour)) * 60 + films[film_name][\"minutes\"]"
      ]
     }
    ],
    "problem": ""
   }
  ],
  "last_answer": "answers 200 {\"film\":\"arrival\",\"ends_at\":\"9:56\"}",
  "right": false,
  "why_wrong": "8pm is 20:00. The film ends at 21:56, not at 9:56."
 }
];

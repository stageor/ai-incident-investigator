const demo = {
 "code": [
  "import os",
  "import urllib.request",
  "from datetime import datetime",
  "",
  "from fastapi import FastAPI",
  "",
  "from recorder import watch_app",
  "",
  "library_app = FastAPI()",
  "watch_app(library_app)",
  "",
  "books = {",
  "    \"dune\": {\"title\": \"Dune\", \"pages\": 412, \"copies\": 2},",
  "    \"emma\": {\"title\": \"Emma\", \"pages\": 474, \"copies\": 1},",
  "    \"ulysses\": {\"title\": \"Ulysses\", \"pages\": 730},",
  "}",
  "members = [",
  "    {\"name\": \"asha\", \"joined\": 2021},",
  "    {\"name\": \"liam\", \"joined\": 2024},",
  "]",
  "shelves = [\"history\", \"science\", \"poems\"]",
  "loans = {}",
  "waiting_days = []",
  "next_event_date = \"2027-02-30\"",
  "max = 3",
  "",
  "",
  "@library_app.get(\"/book/{book_id}\")",
  "def show_book(book_id):",
  "    book = books[book_id]",
  "    return {\"title\": book[\"title\"], \"pages\": book[\"pages\"]}",
  "",
  "",
  "@library_app.get(\"/copies/{book_id}\")",
  "def show_copies(book_id):",
  "    book = books[book_id]",
  "    copies = book[\"copies\"]",
  "    return {\"title\": book[\"title\"], \"copies\": copies}",
  "",
  "",
  "@library_app.get(\"/shelf/{shelf_number}\")",
  "def show_shelf(shelf_number):",
  "    shelf = shelves[int(shelf_number)]",
  "    return {\"shelf\": shelf}",
  "",
  "",
  "@library_app.get(\"/borrow/{member_name}/{book_id}/{days}\")",
  "def borrow_book(member_name, book_id, days):",
  "    if len(loans) >= max:",
  "        return {\"message\": \"too many loans today\"}",
  "    loans[member_name] = {\"book\": book_id, \"days\": days}",
  "    return {\"member\": member_name, \"borrowed\": book_id}",
  "",
  "",
  "@library_app.get(\"/days-left/{member_name}\")",
  "def show_days_left(member_name):",
  "    loan = loans[member_name]",
  "    days_left = loan[\"days\"] - 1",
  "    return {\"member\": member_name, \"days_left\": days_left}",
  "",
  "",
  "@library_app.get(\"/register/{full_name}\")",
  "def register_member(full_name):",
  "    first_name, last_name = full_name.split(\"-\")",
  "    members.append({\"name\": first_name, \"joined\": 2026})",
  "    return {\"registered\": first_name, \"family_name\": last_name}",
  "",
  "",
  "def find_member(member_name):",
  "    for member in members:",
  "        if member[\"name\"] == member_name:",
  "            return member[\"name\"]",
  "    return {\"name\": member_name, \"joined\": 0}",
  "",
  "",
  "@library_app.get(\"/member/{member_name}\")",
  "def show_member(member_name):",
  "    member = find_member(member_name)",
  "    return {\"member\": member_name, \"joined\": member[\"joined\"]}",
  "",
  "",
  "@library_app.get(\"/reading-plan/{book_id}\")",
  "def show_reading_plan(book_id):",
  "    pages = books[book_id][\"pages\"]",
  "    plan = {}",
  "    for weeks in range(0, 4):",
  "        plan[weeks] = pages / weeks",
  "    return {\"pages_each_week\": plan}",
  "",
  "",
  "@library_app.get(\"/longest-book\")",
  "def show_longest_book():",
  "    page_counts = []",
  "    for book_id in books:",
  "        page_counts.append(books[book_id][\"pages\"])",
  "    longest = max(page_counts)",
  "    return {\"longest_book_pages\": longest}",
  "",
  "",
  "@library_app.get(\"/shortest-wait\")",
  "def show_shortest_wait():",
  "    shortest = min(waiting_days)",
  "    return {\"shortest_wait\": shortest}",
  "",
  "",
  "@library_app.get(\"/next-event\")",
  "def show_next_event():",
  "    event_day = datetime.strptime(next_event_date, \"%Y-%m-%d\")",
  "    return {\"next_event\": event_day.strftime(\"%d %B %Y\")}",
  "",
  "",
  "@library_app.get(\"/contact\")",
  "def show_contact():",
  "    contact_address = os.environ[\"LIBRARY_CONTACT\"]",
  "    return {\"contact\": contact_address}",
  "",
  "",
  "@library_app.get(\"/reviews/{book_id}\")",
  "def show_reviews(book_id):",
  "    review_page = urllib.request.urlopen(\"http://127.0.0.1:9/reviews/\" + book_id)",
  "    return {\"reviews\": review_page.read().decode()}"
 ],
 "breaks": [
  {
   "story": "Asha borrowed a book. The page with her days left crashes.",
   "address": "/days-left/asha",
   "open_first": [
    "/borrow/asha/dune/14"
   ],
   "error": "TypeError: unsupported operand type(s) for -: 'str' and 'int'",
   "values": [
    "in show_days_left: member_name = 'asha' (str)",
    "in show_days_left: loan = {'book': 'dune', 'days': '14'} (dict)"
   ],
   "broken_line": 58,
   "right_lines": [
    48,
    51
   ],
   "guilty_line": 51,
   "wrong_value": "'days' is a string ('14') instead of an integer in the loans dictionary",
   "reason": "The app tried to subtract 1 from a string",
   "fix": "loans[member_name] = {\"book\": book_id, \"days\": int(days)}",
   "fix_check": "works",
   "seconds": 11
  },
  {
   "story": "The longest book page crashes.",
   "address": "/longest-book",
   "open_first": [],
   "error": "TypeError: 'int' object is not callable",
   "values": [
    "in show_longest_book: page_counts = [412, 474, 730] (list)",
    "in show_longest_book: book_id = 'ulysses' (str)"
   ],
   "broken_line": 96,
   "right_lines": [
    25
   ],
   "guilty_line": 25,
   "wrong_value": "The variable `max` is an integer (3) instead of the built-in `max()` function.",
   "reason": "The code overwrote the built-in `max` function with an integer on line 25.",
   "fix": "max_loans = 3",
   "fix_check": "page works, but another page breaks",
   "seconds": 9
  },
  {
   "story": "Liam is a member, but his page crashes.",
   "address": "/member/liam",
   "open_first": [],
   "error": "TypeError: string indices must be integers, not 'str'",
   "values": [
    "in show_member: member_name = 'liam' (str)",
    "in show_member: member = 'liam' (str)"
   ],
   "broken_line": 79,
   "right_lines": [
    72
   ],
   "guilty_line": 72,
   "wrong_value": "`member` is the string 'liam' instead of a dictionary",
   "reason": "`find_member` returns a string instead of a dictionary",
   "fix": "return member",
   "fix_check": "works",
   "seconds": 7
  },
  {
   "story": "Someone looks for Hamlet, and the page crashes.",
   "address": "/book/hamlet",
   "open_first": [],
   "error": "KeyError: 'hamlet'",
   "values": [
    "in show_book: book_id = 'hamlet' (str)"
   ],
   "broken_line": 30,
   "right_lines": [
    30
   ],
   "guilty_line": 30,
   "wrong_value": "'hamlet' was passed as the book_id",
   "reason": "The book 'hamlet' does not exist in the books dictionary",
   "fix": "book = books.get(book_id)",
   "fix_check": "page still breaks",
   "seconds": 9
  },
  {
   "story": "The copies page works for Dune, but crashes for Ulysses.",
   "address": "/copies/ulysses",
   "open_first": [],
   "error": "KeyError: 'copies'",
   "values": [
    "in show_copies: book_id = 'ulysses' (str)",
    "in show_copies: book = {'title': 'Ulysses', 'pages': 730} (dict)"
   ],
   "broken_line": 37,
   "right_lines": [
    15
   ],
   "guilty_line": 15,
   "wrong_value": "The \"ulysses\" entry in the books dictionary is missing the \"copies\" key.",
   "reason": "The code tries to access a key that does not exist for that specific book.",
   "fix": "\"ulysses\": {\"title\": \"Ulysses\", \"pages\": 730, \"copies\": 1},",
   "fix_check": "works",
   "seconds": 10
  },
  {
   "story": "The reading plan for Dune crashes.",
   "address": "/reading-plan/dune",
   "open_first": [],
   "error": "ZeroDivisionError: division by zero",
   "values": [
    "in show_reading_plan: book_id = 'dune' (str)",
    "in show_reading_plan: pages = 412 (int)",
    "in show_reading_plan: plan = {} (dict)",
    "in show_reading_plan: weeks = 0 (int)"
   ],
   "broken_line": 87,
   "right_lines": [
    86
   ],
   "guilty_line": 86,
   "wrong_value": "weeks = 0 from the range(0, 4) in line 86",
   "reason": "Dividing by zero is mathematically undefined and causes a crash",
   "fix": "for weeks in range(1, 5):",
   "fix_check": "works",
   "seconds": 8
  },
  {
   "story": "A new member called Prince cannot register.",
   "address": "/register/prince",
   "open_first": [],
   "error": "ValueError: not enough values to unpack (expected 2, got 1)",
   "values": [
    "in register_member: full_name = 'prince' (str)"
   ],
   "broken_line": 64,
   "right_lines": [
    64
   ],
   "guilty_line": 64,
   "wrong_value": "full_name is 'prince' instead of 'first-last'",
   "reason": "The input string lacks a hyphen to split into two names",
   "fix": "first_name, last_name = full_name.split(\"-\") if \"-\" in full_name else (full_name, \"\")",
   "fix_check": "works",
   "seconds": 12
  },
  {
   "story": "The next event page crashes.",
   "address": "/next-event",
   "open_first": [],
   "error": "ValueError: day 30 must be in range 1..28 for month 2 in year 2027",
   "values": [],
   "broken_line": 108,
   "right_lines": [
    24
   ],
   "guilty_line": 24,
   "wrong_value": "\"2027-02-30\" is an invalid date in line 24",
   "reason": "February never has 30 days, causing a ValueError during parsing",
   "fix": "next_event_date = \"2027-02-28\"",
   "fix_check": "works",
   "seconds": 9
  },
  {
   "story": "Someone opens shelf 9, and the page crashes.",
   "address": "/shelf/9",
   "open_first": [],
   "error": "IndexError: list index out of range",
   "values": [
    "in show_shelf: shelf_number = '9' (str)"
   ],
   "broken_line": 43,
   "right_lines": [
    43
   ],
   "guilty_line": 43,
   "wrong_value": "shelf_number = '9' from the URL",
   "reason": "The list shelves only has 3 items (indices 0-2)",
   "fix": "shelf = shelves[int(shelf_number)] if int(shelf_number) < len(shelves) else \"Invalid shelf\"",
   "fix_check": "works",
   "seconds": 9
  },
  {
   "story": "The shortest wait page crashes.",
   "address": "/shortest-wait",
   "open_first": [],
   "error": "ValueError: min() iterable argument is empty",
   "values": [],
   "broken_line": 102,
   "right_lines": [
    102
   ],
   "guilty_line": 102,
   "wrong_value": "`waiting_days` is an empty list",
   "reason": "`min()` cannot be called on an empty list",
   "fix": "shortest = min(waiting_days) if waiting_days else 0",
   "fix_check": "works",
   "seconds": 6
  },
  {
   "story": "The contact page crashes.",
   "address": "/contact",
   "open_first": [],
   "error": "KeyError: 'LIBRARY_CONTACT'",
   "values": [],
   "broken_line": 114,
   "right_lines": [
    114
   ],
   "guilty_line": 114,
   "wrong_value": "The environment variable 'LIBRARY_CONTACT' is missing.",
   "reason": "The code tries to access a key that does not exist in the system environment.",
   "fix": "contact_address = os.environ.get(\"LIBRARY_CONTACT\", \"No contact info available\")",
   "fix_check": "works",
   "seconds": 8
  },
  {
   "story": "The reviews for Dune do not load.",
   "address": "/reviews/dune",
   "open_first": [],
   "error": "urllib.error.URLError: <urlopen error [Errno 61] Connection refused>",
   "values": [
    "in show_reviews: book_id = 'dune' (str)"
   ],
   "broken_line": 120,
   "right_lines": [
    120
   ],
   "guilty_line": 120,
   "wrong_value": "The port 9 in the URL is incorrect",
   "reason": "The app is trying to connect to a service on a port that is not running or available",
   "fix": "review_page = urllib.request.urlopen(\"http://127.0.0.1:8000/reviews/\" + book_id)",
   "fix_check": "page still breaks",
   "seconds": 11
  }
 ]
};

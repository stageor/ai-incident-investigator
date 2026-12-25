from fastapi.testclient import TestClient

from shortener_app.main import app

# opens pages like normal user, stops at first page that breaks
browser = TestClient(app, raise_server_exceptions=False, follow_redirects=False)


def check(page_name, answer):
    print("  ", page_name, "->", answer.status_code)
    if answer.status_code == 500:
        raise SystemExit
    return answer


check("welcome page", browser.get("/"))
answer = check("make short link", browser.post("/url", json={"target_url": "https://www.ul.ie/library"}))

if answer.status_code == 200:
    short_link = str(answer.json()["url"]).split("/")[-1]
    secret_key = str(answer.json()["admin_url"]).split("/")[-1]
    check("open short link", browser.get("/" + short_link))
    check("see clicks", browser.get("/admin/" + secret_key))
    check("delete link", browser.delete("/admin/" + secret_key))
    check("open deleted link", browser.get("/" + short_link))

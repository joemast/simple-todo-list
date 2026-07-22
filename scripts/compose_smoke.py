import json
from http.cookiejar import CookieJar
from urllib.request import HTTPCookieProcessor, Request, build_opener


def request_json(opener, url, data=None):
    request = Request(url, data=data, headers={"Content-Type": "application/json"})
    with opener.open(request, timeout=5) as response:
        return response.status, json.loads(response.read())


def main():
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    base_url = "http://127.0.0.1:5000/api/todos"
    status, created = request_json(
        opener,
        base_url,
        json.dumps({"title": "Compose smoke task"}).encode(),
    )
    assert status == 201
    status, listed = request_json(opener, base_url)
    assert status == 200
    assert listed["todos"] == [created["todo"]]


if __name__ == "__main__":
    main()
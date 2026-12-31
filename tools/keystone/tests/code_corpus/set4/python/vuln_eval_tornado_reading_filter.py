import json

import tornado.web

READINGS = [
    {"id": 1, "celsius": 21.5, "room": "lab-a", "door_open": False},
    {"id": 2, "celsius": 34.0, "room": "cold-store", "door_open": True},
]


class ReadingFilterHandler(tornado.web.RequestHandler):
    def post(self):
        where = self.get_body_argument("where", "True")
        matched = []
        for row in READINGS:
            if eval(where, {"__builtins__": {}}, {"row": row}):
                matched.append(row)
        self.set_header("Content-Type", "application/json")
        self.write(json.dumps(matched))


def make_app():
    return tornado.web.Application([(r"/readings/filter", ReadingFilterHandler)])

from html import escape

from flask import Flask, make_response, request

from .catalog import find_matches

app = Flask(__name__)


def render_heading(term, count):
    heading = "<h2>Results for " + escape(term) + "</h2>"
    return "<html><body>" + heading + "<p>" + str(int(count)) + " found</p></body></html>"


@app.route("/search")
def search():
    term = request.args.get("q", "")
    count = len(find_matches(term))
    response = make_response(render_heading(term, count))
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    return response

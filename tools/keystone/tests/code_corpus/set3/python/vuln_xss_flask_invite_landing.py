from flask import Flask, make_response, request

app = Flask(__name__)

PAGE = """<!doctype html>
<html>
  <head><title>You're invited</title></head>
  <body>
    <h1>%(inviter)s invited you to join the %(team)s workspace</h1>
    <a class="btn" href="/signup?code=%(code)s">Accept invitation</a>
  </body>
</html>"""


@app.route("/invite")
def invite_landing():
    inviter = request.args.get("from", "A teammate")
    team = request.args.get("team", "your")
    code = request.args.get("code", "")
    html = PAGE % {"inviter": inviter, "team": team, "code": code}
    resp = make_response(html)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    return resp

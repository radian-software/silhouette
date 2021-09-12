import os

import flask
import flask_talisman
import github

app = flask.Flask(__name__, template_folder=os.path.abspath("templates"))

if app.config["ENV"] != "development":
    flask_talisman.Talisman(app, content_security_policy=None)


@app.route("/")
def index():
    return "Hello, world!"

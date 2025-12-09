import subprocess
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
import secrets

HOST = "0.0.0.0"
PORT = 8009
AUTH_TOKEN = "WASDH23478yR83H4F923SDFMIOJF342D"
PIN_CODE = "1234"

app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates",
    static_url_path="/static",
)
app.secret_key = secrets.token_hex(32)


def set_volume(level: int) -> int:
    level = max(0, min(100, int(level)))
    script = f"set volume output volume {level}"
    subprocess.run(["osascript", "-e", script])
    return level


def get_volume() -> int:
    script = "output volume of (get volume settings)"
    out = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return int(out.stdout.strip())


def set_muted(muted: bool):
    script = f"set volume with{'out' if not muted else ''} output muted"
    subprocess.run(["osascript", "-e", script])


def is_muted() -> bool:
    script = "output muted of (get volume settings)"
    out = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return out.stdout.strip().lower() == "true"


def check_auth(req) -> bool:
    if AUTH_TOKEN is None:
        return True
    token = req.args.get("token") or req.headers.get("X-Auth-Token")
    return token == AUTH_TOKEN


@app.route("/")
def index():
    if not session.get("authenticated"):
        return redirect(url_for("login"))
    return render_template("index.html", auth_token=AUTH_TOKEN)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        pin = request.form.get("pin")
        if pin == PIN_CODE:
            session["authenticated"] = True
            return redirect(url_for("index"))
        return render_template("login.html", error="Invalid PIN")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("authenticated", None)
    return redirect(url_for("login"))


@app.route("/state")
def state():
    if not session.get("authenticated"):
        return jsonify({"error": "unauthorized"}), 401
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    return jsonify({"volume": get_volume(), "muted": is_muted()})


@app.route("/volume", methods=["POST"])
def volume():
    if not session.get("authenticated"):
        return jsonify({"error": "unauthorized"}), 401
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    level = request.args.get("level")
    if level is None:
        return jsonify({"error": "missing 'level'"}), 400
    return jsonify({"volume": set_volume(int(level))})


@app.route("/mute", methods=["POST"])
def mute():
    if not session.get("authenticated"):
        return jsonify({"error": "unauthorized"}), 401
    if not check_auth(request):
        return jsonify({"error": "unauthorized"}), 401
    muted = request.args.get("muted", "").lower() in ["true", "1", "yes"]
    set_muted(muted)
    return jsonify({"muted": muted, "volume": get_volume()})


if __name__ == "__main__":
    print(f"Server running at http://{HOST}:{PORT}")
    if AUTH_TOKEN:
        print(f"Auth token: {AUTH_TOKEN}")
    app.run(host=HOST, port=PORT, debug=False)

#!/usr/bin/env python3
import edding, flask, flask_caching, flask_limiter, flask_limiter.util as util, logging, logli, markupsafe, pathlib, re, yaml
from werkzeug.middleware.proxy_fix import ProxyFix

app = flask.Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)  # kamal-proxy is the one hop: rate limit per visitor, not per proxy
logli.setup("zeig")
cache = flask_caching.Cache(app, config={"CACHE_TYPE": "SimpleCache"})
limiter = flask_limiter.Limiter(key_func=util.get_remote_address, app=app, storage_uri="memory://")
here = pathlib.Path(app.root_path)
cfg = yaml.safe_load((here / "zeig.yaml").read_text())
icon = markupsafe.Markup(re.sub(r"</?svg[^>]*>", "", (here / "zeig.svg").read_text()))
BOTS = re.compile(cfg["bots"], re.I)
BROWSERS = {"edge": "edg", "firefox": "firefox|fxios", "chrome": "chrome|crios|chromium", "safari": "safari"}
HINT = "Sec-CH-UA-Platform-Version"  # only chromium tells the os version, and only when asked
OPEN = ("/up", "/robots.txt", "/favicon.svg", "/zeig.svg")
app.jinja_env.globals.update(ed=edding.ed, rect=edding.rect, circ=edding.circ)
logging.info("boot")


def detect(ua, hint=""):
    """user agent (+ version hint) -> (desk, browser), None where unknown"""
    u, v = ua.lower(), int((re.findall(r"\d+", hint) or [0])[0])
    desk = None
    if re.search("iphone|ipad|ipod", u): desk = "iphone"
    elif "android" in u: desk = "android"
    elif "windows" in u: desk = "win10" if 0 < v < 13 or "windows nt 6" in u else "win11"
    elif "mac os x" in u: desk = "mac15" if 0 < v < 26 else "mac26"
    elif "linux" in u and "cros" not in u: desk = next((d for d in ("ubuntu", "mint", "zorin") if d in u), "ubuntu")
    return desk, next((b for b, rx in BROWSERS.items() if re.search(rx, u)), None)


@app.before_request
def gate():
    ua = flask.request.user_agent.string
    if flask.request.path not in OPEN and (not ua or BOTS.search(ua)):
        logging.warning("bot %s", ua or "-")
        flask.abort(403)


@cache.memoize()
def page(key, browser):
    desk = cfg["desks"].get(key)
    return flask.render_template("index.html", cfg=cfg, key=key, desk=desk, browser=browser or "chrome",
                                 dl=cfg["downloads"][desk["dl"]] if desk else None, icon=icon)


@app.route("/")
@limiter.limit("70/minute, 1000/hour")
def index():
    r = flask.request
    desk, browser = detect(r.user_agent.string, r.headers.get(HINT, ""))
    desk = r.args.get("os") if r.args.get("os") in cfg["desks"] else desk
    if desk and browser:
        logging.info("%s/%s", desk, browser)
    else:
        logging.critical("unknown client %s", r.user_agent.string)
    resp = flask.make_response(page(desk, browser))
    resp.headers.update({"Accept-CH": HINT, "Critical-CH": HINT, "Vary": "User-Agent, " + HINT})
    return resp


@app.route("/robots.txt")
def robots():
    return "User-agent: *\nDisallow: /\n", 200, {"Content-Type": "text/plain"}


@app.route("/favicon.svg")
@app.route("/zeig.svg")
def favicon():
    return flask.send_from_directory(app.root_path, "zeig.svg")


@app.route("/up")
def up():
    return "OK", 200


if __name__ == "__main__":
    app.run(port=8080, debug=True)

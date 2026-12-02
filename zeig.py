#!/usr/bin/env python3
import edding, flask, flask_caching, flask_limiter, flask_limiter.util as util, logging, logli, markupsafe, pathlib, re, urllib.request, yaml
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
NOTICE = 25  # between info and warning, logli knows it
logging.addLevelName(NOTICE, "NOTICE")
loc = sum(len(f.read_text().splitlines()) for g in ("*.py", "*.yaml", "templates/*", "static/*.css") for f in here.glob(g))  # the page brags with its own size
DAYS = ["mo", "di", "mi", "do", "fr", "sa", "so"]


def hours():
    """'Mo–Fr 08:00–12:00 & 14:00–18:00' from problem.li -> days '12345', spans '8.0-12.0,14.0-18.0'. unreachable: always awake"""
    if h := cache.get("hours"): return h
    h = {"note": "", "days": "", "spans": ""}
    try:
        note = yaml.safe_load(urllib.request.urlopen(cfg["hours"], timeout=3).read())["hours"]
        a, b = re.match(r"(\w\w)(?:\s*[–-]\s*(\w\w))?", note.lower()).groups()
        days = "".join(str(i + 1) for i in range(DAYS.index(a), DAYS.index(b or a) + 1))
        spans = ",".join("%s-%s" % (int(p) + int(q) / 60, int(r) + int(t) / 60) for p, q, r, t in re.findall(r"(\d+):(\d\d)\s*[–-]\s*(\d+):(\d\d)", note))
        h = {"note": note, "days": days, "spans": spans}
    except Exception as e:
        logging.warning("hours: %r", e)
    cache.set("hours", h, 3600 if h["days"] else 300)
    return h


app.jinja_env.globals.update(ed=edding.ed, rect=edding.rect, circ=edding.circ, loc=loc, hours=hours)
logging.info("boot")


def detect(ua, hint=""):
    """user agent (+ version hint) -> (desk, browser, os version), None or "" where unknown"""
    u, n = ua.lower(), [int(x) for x in re.findall(r"\d+", hint)] + [0, 0]
    desk, ver = None, ""
    if m := re.search(r"(?:iphone|ipad|ipod).*? os (\d+)_(\d+)", u): desk, ver = "iphone", "%s.%s" % m.groups()
    elif "android" in u: desk, ver = "android", str(n[0] or "")
    elif "windows" in u:
        desk = "win7" if "windows nt 6.1" in u else "win10" if 0 < n[0] < 13 or "windows nt 6" in u else "win11"
        ver = desk[3:] if n[0] or desk == "win7" else ""  # firefox can't tell 10 from 11: draw 11, claim nothing
    elif "mac os x" in u: desk, ver = "mac%d" % (max(n[0], 11) if 0 < n[0] < 16 else 26), "%d.%d" % tuple(n[:2]) if n[0] else ""
    elif "linux" in u and "cros" not in u: desk = next((d for d in ("ubuntu", "mint", "zorin") if d in u), "ubuntu")
    return desk, next((b for b, rx in BROWSERS.items() if re.search(rx, u)), None), ver


@app.before_request
def gate():
    ua = flask.request.user_agent.string
    if flask.request.path not in OPEN and (not ua or BOTS.search(ua)):
        logging.log(NOTICE, "bot %s", ua or "-")
        flask.abort(403)


@cache.memoize()
def page(key, browser, diagnose):
    desk = cfg["desks"].get(key)
    return flask.render_template("index.html", cfg=cfg, key=key, desk=desk, browser=browser or "chrome", diagnose=diagnose,
                                 dl=cfg["downloads"][desk["dl"]] if desk else None, icon=icon)


@app.route("/")
@limiter.limit("70/minute, 1000/hour")
def index():
    r = flask.request
    ua, lang, pick = r.user_agent.string, r.headers.get("Accept-Language", ""), r.args.get("os")
    desk, browser, ver = detect(ua, r.headers.get(HINT, ""))
    if desk and browser:
        logging.info("%s/%s", desk, browser)
    else:
        logging.critical("unknown client %s", ua)
    if not lang.lower().startswith("de"):
        logging.warning("language %s: %s/%s", lang or "-", desk, browser)
    if pick in cfg["desks"] and pick != desk:
        logging.warning("wrong guess %s, picked %s: %s", desk, pick, ua)
        desk, ver = pick, None  # what they picked is no diagnosis: name it, claim no version
    d = cfg["desks"].get(desk, {})
    os = d.get("name") if ver is None else " ".join(filter(None, [cfg["downloads"][d["dl"]].get("os", d["name"]), ver])) if d else ""
    resp = flask.make_response(page(desk, browser, ", ".join(filter(None, [os, cfg["names"].get(browser)]))))
    resp.headers.update({"Accept-CH": HINT, "Critical-CH": HINT, "Vary": "User-Agent, " + HINT})
    return resp


@app.errorhandler(404)
@cache.cached(key_prefix="sunk")  # drawn once: a 404 has no rate limit
def sunk(e):
    return flask.render_template("sunk.html"), 404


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

"""draw like an edding: path data in, wobbly path data out. baked here, so every browser shows the same line."""
import math, re

SIZE = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "Q": 4}


def _bezier(p, t):
    while len(p) > 1:
        p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(p, p[1:])]
    return p[0]


def _flatten(d):
    """M L H V C Q Z, absolute or relative -> list of polylines"""
    out, cur, start = [], (0, 0), (0, 0)
    for cmd, args in re.findall(r"([MLHVCQZmlhvcqz])([^MLHVCQZmlhvcqz]*)", d):
        n, rel, c = [float(x) for x in re.findall(r"-?\d*\.?\d+", args)], cmd.islower(), cmd.upper()
        ox, oy = cur if rel else (0, 0)
        if c == "Z":
            out[-1].append(start)
            cur = start
        for i in range(0, len(n), SIZE.get(c, 1)):
            a = n[i:i + SIZE[c]]
            if rel: ox, oy = cur
            if c == "H": p = [(a[0] + ox, cur[1])]
            elif c == "V": p = [(cur[0], a[0] + oy)]
            else: p = [(a[j] + ox, a[j + 1] + oy) for j in range(0, len(a), 2)]
            if c == "M" and i == 0:
                out.append([p[0]])
                start = p[0]
            else:
                ctrl = [cur] + p
                steps = max(2 if len(p) == 1 else 6, int(sum(math.dist(a, b) for a, b in zip(ctrl, ctrl[1:])) / 4))
                out[-1] += [_bezier(ctrl, s / steps) for s in range(1, steps + 1)]
            cur = p[-1]
    return out


def ed(*ds, amp=1.3):
    """the same hand everywhere: every point is pushed by where it sits, so corners still meet"""
    def w(x, y):
        return (x + amp * (math.sin(.045 * x + .083 * y + 1) + .5 * math.sin(.19 * y - .11 * x)),
                y + amp * (math.sin(.071 * x - .052 * y + 4) + .5 * math.sin(.17 * x + .13 * y)))
    return "".join("M" + "L".join("%.1f %.1f" % w(*p) for p in poly) for poly in _flatten(" ".join(ds)))


def rect(x, y, w, h, r=0):
    return (f"M{x + r} {y}h{w - 2 * r}q{r} 0 {r} {r}v{h - 2 * r}q0 {r} {-r} {r}h{2 * r - w}"
            f"q{-r} 0 {-r} {-r}v{2 * r - h}q0 {-r} {r} {-r}z")


def circ(x, y, r):
    k = r * .5523
    return (f"M{x - r} {y}c0 {-k} {r - k} {-r} {r} {-r}c{k} 0 {r} {r - k} {r} {r}"
            f"c0 {k} {k - r} {r} {-r} {r}c{-k} 0 {-r} {k - r} {-r} {-r}z")

"""Line icons for the paper's figures, drawn as vector paths (no icon font is embedded).

The icons are Lucide's (https://lucide.dev, lucide-static 1.92.0): their SVG elements are copied below unchanged,
on Lucide's 24-unit grid, and drawn with Lucide's stroke (2 units, round caps and joins). Lucide is under the ISC
license, which asks that this notice go with copies:

    ISC License. Copyright (c) 2026 Lucide Icons and Contributors.
    Permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby
    granted, provided that the above copyright notice and this permission notice appear in all copies.
    THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE INCLUDING
    ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL,
    DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
    WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE
    USE OR PERFORMANCE OF THIS SOFTWARE.

Usage: draw(ax, "banknote", cx, cy, size, color) on axes whose x and y units are equal (inches, in the figures).
"""
from __future__ import annotations

import math
import re

from matplotlib.patches import PathPatch
from matplotlib.path import Path

# name -> the icon's SVG elements: (tag, path data) or (tag, attributes)
ICONS = {
    "banknote": [("rect", dict(x=2, y=6, width=20, height=12, rx=2)), ("circle", dict(cx=12, cy=12, r=2)),
                 ("path", "M6 12h.01M18 12h.01")],
    "chart-candlestick": [("path", "M9 5v4"), ("rect", dict(x=7, y=9, width=4, height=6, rx=1)), ("path", "M9 15v2"),
                          ("path", "M17 3v2"), ("rect", dict(x=15, y=5, width=4, height=8, rx=1)),
                          ("path", "M17 13v3"), ("path", "M3 3v16a2 2 0 0 0 2 2h16")],
    "chart-line": [("path", "M3 3v16a2 2 0 0 0 2 2h16"), ("path", "m19 9-5 5-4-4-3 3")],
    "trending-up": [("path", "M16 7h6v6"), ("path", "m22 7-8.5 8.5-5-5L2 17")],
    "copy": [("rect", dict(x=8, y=8, width=14, height=14, rx=2)),
             ("path", "M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2")],
    "circle-slash": [("circle", dict(cx=12, cy=12, r=10)), ("line", dict(x1=9, y1=15, x2=15, y2=9))],
    "ban": [("circle", dict(cx=12, cy=12, r=10)), ("path", "M4.929 4.929 19.07 19.071")],
    "scroll-text": [("path", "M15 12h-5"), ("path", "M15 8h-5"), ("path", "M19 17V5a2 2 0 0 0-2-2H4"),
                    ("path", "M8 21h12a2 2 0 0 0 2-2v-1a1 1 0 0 0-1-1H11a1 1 0 0 0-1 1v1a2 2 0 1 1-4 0V5a2 2 0 1 "
                             "0-4 0v2a1 1 0 0 0 1 1h3")],
    "message-square-text": [("path", "M22 17a2 2 0 0 1-2 2H6.828a2 2 0 0 0-1.414.586l-2.202 2.202A.71.71 0 0 1 2 "
                                     "21.286V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2z"),
                            ("path", "M7 11h10"), ("path", "M7 15h6"), ("path", "M7 7h8")],
    "message-square-off": [("path", "M19 19H6.828a2 2 0 0 0-1.414.586l-2.202 2.202A.7.7 0 0 1 2 21.286V5a2 2 0 0 1 "
                                    "1.184-1.826"),
                           ("path", "m2 2 20 20"), ("path", "M8.656 3H20a2 2 0 0 1 2 2v11.344")],
    "calendar-sync": [("path", "M11 10v4h4"), ("path", "m11 14 1.535-1.605a5 5 0 0 1 8 1.5"), ("path", "M16 2v3"),
                      ("path", "m21 18-1.535 1.605a5 5 0 0 1-8-1.5"), ("path", "M21 22v-4h-4"),
                      ("path", "M21 8.517V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h3.517"),
                      ("path", "M3 9h4"), ("path", "M8 2v3")],
    "calendar-days": [("path", "M8 2v3"), ("path", "M16 2v3"), ("rect", dict(x=3, y=3, width=18, height=18, rx=2)),
                      ("path", "M3 9h18"), ("path", "M8 13h.01"), ("path", "M12 13h.01"), ("path", "M16 13h.01"),
                      ("path", "M8 17h.01"), ("path", "M12 17h.01"), ("path", "M16 17h.01")],
    "repeat": [("path", "m17 2 4 4-4 4"), ("path", "M3 11v-1a4 4 0 0 1 4-4h14"), ("path", "m7 22-4-4 4-4"),
               ("path", "M21 13v1a4 4 0 0 1-4 4H3")],
    "target": [("circle", dict(cx=12, cy=12, r=10)), ("circle", dict(cx=12, cy=12, r=6)),
               ("circle", dict(cx=12, cy=12, r=2))],
    "crosshair": [("circle", dict(cx=12, cy=12, r=10)), ("line", dict(x1=22, y1=12, x2=18, y2=12)),
                  ("line", dict(x1=6, y1=12, x2=2, y2=12)), ("line", dict(x1=12, y1=6, x2=12, y2=2)),
                  ("line", dict(x1=12, y1=22, x2=12, y2=18))],
    "scale": [("path", "M12 3v18"), ("path", "m19 8 3 8a5 5 0 0 1-6 0zV7"),
              ("path", "M3 7h1a17 17 0 0 0 8-2 17 17 0 0 0 8 2h1"), ("path", "m5 8 3 8a5 5 0 0 1-6 0zV7"),
              ("path", "M7 21h10")],
    "shield": [("path","M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 "
                        "4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z")],
    "rocket": [("path", "M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"),
               ("path", "M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09"),
               ("path", "M9 12a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.4 22.4 0 0 1-4 2z"),
               ("path", "M9 12H4s.55-3.03 2-4c1.62-1.08 5 .05 5 .05")],
    "flame": [("path", "M12 3q1 4 4 6.5t3 5.5a1 1 0 0 1-14 0 5 5 0 0 1 1-3 1 1 0 0 0 5 0c0-2-1.5-3-1.5-5q0-2 "
                       "2.5-4")],
    "zap": [("path", "M15.914 4a1.5 1.5 0 0 0-2.474-1.561l-9 9A1.5 1.5 0 0 0 5.5 14h4.002a.5.5 0 0 1 .471.666L8.086 "
                     "20a1.5 1.5 0 0 0 2.475 1.56l9-9A1.5 1.5 0 0 0 18.5 10h-3.997a.5.5 0 0 1-.472-.667z")],
    "coins": [("path", "M13.744 17.736a6 6 0 1 1-7.48-7.48"), ("path", "M15 6h1v4"),
              ("path", "m6.134 14.768.866-.5 2 3.464"), ("circle", dict(cx=16, cy=8, r=6))],
    "wallet": [("path", "M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2"
                        "a1 1 0 0 0-1-1"),
               ("path", "M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4")],
    # added for the overview diagram (17 December 2026), from the same release
    "lock": [("rect", dict(x=3, y=11, width=18, height=11, rx=2)), ("path", "M7 11V7a5 5 0 0 1 10 0v4")],
    "eye": [("path", "M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1"
                     "-19.876 0"),
            ("circle", dict(cx=12, cy=12, r=3))],
    "eye-off": [("path", "M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.8 10.8 0 0 1-1.444 2.49"),
                ("path", "M14.084 14.158a3 3 0 0 1-4.242-4.242"),
                ("path", "M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143"),
                ("path", "m2 2 20 20")],
    "cpu": [("path", "M12 20v2"), ("path", "M12 2v2"), ("path", "M17 20v2"), ("path", "M17 2v2"), ("path", "M2 12h2"),
            ("path", "M2 17h2"), ("path", "M2 7h2"), ("path", "M20 12h2"), ("path", "M20 17h2"), ("path", "M20 7h2"),
            ("path", "M7 20v2"), ("path", "M7 2v2"), ("rect", dict(x=4, y=4, width=16, height=16, rx=2)),
            ("rect", dict(x=8, y=8, width=8, height=8, rx=1))],
    "flask-conical": [("path", "M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08"
                               "A2 2 0 0 0 10 8V2"),
                      ("path", "M6.453 15h11.094"), ("path", "M8.5 2h7")],
    "file-text": [("path", "M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 "
                           "8v12a2 2 0 0 1-2 2z"),
                  ("path", "M14 2v5a1 1 0 0 0 1 1h5"), ("path", "M10 9H8"), ("path", "M16 13H8"), ("path", "M16 17H8")],
    "ruler": [("path", "M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6"
                       "a2.41 2.41 0 0 1 3.4 0Z"),
              ("path", "m14.5 12.5 2-2"), ("path", "m11.5 9.5 2-2"), ("path", "m8.5 6.5 2-2"),
              ("path", "m17.5 15.5 2-2")],
    "history": [("path", "M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"), ("path", "M3 3v5h5"),
                ("path", "M12 7v5l4 2")],
    "user-round": [("circle", dict(cx=12, cy=8, r=5)), ("path", "M20 21a8 8 0 0 0-16 0")],
    "list": [("path", "M3 5h.01"), ("path", "M3 12h.01"), ("path", "M3 19h.01"), ("path", "M8 5h13"),
             ("path", "M8 12h13"), ("path", "M8 19h13")],
    "chart-column": [("path", "M3 3v16a2 2 0 0 0 2 2h16"),
                     ("path", "M18 17V9"),
                     ("path", "M13 17V5"),
                     ("path", "M8 17v-3")],
    "newspaper": [("path", "M15 18h-5"),
                  ("path", "M18 14h-8"),
                  ("path", "M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-4 0v-9a2 2 0 0 1 2-2h2"),
                  ("rect", dict(x=10, y=6, width=8, height=4, rx=1))],
    "activity": [("path", "M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2")],
    "percent": [("line", dict(x1=19, y1=5, x2=5, y2=19)),
                ("circle", dict(cx=6.5, cy=6.5, r=2.5)),
                ("circle", dict(cx=17.5, cy=17.5, r=2.5))],
    "clipboard-list": [("rect", dict(x=8, y=2, width=8, height=4, rx=1)),
                       ("path", "M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"),
                       ("path", "M12 11h4"),
                       ("path", "M12 16h4"),
                       ("path", "M8 11h.01"),
                       ("path", "M8 16h.01")],
    "binoculars": [("path", "M10 10h4"),
                   ("path", "M19 7V4a1 1 0 0 0-1-1h-2a1 1 0 0 0-1 1v3"),
                   ("path", "M20 21a2 2 0 0 0 2-2v-3.851c0-1.39-2-2.962-2-4.829V8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v11a2 2 0 0 0 2 2z"),
                   ("path", "M22 16H2"),
                   ("path", "M4 21a2 2 0 0 1-2-2v-3.851c0-1.39 2-2.962 2-4.829V8a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v11a2 2 0 0 1-2 2z"),
                   ("path", "M9 7V4a1 1 0 0 0-1-1H6a1 1 0 0 0-1 1v3")],
    "route": [("path", "M9 5h8.5a1 1 0 0 1 0 7h-11a1 1 0 0 0 0 7H15"),
              ("circle", dict(cx=18, cy=19, r=3)),
              ("circle", dict(cx=6, cy=5, r=3))],
    "map-pin": [("path", "M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"),
                ("circle", dict(cx=12, cy=10, r=3))],
    "clock": [("circle", dict(cx=12, cy=12, r=10)),
              ("path", "M12 6v6l4 2")],
    "type": [("path", "M12 4v16"),
             ("path", "M4 7V5a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v2"),
             ("path", "M9 20h6")],
    "text-quote": [("path", "M17 5H3"),
                   ("path", "M21 12H8"),
                   ("path", "M21 19H8"),
                   ("path", "M3 12v7")],
    "move-horizontal": [("path", "m18 8 4 4-4 4"), ("path", "M2 12h20"), ("path", "m6 8-4 4 4 4")],
}

_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def _arc(p0, rx, ry, phi, large, sweep, p1):
    """An SVG elliptical arc from p0 to p1 as cubic Bezier segments (c1, c2, end), per the SVG spec's
    endpoint-to-center conversion."""
    (x1, y1), (x2, y2) = p0, p1
    if rx == 0 or ry == 0 or (x1, y1) == (x2, y2):
        return [] if (x1, y1) == (x2, y2) else [(p0, p1, p1)]
    rx, ry, phi = abs(rx), abs(ry), math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    xp, yp = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = xp ** 2 / rx ** 2 + yp ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * yp ** 2 - ry ** 2 * xp ** 2
    den = rx ** 2 * yp ** 2 + ry ** 2 * xp ** 2
    coef = (-1 if large == sweep else 1) * math.sqrt(max(0.0, num / den))
    cxp, cyp = coef * rx * yp / ry, -coef * ry * xp / rx
    cx, cy = cp * cxp - sp * cyp + (x1 + x2) / 2, sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (xp - cxp) / rx, (yp - cyp) / ry)
    dt = ang((xp - cxp) / rx, (yp - cyp) / ry, (-xp - cxp) / rx, (-yp - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    n = max(1, math.ceil(abs(dt) / (math.pi / 2) - 1e-9))
    d = dt / n
    k = 4 / 3 * math.tan(d / 4)

    def pt(ux, uy):   # a point of the unit circle -> the ellipse
        return (cx + rx * ux * cp - ry * uy * sp, cy + rx * ux * sp + ry * uy * cp)

    out = []
    for j in range(n):
        a0, a1 = t1 + j * d, t1 + (j + 1) * d
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        out.append((pt(c0 - k * s0, s0 + k * c0), pt(c1 + k * s1, s1 - k * c1), pt(c1, s1)))
    return out


def _path_data(d):
    """SVG path data -> (vertices, codes) in the icon's own coordinates (y down)."""
    toks = _TOKEN.findall(d)
    i, cmd = 0, None
    verts, codes = [], []
    cur = start = (0.0, 0.0)
    last_c = last_q = None   # the previous segment's second control point (cubic) or control point (quadratic)

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    def flag():
        nonlocal i
        t = toks[i]
        if len(t) > 1 and t[0] in "01":   # flags written together, as in "011"
            toks[i] = t[1:]
            return int(t[0])
        i += 1
        return int(float(t))

    def cubic(c1, c2, p):
        verts.extend([c1, c2, p])
        codes.extend([Path.CURVE4] * 3)

    closed = False   # a subpath was just closed: a drawing command that follows starts again from its start
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                verts.append(start)
                codes.append(Path.CLOSEPOLY)
                cur, last_c, last_q, closed = start, None, None, True
                continue
        rel, C = cmd.islower(), cmd.upper()
        if closed and C != "M":
            verts.append(cur)
            codes.append(Path.MOVETO)
        closed = False
        ox, oy = cur if rel else (0.0, 0.0)
        nc, nq = None, None
        if C == "M":
            cur = start = (num() + ox, num() + oy)
            verts.append(cur)
            codes.append(Path.MOVETO)
            cmd = "l" if rel else "L"
        elif C in "LHV":
            if C == "L":
                p = (num() + ox, num() + oy)
            elif C == "H":
                p = (num() + ox, cur[1])
            else:
                p = (cur[0], num() + oy)
            verts.append(p)
            codes.append(Path.LINETO)
            cur = p
        elif C in "CS":
            if C == "C":
                c1 = (num() + ox, num() + oy)
            else:
                c1 = (2 * cur[0] - last_c[0], 2 * cur[1] - last_c[1]) if last_c else cur
            c2 = (num() + ox, num() + oy)
            p = (num() + ox, num() + oy)
            cubic(c1, c2, p)
            cur, nc = p, c2
        elif C in "QT":
            if C == "Q":
                q = (num() + ox, num() + oy)
            else:
                q = (2 * cur[0] - last_q[0], 2 * cur[1] - last_q[1]) if last_q else cur
            p = (num() + ox, num() + oy)
            cubic((cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1])),
                  (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1])), p)
            cur, nq = p, q
        elif C == "A":
            rx, ry, phi = num(), num(), num()
            large, sweep = flag(), flag()
            p = (num() + ox, num() + oy)
            for c1, c2, e in _arc(cur, rx, ry, phi, large, sweep, p):
                cubic(c1, c2, e)
            cur = p
        else:
            raise ValueError(f"unsupported path command {cmd!r}")
        last_c, last_q = nc, nq
    return verts, codes


def _element(tag, a):
    if tag == "path":
        return _path_data(a)
    if tag == "circle":
        cx, cy, r = a["cx"], a["cy"], a["r"]
        return _path_data(f"M{cx - r} {cy}A{r} {r} 0 1 0 {cx + r} {cy}A{r} {r} 0 1 0 {cx - r} {cy}Z")
    if tag == "rect":
        x, y, w, h, r = a["x"], a["y"], a["width"], a["height"], a.get("rx", 0)
        if not r:
            return _path_data(f"M{x} {y}H{x + w}V{y + h}H{x}Z")
        return _path_data(f"M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}"
                          f"A{r} {r} 0 0 1 {x + w - r} {y + h}H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}"
                          f"V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z")
    if tag == "line":
        return _path_data(f"M{a['x1']} {a['y1']}L{a['x2']} {a['y2']}")
    raise ValueError(f"unsupported element {tag!r}")


def path(name: str, cx: float, cy: float, size: float) -> Path:
    """The icon as one matplotlib Path, centred at (cx, cy) and size units across (y up)."""
    verts, codes = [], []
    for tag, a in ICONS[name]:
        v, c = _element(tag, a)
        verts.extend(v)
        codes.extend(c)
    s = size / 24
    return Path([(cx + (x - 12) * s, cy - (y - 12) * s) for x, y in verts], codes)


def draw(ax, name: str, cx: float, cy: float, size: float, color: str, z: float = 6, weight: float = 2.0):
    """Stroke the icon on axes in inches; weight is the stroke on Lucide's 24-unit grid (2 is Lucide's own)."""
    lw = weight / 24 * size * 72   # points
    return ax.add_patch(PathPatch(path(name, cx, cy, size), fill=False, ec=color, lw=lw, capstyle="round",
                                  joinstyle="round", zorder=z))

"""A very small SVG canvas. Text is drawn as outlines from glyphs.json. Standard library only."""
import json
from html import escape
from pathlib import Path

GLYPHS = json.loads(Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))
BG, PANEL, INK, SOFT, DIM, HOT = "#141517", "#1E2023", "#F1F1EE", "#A9ABAF", "#3A3D42", "#FF5A1F"
CAP = 0.69  # cap height of the display face, in ems


def width(s, size, font="T", track=0):
    return sum(GLYPHS[font][c][0] for c in s) * size / 1000 + track * max(0, len(s) - 1)


def fit(s, w, font="D"):
    """The size at which s is w wide."""
    return w / width(s, 1, font)


class Canvas:
    def __init__(self, w, h, label, bg=BG):
        self.w, self.h, self.label, self.bg = w, h, label, bg
        self.used, self.body, self.css, self.defs = {}, [], [], []
        self.boxes = []  # (text, x0, y0, x1, y1), so a test can spot overlaps

    def add(self, svg):
        self.body.append(svg)

    def rect(self, x, y, w, h, fill, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>')

    def text(self, x, y, s, size, fill=INK, font="T", anchor="start", track=0, extra=""):
        w = width(s, size, font, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        drop = 0.2 if set(s) & set("gjpqy,@") else 0.03
        self.boxes.append((s, x, y - size * 0.74, x + w, y + size * drop))
        k, pen, uses = size / 1000, 0, []
        for c in s:
            adv, d = GLYPHS[font][c]
            if d:
                gid = f"{font}{ord(c):x}"
                self.used[gid] = d
                uses.append(f'<use href="#{gid}" x="{pen:.0f}"/>')
            pen += adv + track / k
        self.add(f'<g {extra}><g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.4f} {-k:.4f})">{"".join(uses)}</g></g>')
        return x + w

    def para(self, x, y, s, size, w, fill=SOFT, lead=1.32):
        line = ""
        for word in s.split():
            trial = f"{line} {word}".strip()
            if width(trial, size) > w:
                self.text(x, y, line, size, fill)
                line, y = word, y + size * lead
            else:
                line = trial
        self.text(x, y, line, size, fill)
        return y

    def clip_text(self, cid, x, y, s, size, font="D"):
        """A clipPath in the shape of s."""
        k, pen, paths = size / 1000, 0, []
        for c in s:
            adv, d = GLYPHS[font][c]
            paths.append(f'<path transform="translate({x + pen * k:.1f} {y:.1f}) scale({k:.4f} {-k:.4f})" d="{d}"/>')
            pen += adv
        self.boxes.append((s, x, y - size * 0.74, x + pen * k, y + size * 0.03))
        self.defs.append(f'<clipPath id="{cid}">{"".join(paths)}</clipPath>')

    def svg(self):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        # Every image is complete without its animation; reduced motion just turns it off.
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'role="img" aria-label="{escape(self.label, quote=True)}"><defs>{glyphs}{"".join(self.defs)}</defs><style>{css}</style>'
                f'<rect width="{self.w}" height="{self.h}" rx="10" fill="{self.bg}"/>{"".join(self.body)}</svg>\n')

    def problems(self, margin=24):
        out = []
        for i, (s, x0, y0, x1, y1) in enumerate(self.boxes):
            if x0 < margin or x1 > self.w - margin or y0 < 0 or y1 > self.h:
                out.append(f"outside: {s!r} {x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f}")
            for t, a0, b0, a1, b1 in self.boxes[i + 1:]:
                if x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1:
                    out.append(f"overlap: {s!r} / {t!r}")
        return out

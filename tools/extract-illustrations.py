"""Pull the brand's line-art illustrations out of the Visual Identity deck
as standalone SVGs.

They exist nowhere as standalone files -- they are vector drawings on page 7
of the deck -- so this clusters that page's paths into separate illustrations
and writes each cluster out as its own SVG. Vector rather than a rendered PNG
so they stay sharp, stay transparent, and keep the brand's own fills instead
of being keyed off a cream background.
"""
import os
import fitz

PDF = (r"C:\Users\pc\Downloads\Brand Assets-20261026T140214Z-1-001"
       r"\Brand Assets\Visual Identity\Daily Dose Revamp - Visual Identity.pdf")
OUT = r"E:\Code\Daily Dose Link Tree\assets\img\illus"
PAGE = 6          # 0-based: the "illustrations" spread
PAD = 6           # keep strokes off the viewBox edge

# cluster bbox -> file name, taken from the deck by eye
WANTED = {
    (986, 464): "croissant",
    (991, 696): "pancakes",
    (1566, 85): "cup-togo",
    (721, 837): "matcha-bowl",
    (589, 682): "matcha-whisk",
    (1343, 332): "cutlery",
    (100, 634): "jug",
    (1509, 414): "hand-mug",
    (122, 183): "espresso",
}


def clusters(page):
    drs = [d for d in page.get_drawings() if d["rect"].width < 1900]
    boxes = [fitz.Rect(d["rect"]) for d in drs]
    parent = list(range(len(boxes)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i in range(len(boxes)):
        grown = fitz.Rect(boxes[i]) + (-14, -14, 14, 14)
        for j in range(i + 1, len(boxes)):
            if grown.intersects(boxes[j]):
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[rb] = ra

    groups = {}
    for i in range(len(boxes)):
        groups.setdefault(find(i), []).append(i)

    out = []
    for idxs in groups.values():
        r = fitz.Rect(boxes[idxs[0]])
        for k in idxs[1:]:
            r |= boxes[k]
        out.append((r, [drs[k] for k in idxs]))
    return out


def hex_of(c):
    return "#%02x%02x%02x" % tuple(round(v * 255) for v in c)


def path_d(dr):
    d, cur = [], None
    for it in dr["items"]:
        kind = it[0]
        if kind == "l":
            p1, p2 = it[1], it[2]
            if cur is None or abs(cur.x - p1.x) > 1e-6 or abs(cur.y - p1.y) > 1e-6:
                d.append(f"M{p1.x:.2f} {p1.y:.2f}")
            d.append(f"L{p2.x:.2f} {p2.y:.2f}")
            cur = p2
        elif kind == "c":
            p1, p2, p3, p4 = it[1], it[2], it[3], it[4]
            if cur is None or abs(cur.x - p1.x) > 1e-6 or abs(cur.y - p1.y) > 1e-6:
                d.append(f"M{p1.x:.2f} {p1.y:.2f}")
            d.append(f"C{p2.x:.2f} {p2.y:.2f} {p3.x:.2f} {p3.y:.2f} {p4.x:.2f} {p4.y:.2f}")
            cur = p4
        elif kind == "re":
            r = it[1]
            d.append(f"M{r.x0:.2f} {r.y0:.2f}H{r.x1:.2f}V{r.y1:.2f}H{r.x0:.2f}Z")
            cur = None
        elif kind == "qu":
            q = it[1]
            d.append(f"M{q.ul.x:.2f} {q.ul.y:.2f}L{q.ur.x:.2f} {q.ur.y:.2f}"
                     f"L{q.lr.x:.2f} {q.lr.y:.2f}L{q.ll.x:.2f} {q.ll.y:.2f}Z")
            cur = None
    if dr.get("closePath"):
        d.append("Z")
    return "".join(d)


def to_svg(rect, drs, title):
    x, y = rect.x0 - PAD, rect.y0 - PAD
    w, h = rect.width + PAD * 2, rect.height + PAD * 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" '
        f'fill="none" role="img" aria-label="{title}">'
    ]
    for dr in drs:
        attrs = []
        fill = dr.get("fill")
        attrs.append(f'fill="{hex_of(fill)}"' if fill and dr["type"] in ("f", "fs")
                     else 'fill="none"')
        if dr.get("even_odd"):
            attrs.append('fill-rule="evenodd"')
        stroke = dr.get("color")
        if stroke and dr["type"] in ("s", "fs"):
            attrs.append(f'stroke="{hex_of(stroke)}"')
            attrs.append(f'stroke-width="{dr.get("width") or 1:.2f}"')
            attrs.append('stroke-linecap="round" stroke-linejoin="round"')
        parts.append(f'<path {" ".join(attrs)} d="{path_d(dr)}"/>')
    parts.append("</svg>")
    return "".join(parts)


# Some clusters pick up a neighbouring script label, which sits in the same
# patch of page but is lettering rather than illustration. Keep only the ink
# the drawing itself is in.
# jug: drops a neighbouring script label.
# cutlery: drops the small blue speck beside it, the one cold note in
# an otherwise warm set.
KEEP_FILL = {"jug": {"#540804"}, "cutlery": {"#540804"}}

# The espresso cluster also swallows the "everyday rituals" script that sits
# beside it, which is the same terracotta as the machine's body, so it has to
# go by position rather than by colour.
DROP_BOX = {"espresso": fitz.Rect(500, 300, 820, 440)}

# The one cold note in an otherwise warm set: a small blue speck drawn
# beside some of the pieces. Dropped wherever it would show.
DROP_FILL = {"hand-mug": {"#abcadd"}}

# The art is drawn in a near-black maroon, which disappears against the
# forest green the site uses for dark mode (1.0:1 against it). Each
# illustration is therefore also written out with that ink swapped for
# cream; the blue and pink fills read on either ground and stay as they are.
DARK_INK = {"#540804": "#fff6cf"}


def main():
    os.makedirs(OUT, exist_ok=True)
    page = fitz.open(PDF)[PAGE]
    written = 0
    for rect, drs in clusters(page):
        key = (round(rect.x0), round(rect.y0))
        name = WANTED.get(key)
        if not name:
            continue
        keep = KEEP_FILL.get(name)
        drop = DROP_BOX.get(name)
        if keep:
            drs = [d for d in drs if d.get("fill") and hex_of(d["fill"]) in keep]
        if drop:
            drs = [d for d in drs if not drop.contains(d["rect"])]
        dropfill = DROP_FILL.get(name)
        if dropfill:
            drs = [d for d in drs
                   if not (d.get("fill") and hex_of(d["fill"]) in dropfill)]
        if keep or drop or dropfill:
            rect = fitz.Rect(drs[0]["rect"])
            for d in drs[1:]:
                rect |= d["rect"]
        svg = to_svg(rect, drs, name.replace("-", " "))
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        dark = svg
        for a, b in DARK_INK.items():
            dark = dark.replace(a, b)
        with open(os.path.join(OUT, name + "-dark.svg"), "w", encoding="utf-8") as f:
            f.write(dark)
        print(f"{name:14} {rect.width:6.0f}x{rect.height:<6.0f} {len(svg)//1024:3} KB  {len(drs)} paths")
        written += 1
    print("wrote", written, "of", len(WANTED))


main()

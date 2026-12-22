"""Draws the profile banner: a breadth-first search finds its way around the name.

python3 banner.py <output folder>
"""
import sys
from collections import deque

FONT = {  # 5 x 7 pixels
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "I": "111 010 010 010 010 010 111",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    " ": "0 0 0 0 0 0 0",
}
CELL, ROWS = 16, 15
TOP, LEFT = 4, 5

# Walls above or below a letter, by its place in the name, make the route weave.
ABOVE, BELOW = {1: 2, 4: 2, 7: 2}, {2: 0, 5: 0, 9: 4}

walls, extra, x = set(), set(), LEFT
for place, letter in enumerate("TANISH SEN"):
    rows = FONT[letter].split()
    walls |= {(x + c, TOP + r) for r, row in enumerate(rows) for c, bit in enumerate(row) if bit == "1"}
    if place in ABOVE:
        extra |= {(x + ABOVE[place], r) for r in range(TOP)}
    if place in BELOW:
        extra |= {(x + BELOW[place], r) for r in range(TOP + 7, ROWS)}
    x += len(rows[0]) + 1
COLS = x - 1 + LEFT
start, goal = (2, ROWS - 3), (COLS - 3, 2)

came_from, distance, queue = {start: None}, {start: 0}, deque([start])
while queue:
    cell = queue.popleft()
    if cell == goal:
        break
    for dx, dy in [(1, 0), (0, -1), (0, 1), (-1, 0)]:
        near = (cell[0] + dx, cell[1] + dy)
        if 0 <= near[0] < COLS and 0 <= near[1] < ROWS and near not in walls | extra and near not in came_from:
            came_from[near], distance[near] = cell, distance[cell] + 1
            queue.append(near)

route, cell = [], goal
while cell:
    route.append(cell)
    cell = came_from[cell]
route.reverse()

rings = {}
for cell, d in distance.items():
    if cell not in (start, goal):
        rings.setdefault(d, []).append(cell)


def squares(cells, gap):
    size = CELL - gap
    return "".join(f"M{c * CELL + gap / 2:g} {r * CELL + gap / 2:g}h{size}v{size}h-{size}z" for c, r in sorted(cells))


THEMES = {
    "dark": dict(page="#0d1117", extra="#3d444d", wall="#f0f6fc", seen="#12283f", route="#f2cc60", start="#3fb950", goal="#f85149"),
    "light": dict(page="#ffffff", extra="#afb8c1", wall="#1f2328", seen="#dcebfb", route="#d4a106", start="#1a7f37", goal="#cf222e"),
}
W, H = COLS * CELL, ROWS * CELL
SEARCH = 2.6  # seconds
last = max(rings)
points = " ".join(f"{(c + 0.5) * CELL:g},{(r + 0.5) * CELL:g}" for c, r in route)
length = (len(route) - 1) * CELL

for name, t in THEMES.items():
    seen = "".join(
        f'<path class="s" style="animation-delay:{0.3 + SEARCH * d / last:.2f}s" d="{squares(cells, 2)}"/>'
        for d, cells in sorted(rings.items())
    )
    dot = lambda cell, colour: (
        f'<circle cx="{(cell[0] + 0.5) * CELL:g}" cy="{(cell[1] + 0.5) * CELL:g}" r="{CELL * 0.42:g}" fill="{colour}"/>'
    )
    open(f"{sys.argv[1]}/banner-{name}.svg", "w").write(
        f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">Tanish Sen: a path search finds its way around the letters of the name</title>
<style>
.s{{fill:{t["seen"]};animation:seen .4s ease-out both}}
.r{{fill:none;stroke:{t["route"]};stroke-width:{CELL * 0.36:g};stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:{length};animation:route 1.2s {SEARCH + 0.5:g}s ease-in-out both}}
@keyframes seen{{from{{opacity:0}}}}
@keyframes route{{from{{stroke-dashoffset:{length};opacity:0}}1%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.s,.r{{animation:none}}}}
</style>
<rect width="{W}" height="{H}" rx="12" fill="{t["page"]}"/>
{seen}
<path fill="{t["extra"]}" d="{squares(extra, 1)}"/>
<path fill="{t["wall"]}" d="{squares(walls, 1)}"/>
<polyline class="r" points="{points}"/>
{dot(start, t["start"])}{dot(goal, t["goal"])}
</svg>
'''
    )
print(COLS, ROWS, W, H, "route", len(route), "rings", len(rings))

"""Hex board geometry: pointy-top hexes in rows of 3,4,5,4,3."""
import math, random

class Board:
    def __init__(s, cx, cy, R, seed=7):
        s.cx, s.cy, s.R = cx, cy, R
        w = math.sqrt(3) * R
        s.hex = []  # centres, row by row
        for row, n in enumerate((3, 4, 5, 4, 3)):
            for i in range(n): s.hex.append((cx + (i - (n - 1) / 2) * w, cy + (row - 2) * 1.5 * R))
        s.verts, s.edges, s.hv = [], {}, []
        for h, (x, y) in enumerate(s.hex):
            ids = []
            for k in range(6):
                a = math.radians(60 * k - 90); p = (x + R * math.cos(a), y + R * math.sin(a))
                for i, q in enumerate(s.verts):
                    if math.dist(p, q) < R * .2: ids.append(i); break
                else: s.verts.append(p); ids.append(len(s.verts) - 1)
            s.hv.append(ids)
            for k in range(6):
                e = tuple(sorted((ids[k], ids[(k + 1) % 6]))); s.edges.setdefault(e, []).append(h)
        s.adj = {i: [] for i in range(len(s.verts))}
        for a, b in s.edges: s.adj[a].append(b); s.adj[b].append(a)
        rnd = random.Random(seed)
        kinds = ["lumber"] * 4 + ["wool"] * 4 + ["grain"] * 4 + ["brick"] * 3 + ["ore"] * 3 + ["desert"]
        nums = [2, 3, 3, 4, 4, 5, 5, 6, 6, 8, 8, 9, 9, 10, 10, 11, 11, 12]
        while True:
            rnd.shuffle(kinds); rnd.shuffle(nums)
            it = iter(nums); s.num = [None if k == "desert" else next(it) for k in kinds]
            hot = [i for i, n in enumerate(s.num) if n in (6, 8)]
            if all(math.dist(s.hex[i], s.hex[j]) > w * 1.1 for i in hot for j in hot if i < j) and kinds.index("desert") in (4, 5, 9, 13, 14): break
        s.kind = kinds
        coast = [e for e, hs in s.edges.items() if len(hs) == 1]
        coast.sort(key=lambda e: math.atan2((s.verts[e[0]][1] + s.verts[e[1]][1]) / 2 - cy, (s.verts[e[0]][0] + s.verts[e[1]][0]) / 2 - cx))
        types = ["any", "grain", "ore", "any", "wool", "any", "any", "brick", "lumber"]
        s.harbors = [(coast[int(i * len(coast) / 9)], types[i]) for i in range(9)]

    def mid(s, e): return ((s.verts[e[0]][0] + s.verts[e[1]][0]) / 2, (s.verts[e[0]][1] + s.verts[e[1]][1]) / 2)
    def harbor_pos(s, e):
        x, y = s.mid(e); d = math.dist((x, y), (s.cx, s.cy)); k = (d + s.R * .62) / d
        return (s.cx + (x - s.cx) * k, s.cy + (y - s.cy) * k)
    def apart(s, v, taken): return all(v != t and v not in s.adj[t] for t in taken)
    def land(s, v): return [h for h in range(19) if v in s.hv[h]]

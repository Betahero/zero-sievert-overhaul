"""Turns a plan (one character per 16 pixel tile) into the game's own bunker tiles and into wall rectangles."""
class Plan:
    def __init__(s, text):
        s.t = text; s.W, s.H = len(text[0]), len(text)
        assert all(len(r) == s.W for r in text)
    def solid(s, x, y): return not (0 <= x < s.W and 0 <= y < s.H) or s.t[y][x] == '#'
    # The game draws a wall one tile higher than it stands and shows its front on the last two tiles.
    def top(s, x, y): return s.solid(x, y+1) and s.solid(x, y+2)
    def face(s, x, y): return s.solid(x, y) and not s.top(x, y)
    def top_tile(s, x, y):
        top = s.top
        if not top(x, y): return 0
        l, r = not top(x-1, y), not top(x+1, y)
        if not top(x, y+1): return 1879 if l else 1881 if r else 1880
        if not top(x, y-1): return 992 if l else 994 if r else 993
        if l: return 1024
        if r: return 1026
        for dx, dy, t in ((1,1,1152), (-1,1,1153), (1,-1,1184), (-1,-1,1185)):
            if not top(x+dx, y+dy): return t
        return 0
    def face_tile(s, x, y):
        if not s.face(x, y): return 0
        low = 32 if s.face(x, y-1) else 0
        ends = [not (s.top(x+d, y) or s.face(x+d, y)) for d in (-1, 1)]
        return low + (1911 if ends[0] else 1913 if ends[1] else 1912)
    def floor_tile(s, x, y): return 0 if s.solid(x, y) else 842
    def walls(s):
        left, out = {(x, y) for y in range(s.H) for x in range(s.W) if s.solid(x, y)}, []
        while left:
            x, y = min(left, key=lambda c: (c[1], c[0])); x2 = x; y2 = y+1
            while (x2, y) in left: x2 += 1
            while all((i, y2) in left for i in range(x, x2)): y2 += 1
            left -= {(i, j) for i in range(x, x2) for j in range(y, y2)}
            out.append([x, y, x2, y2])
        return out
    def find(s, c): return [[x, y] for y in range(s.H) for x in range(s.W) if s.t[y][x] == c]
    def too_thin(s):
        """Walls under four tiles tall would show floor through their top."""
        bad = []
        for x in range(s.W):
            y = 0
            while y < s.H:
                n = y
                while n < s.H and s.solid(x, n): n += 1
                if 0 < y and n < s.H and 0 < n-y < 4: bad.append((x, y, n-y))
                y = n+1
        return bad

"""Living letterpress tree. All visible marks are printable ASCII.

The mature drawing is a fixed score of pen strokes. Each stroke starts when
the parent stroke reaches its joint, so seeking and rendering out of order
produce the same tree as a straight-through performance.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, exp, hypot, pi, sin
from random import Random


# The first three inks model the lit face, heartwood and shadow in a cut block.
WOOD = ('#F5D3A1', '#D0A578', '#987B64')
LEAVES = ('#A4C4A3', '#D4DDB0', '#82AA97', '#BDCF9F', '#A6C8AA', '#E6D7AF')
FLOWERS = ('#FFF2D1', '#FFD394', '#F4AC95', '#FFE3B6')
DISTANT = ('#567776', '#678C83', '#729688', '#809F8D')
TAU = 2 * pi


@dataclass(frozen=True)
class Shoot:
    start: tuple
    control_a: tuple
    control_b: tuple
    tip: tuple
    birth: float
    duration: float
    width: float

    def point(self, u):
        v = 1 - u
        a, b, c, d = v**3, 3*v*v*u, 3*v*u*u, u**3
        return (a*self.start[0] + b*self.control_a[0] + c*self.control_b[0] + d*self.tip[0],
                a*self.start[1] + b*self.control_a[1] + c*self.control_b[1] + d*self.tip[1])

    def when(self, u):
        return self.birth + self.duration*u


@dataclass(frozen=True)
class Mark:
    x: int
    y: int
    birth: float
    char: str
    ink: str


@dataclass(frozen=True)
class Leaf:
    x: int
    y: int
    birth: float
    char: str
    ink: str
    flower: bool
    phase: float


def _pen(dx, dy):
    if abs(dy) < 0.28 * abs(dx):
        return '_'
    if abs(dx) < 0.31 * abs(dy):
        return '|'
    return '\\' if dx * dy > 0 else '/'


@lru_cache(maxsize=1)
def _shoots():
    trunk = Shoot((44, 66), (47, 59), (40, 55), (44, 44), .025, .27, 5.2)
    axes = [trunk]

    def limb(parent, u, bend_a, bend_b, tip, duration, width):
        branch = Shoot(parent.point(u), bend_a, bend_b, tip, parent.when(u), duration, width)
        axes.append(branch)
        return branch

    # Draw the load-bearing boughs by hand. A low, embracing left arm and a
    # taller fork on the right leave windows of sky between the two crowns.
    leader = limb(trunk, 1, (43, 37), (54, 33), (51, 22), .25, 2.7)
    left_low = limb(trunk, .53, (37, 51), (25, 56), (18, 46), .22, 2.1)
    left = limb(trunk, .83, (40, 40), (27, 46), (22, 35), .24, 2.5)
    left_top = limb(leader, .28, (38, 34), (35, 32), (29, 24), .20, 2.0)
    right = limb(trunk, .68, (52, 48), (63, 49), (69, 37), .25, 2.5)
    right_top = limb(leader, .51, (57, 31), (68, 33), (70, 24), .18, 1.9)
    apex = limb(leader, .86, (48, 23), (50, 19), (46, 16), .12, 1.35)

    # Terminal sprays point in different directions to give the crown a
    # scalloped, wind-worked profile. Each is tied to one of the seven arms.
    sprays = [
        (left_low, .55, (29, 51), (23, 48), (22, 44)),
        (left_low, .80, (20, 49), (16, 50), (13, 47)),
        (left_low, 1, (15, 46), (11, 44), (10, 41)),
        (left_low, 1, (17, 43), (19, 40), (16, 38)),
        (left, .44, (34, 41), (32, 39), (33, 34)),
        (left, .70, (29, 39), (23, 39), (21, 36)),
        (left, .90, (22, 35), (18, 37), (16, 32)),
        (left, 1, (22, 31), (19, 32), (18, 28)),
        (left, 1, (25, 33), (26, 30), (24, 27)),
        (left_top, .42, (37, 32), (37, 29), (36, 26)),
        (left_top, .77, (32, 25), (30, 24), (31, 21)),
        (left_top, 1, (26, 24), (24, 23), (23, 21)),
        (left_top, .91, (28, 22), (28, 20), (26, 19)),
        (leader, .56, (45, 29), (42, 29), (40, 22)),
        (leader, .90, (54, 24), (59, 23), (60, 19)),
        (leader, 1, (53, 20), (55, 19), (55, 16)),
        (apex, .60, (48, 19), (46, 19), (44, 17)),
        (apex, 1, (47, 16), (45, 15), (46, 14)),
        (right, .53, (62, 44), (64, 40), (61, 37)),
        (right, .71, (66, 44), (74, 45), (76, 39)),
        (right, .93, (69, 39), (76, 39), (78, 34)),
        (right, 1, (69, 34), (72, 34), (72, 31)),
        (right_top, .55, (63, 28), (61, 26), (63, 23)),
        (right_top, .85, (68, 26), (74, 29), (76, 27)),
        (right_top, 1, (69, 23), (70, 22), (68, 20)),
    ]
    terminals = []
    for parent, u, a, b, tip in sprays:
        terminals.append(limb(parent, u, a, b, tip, .10, 1.05))
    return tuple(axes), tuple(terminals)


def _woodmarks():
    marks = []
    axes, terminals = _shoots()
    for branch in axes:
        last = branch.start
        steps = max(5, int(sum(hypot(b[0]-a[0], b[1]-a[1]) for a, b in
                               zip((branch.start, branch.control_a, branch.control_b),
                                   (branch.control_a, branch.control_b, branch.tip))) * 2))
        visited = set()
        for i in range(steps+1):
            u = i / steps
            x, y = branch.point(u)
            dx, dy = x-last[0], y-last[1]
            last = x, y
            if i == 0:
                continue
            pos = round(x), round(y)
            if pos in visited:
                continue
            visited.add(pos)
            char = _pen(dx, dy)
            w = branch.width * (1 - .68*u)
            if w > 1.5:
                # Build two edges across the local normal. In the trunk the
                # intermittent third cut suggests bark and leaves negative space.
                length = max(.001, hypot(dx, dy))
                nx, ny = -dy/length, dx/length
                for side, ink in ((-.36, WOOD[0]), (.36, WOOD[2])):
                    marks.append(Mark(round(x+side*w*nx), round(y+side*w*ny),
                                      branch.when(u), char, ink))
                if w > 2.0 and (w > 3.1 or pos[1] % 4 < 2):
                    # The # and Y give the central stem enough ink to survive
                    # a phone thumbnail without filling its lighter cut edges.
                    bark = ("Y", "|", "#", "|", ":")[pos[1] % 5]
                    marks.append(Mark(*pos, branch.when(u), bark, WOOD[1]))
            else:
                marks.append(Mark(*pos, branch.when(u), char,
                                  WOOD[1] if branch.width > 1.3 else '#A99777'))
    return marks, axes, terminals


def _leaves(axes, terminals):
    rng = Random(16413)
    leaves = []
    occupied = set()

    def leaf(x, y, birth, flower=False):
        cell = round(x), round(y)
        if not 6 <= cell[0] <= 82 or not 12 <= cell[1] <= 55 or cell in occupied:
            return
        occupied.add(cell)
        leaves.append(Leaf(*cell, birth, rng.choice("o**&+@" if flower else "'vvoY&;o:"),
                           rng.choice(FLOWERS if flower else LEAVES), flower,
                           rng.uniform(0, TAU)))

    anchors = []
    # The buds emerge directly from each spray. A short basal pair gives way
    # to a larger fan high in the crown. The paired comma strokes resemble a
    # pressed fern even before the blossoms arrive.
    for j, twig in enumerate(terminals):
        x0, y0 = twig.point(.38)
        x1, y1 = twig.tip
        angle = (j % 3 - 1) * .18 + .46
        direction = 1 if x1 > x0 else -1
        for k, u in enumerate((.22, .53, .78, 1.0)):
            x, y = twig.point(u)
            radius = (2.5, 3.4, 3.8, 4.6)[k] * rng.uniform(.83, 1.18)
            wing = direction if k % 2 else -direction
            for n in range(1, round(radius)+1):
                a = n/radius
                px = x + wing*n
                py = y - angle*n - sin(a*pi)*.8
                leaf(px, py, twig.when(u) + .024 + .035*a)
                if n % 2:
                    leaf(px-wing*.32, py-1.05, twig.when(u) + .045 + .034*a)
            anchors.append((x + wing*radius, y - angle*radius, twig.when(u)+.06))
        # Tiny V-shaped leaf scars fill the outline less uniformly than a mask.
        for _ in range(7):
            u = rng.uniform(.16, 1)
            x, y = twig.point(u)
            leaf(x+rng.gauss(0, 2.3), y-abs(rng.gauss(1, 1.7)), twig.when(u)+.059)
    for bough in axes[1:8]:
        for u in (.42, .68, .81):
            x, y = bough.point(u)
            for d in (-1, 1):
                leaf(x+d, y-1, bough.when(u)+.09)
                leaf(x+2*d, y-2, bough.when(u)+.10)
    # Blossoms sit at the edges of the green sprays, in groups with space
    # between them. Their reveal travels from the left canopy to the right.
    rng.shuffle(anchors)
    for i, (x, y, ready) in enumerate(anchors):
        wave = .48 + .19*(x-6)/76 + rng.uniform(0, .10)
        birth = max(ready+.025, wave)
        if i % 4 == 0:
            birth = .85 + .065*(50-min(50, y))/38
        leaf(x, y-1, birth, True)
        if i % 5 == 0:
            for dx, dy in ((-1, 0), (1, 0), (0, -2)):
                leaf(x+dx, y+dy, birth+.032, True)
    return leaves


@lru_cache(maxsize=1)
def _score():
    wood, axes, terminals = _woodmarks()
    leaves = _leaves(axes, terminals)
    return wood, leaves


def _roots(grid, t, p):
    # Give each root its own rhythm and length. Thin horizontal striations
    # connect the base to the soil without imposing a rectangular baseline.
    for sign, span, drop, delay in ((-1, 16, 3.8, .12), (1, 15, 3.0, .15),
                                    (-1, 9, 5.8, .20), (1, 7, 5.2, .18)):
        for i in range(1, span+1):
            u = i/span
            if p < delay + .20*u:
                continue
            y = 65.4 + drop*sin(u*pi*.5) + .42*sin(u*7 + drop)
            c = '.' if u > .78 else ('~' if i % 5 == 1 else '_')
            grid.put(44+sign*i, y, c, WOOD[2] if u > .40 else WOOD[1])
    if p < .14:
        drift = sin(t*2.8)
        grid.put(44, 65, '*' if drift > 0 else '+', FLOWERS[0])
        if drift > .18:
            grid.put(42, 65, '.', '#9A8D72')
            grid.put(46, 65, '.', '#9A8D72')


def _satellite(grid, p, x0, y0, scale, mirror):
    # Draw distant trees as an airy miniature woodcut. Deduplicate colliding
    # characters before rendering so the miniature doesn't turn into a blob.
    if p <= 0:
        return
    for x, y, birth, char, ink in _miniature(x0, y0, scale, mirror):
        if birth <= p:
            grid.put(x, y, char, ink)


@lru_cache(maxsize=2)
def _miniature(x0, y0, scale, mirror):
    wood, leaves = _score()
    cells = {}
    for mark in wood:
        x = x0+(mark.x-44)*scale*mirror
        y = y0+(mark.y-66)*scale
        char = mark.char.translate(str.maketrans('/\\', '\\/')) if mirror < 0 else mark.char
        cells[round(x), round(y)] = (mark.birth, char, DISTANT[0])
    for i, bud in enumerate(leaves):
        if i % 5:
            continue
        x = round(x0+(bud.x-44)*scale*mirror)
        y = round(y0+(bud.y-66)*scale)
        if (x, y) not in cells:
            cells[x, y] = (bud.birth, "'" if i % 3 else '.', DISTANT[1+i % 3])
    return tuple((x, y, birth, char, ink) for (x, y), (birth, char, ink) in cells.items())


@lru_cache(maxsize=1)
def _trunk_centers():
    trunk = _shoots()[0][0]
    return {round(trunk.point(u/170)[1]): trunk.point(u/170)[0]
            for u in range(171)}


def _sprout(grid, p):
    if not .023 < p < .245:
        return
    # The young tree first unfurls a pair of heart-shaped seed leaves. As
    # the first bough grows, they fold shut and yield to the mature shoots.
    extent = min(1, (p-.023)/.065, (.245-p)/.057)
    seedling = _shoots()[0][0]
    cx, cy = seedling.point(min(1, max(0, (p-seedling.birth)/seedling.duration)))
    for side, scale in ((-1, 1.15), (1, .83)):
        length = extent * scale
        if length < .12:
            continue
        for i, char in enumerate(('/', "'", '_', "'")):
            u = (i+1)/4
            dx = 4.5*u*length
            dy = (2.60*sin(u*pi*.78)+.65*u)*length
            ink = LEAVES[1] if side < 0 else LEAVES[3]
            grid.put(cx+side*dx, cy-dy, char if side > 0 or char != '/' else chr(92), ink)
            if extent > .48 and .3 < u < .85:
                grid.put(cx+side*dx, cy-dy+.83*extent, ',', LEAVES[2])


# Letterpress blossoms have a shadow-facing side and a sun-facing side.
# Their varying silhouettes keep the outer sprays from forming a polka-dot grid.
_SMALL_BLOOMS = (
    ((0,-1,'O',0), (-1,0,'&',1), (0,0,'@',2), (1,0,'O',0),
     (-1,1,'o',1), (0,1,'*',3), (1,-1,"'",3)),
    ((-1,-1,'o',3), (0,-1,'&',1), (-1,0,'O',0), (0,0,'@',2),
     (1,0,'&',3), (1,1,'o',1), (0,1,'+',0)),
    ((0,-1,'*',3), (1,-1,'o',1), (-1,0,'O',0), (0,0,'@',2),
     (1,0,'O',0), (0,1,'&',1)),
)
_PETALS = (
    ('#FFF1D0', '#E8A38F', '#FAD17D', '#FFD9B6'),
    ('#F7C0A3', '#DC947A', '#FFF0A9', '#FFD9BB'),
    ('#FFDC95', '#D99B68', '#FFF1C9', '#F8C68B'),
)
# The coordinates follow the endpoints of the hand-drawn twigs. Neighboring
# centers form small constellations of two or three; wide gaps expose the wood.
_BLOOM_CENTERS = (
    (13,43,.443), (17,39,.503), (10,42,.682),
    (22,32,.547), (20,29,.686), (25,28,.737),
    (28,24,.587), (25,21,.705), (33,23,.772),
    (36,31,.625), (40,23,.741),
    (48,19,.643), (54,17,.686), (58,20,.746), (56,23,.815),
    (63,26,.662), (69,23,.724), (72,26,.802),
    (71,34,.690), (77,34,.764), (75,39,.842),
    (20,45,.786), (31,37,.842), (42,26,.864), (61,38,.871),
)
# One five-petalled flower at the very top is large enough to read in a reel
# thumbnail. Its calyx sits on the apex of the original branch.
_CROWN_BLOOM = (
    ('  oOo  ', .925), (' oO@Oo ', .921), ('&O*#*O&', .918),
    (' o@O@o ', .914), ('  o&o  ', .911),
)


def _blooms(grid, sways, t, p):
    for i, (cx, cy, opening) in enumerate(_BLOOM_CENTERS):
        if p < opening:
            continue
        age = p-opening
        palette = _PETALS[(i//3+i)%3]
        if age < .016:
            grid.put(cx+sways[cy], cy, 'o', palette[1])
            continue
        guide = _SMALL_BLOOMS[i%3]
        for j, (dx, dy, char, ink) in enumerate(guide):
            if age < .018 + j*.0027:
                continue
            grid.put(cx+dx+sways[cy+dy], cy+dy, char, palette[ink])
        # A bright stamen travels slowly across the groups in the closing line.
        glint = .890 + .029*(1-cy/53)
        if abs(p-glint) < .012 and sin(i*.93+t*.65) > -.3:
            grid.put(cx+sways[cy], cy, '#', '#FFFAE2')

    if p < .886:
        return
    x, y = 46, 13
    grid.put(x+sways[y], y, '@', '#FFD79A')
    for row, (chars, reveal) in enumerate(_CROWN_BLOOM):
        if p < reveal:
            continue
        for col, char in enumerate(chars):
            if char != ' ':
                tint = {'o':'#F3B59C', 'O':'#FFF1CB', '@':'#FFD08E',
                        '*':'#FFD39E', '#':'#FFFBDF', '&':'#EAAB8B'}[char]
                grid.put(x+col-3+sways[y+row-2], y+row-2, char, tint)
    if p >= .930:
        grid.put(x+sways[y], y, '@', '#FFFAE5')


def draw_grove(grid, t, p):
    """Paint one frame onto an 89 by 86 character grid at absolute time t."""
    p = max(0, min(1, p))
    wood, leaves = _score()
    _satellite(grid, (p-.60)*2.5, 14, 68, .29, -1)
    _satellite(grid, (p-.68)*2.9, 76, 67, .23, 1)
    _roots(grid, t, p)

    # Every symbol at one height shares the same displacement. Branches keep
    # their leaves when the wind moves them across the rounding boundary.
    sways = [(.47*sin(t*.71+y*.076) + .35*sin(t*.92-y*.133))
             * max(0, (62-y)/48) for y in range(87)]
    juvenile = max(0, 1 - p/.25)
    centers = _trunk_centers()
    for m in wood:
        if m.birth <= p:
            x = m.x
            if juvenile and m.y >= 49 and abs(m.x-centers.get(m.y, m.x)) < 4:
                x += (centers.get(m.y, x)-x)*juvenile
            grid.put(x+sways[m.y], m.y, m.char, m.ink)
    _sprout(grid, p)
    for bud in leaves:
        age = p-bud.birth
        if age < 0:
            continue
        char, ink = bud.char, bud.ink
        if age < .018:
            char = '.'
        elif bud.flower:
            breeze = sin(t*.92 + bud.phase) + .38*sin(t*.42 + bud.x*.19)
            char = '*' if breeze > .22 else ('&' if breeze < -.61 else 'o')
            # The closing line sends a wave of light up the crown. At the
            # top of the wave, even the highest flowers are open.
            arrival = .873 + .049*(53-min(53, bud.y))/41
            if .84 < p < .974 and exp(-((p-arrival)/.016)**2) > .58:
                char, ink = '*', '#FFF5D8'
            elif breeze > 1.19:
                ink = '#FFF4D9'
        grid.put(bud.x+sways[bud.y], bud.y, char, ink)

    _blooms(grid, sways, t, p)

    # A handful of spinning seeds cross the dark windows beneath the crown.
    # Fixed periods keep these arcs continuous at arbitrary frame rates.
    if p > .76:
        winds = ((21, 43, 5.9), (39, 26, 6.8), (69, 34, 7.5), (55, 32, 5.6))
        for i, (x, y, period) in enumerate(winds):
            u = (t / period + i*.29) % 1
            if .06 < u < .84:
                dx = 4*u + 1.45*sin(TAU*u)
                glyph = "'" if cos(TAU*u) > .18 else '.'
                grid.put(x+dx, y+u*12, glyph, '#CBB098' if u < .53 else '#8D9F91')

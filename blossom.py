"""A wind-borne flowering bough for the last fourteen seconds of Embrace Tree."""

from math import cos, pi, sin


_START = 30.697

# Seven little groups share three currents. The control points let the outer
# current turn back under the crown while the low one slips across the trunk.
# Each current leaves a flower that already exists in the mother's woodcut.
_CURRENTS = (
    ((13, 43), (21, 57), (39, 47)),
    ((36, 31), (59, 34), (43, 54)),
    ((71, 34), (85, 38), (82, 55)),
)

# Departure, landing, current, final flower centre, and two inks for each head.
# The first whole flower opens when the second line of the chorus enters.
_BOUQUET = (
    (_START, 38.684, 0, (50, 59), '#FFD487', '#FFEBB2'),
    (31.51, 39.22, 1, (53, 56), '#F4A295', '#FFD1B9'),
    (32.84, 39.98, 0, (56, 60), '#E8B973', '#FFE1A1'),
    (34.29, 40.82, 2, (59, 56), '#F6B39D', '#FFE4C0'),
    (35.76, 41.62, 1, (62, 58), '#F0BF78', '#FFDE9A'),
    (37.10, 42.54, 2, (65, 56), '#F1A09B', '#FFD4C1'),
    (38.684, 43.44, 2, (68, 60), '#F3BF79', '#FFE6AC'),
)

# A single pen stroke from the mother trunk, with a fork under each flower.
# The final curve leaves four clear rows above the small traveller's head.
_BOUGH = (
    (45,62,'-'), (46,62,'-'), (47,62,'/'), (48,61,'-'),
    (49,61,'/'), (50,60,'-'), (51,60,'~'), (52,60,'/'),
    (53,59,'-'), (54,59,'-'), (55,59,'~'), (56,59,'-'),
    (57,59,'-'), (58,59,'-'), (59,59,'~'), (60,59,'-'),
    (61,59,'-'), (62,59,'-'), (63,59,'-'), (64,60,'\\'),
    (65,60,'~'), (66,60,'-'), (67,61,'\\'), (68,61,'-'),
    (69,62,','),
)
_FORKS = (
    (51,59,'/'), (54,58,'|'), (53,57,'\\'), (55,60,'\\'),
    (59,58,'/'), (59,57,'|'), (63,58,'/'), (64,57,'/'),
    (67,60,'/'),
)
_LEAF_PAIRS = ((49,60), (54,58), (57,59), (60,58), (64,59), (67,61))
_FLOWER_SHAPES = (
    ((0,0,'*'), (-1,0,'o'), (0,-1,"'"), (1,0,'+')),
    ((0,0,'@'), (-1,0,'o'), (0,-1,'O'), (1,0,'o'), (0,1,'v')),
    ((0,0,'o'), (1,-1,'*'), (-1,0,',')),
)


def _flower(grid, time, index, record):
    launch, landing, current, end, petal, light = record
    if time < launch:
        return
    if time >= landing:
        # The centre stops first. The folded petals open one by one and stay.
        for j, (dx, dy, char) in enumerate(_FLOWER_SHAPES[index % 3]):
            if time >= landing + j * .105:
                grid.put(end[0]+dx, end[1]+dy, char, light if j < 2 else petal)
        return

    u = (time-launch) / (landing-launch)
    u = u*u*(3-2*u)
    v = 1-u
    root, shoulder, elbow = _CURRENTS[current]
    a, b, c, d = v**3, 3*v*v*u, 3*v*u*u, u**3
    x = a*root[0] + b*shoulder[0] + c*elbow[0] + d*end[0]
    y = a*root[1] + b*shoulder[1] + c*elbow[1] + d*end[1]
    turn = 2*pi*(1.15*u + .21*index)
    # Bank on the long curve. The motion vanishes at both attachment points.
    envelope = sin(pi*u)
    x += 1.75 * envelope * sin(turn)
    y += 1.35 * envelope * cos(turn)
    grid.put(x+1.12*cos(turn), y-.86*sin(turn), "'" if cos(turn) > 0 else ',', petal)
    grid.put(x-1.15*sin(turn), y-.92*cos(turn), 'o' if sin(turn) > 0 else '+', petal)
    grid.put(x, y, '*' if index % 2 == 0 else 'o', light)


def draw_blossom_letters(grid, t, p):
    """Paint a seekable frame in absolute seconds on the 89 by 86 ASCII stage."""
    if t < _START:
        return
    # The shoot unrolls from left to right just before the petals settle.
    reach = 45 + 24 * min(1, max(0, (t-35.70)/7.25))
    if t >= 35.70:
        for x, y, char in _BOUGH:
            if x <= reach:
                grid.put(x, y, char, '#CEAB80')
        for x, y, char in _FORKS:
            if x + .35 <= reach:
                grid.put(x, y, char, '#AFA786')
        for j, (x, y) in enumerate(_LEAF_PAIRS):
            if x + 1 <= reach:
                grid.put(x-1, y-1, "'" if j % 2 else 'v', '#C2CC9C')
                grid.put(x+1, y, ',', '#94B395')
    for index, record in enumerate(_BOUQUET):
        _flower(grid, t, index, record)

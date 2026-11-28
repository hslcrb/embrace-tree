"""품 / Embrace Tree — deterministic score for a vertical ASCII short."""
from __future__ import annotations

import json
import math
from pathlib import Path
import random
from bisect import bisect_right
from functools import lru_cache

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

from blossom import draw_blossom_letters
from grove import draw_grove
from letterpress import typeset_ascii

W, H = 1080, 1920
FPS, DURATION = 30, 45
GROUND = 70
CELL_W, CELL_H = 11, 14
COLS, ROWS = 89, 86
LEFT, TOP = (W - COLS * CELL_W) // 2, 340
CREAM, GOLD, SAGE = '#F9EACB', '#EABF82', '#B2C9AE'
# Music position is measured from the first Bugs display cue on track 79768.
_SYNC = json.loads(Path(__file__).with_name('data').joinpath('cues.json').read_text('utf-8'))
MUSIC_START_MS = _SYNC['reel']['song_in_ms']
CUE_MS = tuple(c['song_ms'] for c in _SYNC['primary']['cues'] if 'reel_ms' in c)
SCENES = (
    ('비', 'Rain', '01', '비가 먼저 도착했다.', 'The rain arrived first.'),
    ('틈', 'An opening', '02', '너는 젖은 소매를 쥐고 있었다.', 'You held your rain-soaked sleeve.'),
    ('곁', 'Beside you', '03', '나는 한 뼘 옆으로 섰다.', 'I moved over a handspan.'),
    ('곁', 'Beside you', '03', '내 어깨가 조금 젖었다.', 'My shoulder caught a little rain.'),
    ('품', 'Embrace', '04', '그제야 네가 웃었다.', 'Only then did you smile.'),
    ('품', 'Embrace', '04', '한 사람 더, 들어올 자리.', 'Room for one more.'),
)


def ease(value):
    v = min(1.0, max(0.0, value))
    return v * v * (3 - 2 * v)


class Grid:
    """A printable ASCII stage, shared by the movie and the text-frame export."""

    def __init__(self):
        self.cells = {}

    def put(self, x, y, char, color):
        x, y = round(x), round(y)
        if len(char) != 1 or not ' ' <= char <= '~':
            raise ValueError(f'Non-ASCII stage mark: {char!r}')
        if 0 <= x < COLS and 0 <= y < ROWS:
            self.cells[(x, y)] = (char, color)

    def plain(self):
        return '\n'.join(''.join(self.cells.get((x, y), (' ', None))[0]
                                 for x in range(COLS)) for y in range(ROWS)) + '\n'


_rng = random.Random(2389)
RAIN = tuple((_rng.uniform(0, 88), _rng.uniform(0, 70), _rng.uniform(10, 20),
              _rng.uniform(0, 1)) for _ in range(126))
STARS = tuple((_rng.uniform(3, 85), _rng.uniform(5, 65), _rng.random(),
               _rng.random()*6.28) for _ in range(67))
SOIL = tuple((_rng.uniform(0, 88), _rng.uniform(0, 9), _rng.uniform(0, 1))
             for _ in range(249))
LUNAR = tuple((x, y, _rng.random()) for y in range(-10, 11) for x in range(-14, 15))
RAIN_INKS = ('#374C59', '#4D6872', '#6B888E', '#8CA5A1')
MOON_INKS = ('#776954', '#A69570', '#CAB487', '#E8CC95', '#F2DCAA')


def weather(grid, t, p):
    # An engraved moon. The ratio compensates for the tall typesetter cells.
    cx = 62 + ease((p-.13)/.70)*8
    cy = 30 - ease(p/.83)*16
    for x, y, rand in LUNAR:
        d = math.hypot(x * CELL_W / CELL_H, y)
        if d > 9.15:
            continue
        lit = .42 + .52 * (1 - (x+11)/22) + .16*math.sin(y*.86-x*.44)
        if d > 8.2:
            glyph = 'o' if (x+y)%4 == 0 else '.'
        elif rand > lit - .17:
            continue
        else:
            glyph = ('.', ':', '=', '+', '*')[min(4, int((rand+.09)*5))]
        tone = min(4, max(0, int(3.6*lit + rand*.8)))
        grid.put(cx+x, cy+y, glyph, MOON_INKS[tone])
    for i, (x, y, speed, key) in enumerate(RAIN):
        if key > .82 - .77*ease((p-.19)/.52):
            continue
        drop_y = 5 + (y + t*speed) % 65
        drop_x = (x - drop_y*.28) % 89
        # Under the crown the rain gradually vanishes, as on a dry doorstep.
        if drop_y > 34 and abs(drop_x-44) < 37*ease((p-.22)/.46):
            continue
        grid.put(drop_x, drop_y, '/' if i%4 else "'", RAIN_INKS[i%4])
        if i%7 == 0:
            grid.put(drop_x+.3, drop_y-1.2, '.', RAIN_INKS[0])
    for x, y, threshold, phase in STARS:
        if p < .47 + threshold*.46:
            continue
        breath = math.sin(t*1.1+phase)
        grid.put(x, y, '+' if breath > .88 else '.', '#D2B88B' if breath > .8 else '#667E80')
    for x, depth, key in SOIL:
        y = 68.2 + depth*(.48+.6*abs(x-44)/44) + math.sin(x*.089)*.9
        grid.put(x, y, ('_', '.', ',', '~')[int(key*3.99)],
                 ('#394B50', '#536361', '#727A69')[min(2,int(key*3))])
    # The rings under moving drops spread and dissolve into the ground hatching.
    for i, x in enumerate((7, 18, 38, 58, 74, 83)):
        phase = (t*.66+i*.32) % 1
        if p < .60 and phase < .78:
            for sign in (-1, 1):
                grid.put(x+sign*(1+phase*5), 72+i%3, '_' if phase<.45 else '.', '#83938C')


def person(grid, x, foot, t, moving, color, facing, hand=0, small=False):
    stride = math.sin(t*5.1)*moving
    if small:
        for dx, dy, char in ((0,-3,'o'),(0,-2,'|'),(-1,-2,'/'),(1,-2,'\\'),
                             (-.65,-1,'/'),(.65,-1,'\\')):
            grid.put(x+dx, foot+dy, char, color)
        return
    # Two ink contours and a swinging arm keep silhouettes legible in a phone preview.
    for dx, dy, char in ((0,-6,'o'),(0,-5,'|'),(-1,-4,'/'),(0,-4,'|'),
                         (1,-4,'\\'),(0,-3,'|'),(-.65,-2,'/'),(.65,-2,'\\'),
                         (-.95-stride*.8,-1,'/'),(.95+stride*.8,-1,'\\')):
        grid.put(x+dx, foot+dy, char, color)
    if hand > .12:
        grid.put(x+facing*2,foot-4-hand,'_' if hand>.6 else '-',color)
        grid.put(x+facing*(2+hand),foot-5, '.', CREAM)


def people(grid, t, p):
    first = ease((t-7.8)/12.4)
    second = ease((t-15.2)/12)
    left = 17+14*first-2*ease((t-21)/3.5)
    right = 76-41*second
    person(grid,left,70,t,.6 if 0<first<1 else 0,'#E5B989',1,ease((t-15)/7))
    if t > 3:
        person(grid,right,70,t+1,.7 if 0<second<1 else 0,'#C5D5C3',-1,ease((t-19)/7))
    if t > 28:
        third = ease((t-28)/14)
        person(grid,82-27*third,69,t+.6,.56 if third<1 else 0,'#D9AF9E',-1,small=True)
    if t > 38:
        person(grid,6+8*ease((t-38)/7),69,t,0,'#9CB3A3',1,small=True)
    # A speck leaves the joined hands, rides the trunk, divides into three points.
    if 22 < t < 31:
        u = ease((t-22)/9)
        x, y = 32+12*u+math.sin(u*math.pi)*3, 65-23*u
        grid.put(x, y, '*', CREAM)
        grid.put(x-.6,y+1.4,'+',GOLD)
    if t >= 30.697:
        u = (t-30.697)/6.5
        for side in (-1,1):
            for j in range(5):
                s = u-j*.024
                if 0<s<1:
                    grid.put(44+side*31*s,48-15*s-4*math.sin(s*math.pi),
                             '*' if j==0 else '.',CREAM if j==0 else GOLD)


def stage(t):
    p = t / DURATION
    grid = Grid()
    weather(grid, t, p)
    draw_grove(grid, t, p)
    draw_blossom_letters(grid, t, p)
    people(grid, t, p)
    return grid


@lru_cache(maxsize=1)
def paper():
    # A still sheet of deep blue paper. All illustrated forms above it are type.
    y, x = np.ogrid[-1:1:H*1j, -1:1:W*1j]
    light = np.exp(-((x-.15)**2*1.7+(y+.04)**2*2.8))
    grain = np.random.default_rng(4978).integers(-2,3,(H,W),dtype=np.int16)
    pixel = np.stack([12 + 13*light + grain, 21 + 20*light + grain,
                      30 + 17*light + grain],axis=2)
    return Image.fromarray(pixel.astype(np.uint8))


@lru_cache(maxsize=1)
def glyph_face():
    from pathlib import Path
    import os
    candidates = [os.environ.get('EMBRACE_MONO'),
                  '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',
                  'C:/Windows/Fonts/consola.ttf', '/System/Library/Fonts/Menlo.ttc']
    for path in candidates:
        if path and Path(path).is_file():
            return ImageFont.truetype(path,18)
    return ImageFont.load_default(size=16)


@lru_cache(maxsize=128)
def glyph(c):
    mask = Image.new('L',(CELL_W,CELL_H))
    # Slight overhang in the character cell makes adjoining branches read as strokes.
    baseline = 9 if c == '_' else 12
    ImageDraw.Draw(mask).text((CELL_W/2,baseline),c,font=glyph_face(),anchor='ms',fill=255)
    return mask


@lru_cache(maxsize=512)
def printed(text,size,color,style='serif',tracking=0,pitch=3):
    return typeset_ascii(text,size,color,style,tracking,pitch)


def print_at(im, stamp, x, y):
    im.paste(stamp,(round(x),round(y)),stamp)


def moving_type(im, stamp, x, y, age, index):
    # A wave of little type slugs seats a long line in the composing stick.
    # Each strip comes home vertically, in reading order, over 0.85 seconds.
    if age >= .92:
        print_at(im,stamp,x,y)
        return
    step = 24 if stamp.width>200 else 10
    for left in range(0,stamp.width,step):
        fraction = ease((age - .34*left/max(1,stamp.width))/.52)
        if fraction <= 0:
            continue
        strip = stamp.crop((left,0,min(left+step,stamp.width),stamp.height))
        if fraction < 1:
            strip.putalpha(strip.getchannel('A').point(lambda a: round(a*fraction)))
        print_at(im,strip,x+left,y+(1-fraction)*(15+5*math.sin(left+index)))


@lru_cache(maxsize=1)
def letterhead():
    background = paper().copy()
    print_at(background, printed('MUNYEHWA',24,CREAM,'sans-bold',3),84,125)
    series = printed('CODE TREE',24,CREAM,'sans-bold',3)
    print_at(background,series,W-84-series.width,125)
    # Hairline set from 142 overlapping em-width ASCII underscores.
    line = printed('_'*142,17,'#63756F','sans',0)
    line = line.resize((W-168,2),Image.Resampling.LANCZOS)
    print_at(background,line,84,170)
    print_at(background,line,84,1720)
    print_at(background,printed('EMBRACE  TREE',20,'#BBBEAA','sans',2.8),84,1752)
    folio = printed('A FILM IN TYPE',20,'#BBBEAA','sans',2.4)
    print_at(background,folio,W-84-folio.width,1752)
    return background


_LIVE_STATEMENTS = (
    ('film', 'weather(grid, t, p)'),
    ('film', 'draw_grove(grid, t, p)'),
    ('film', 'people(grid, t, p)'),
    ('film', "grid.put(x, y, '*', CREAM)"),
    ('film', 'draw_blossom_letters(grid, t, p)'),
    ('blossom', 'if time >= landing:'),
)


@lru_cache(maxsize=1)
def source_lines():
    # Show the actual checked-in instruction and its actual line number.
    lines = []
    for module, statement in _LIVE_STATEMENTS:
        source = Path(__file__).with_name(module + '.py').read_text('utf-8').splitlines()
        n = next(n for n, line in enumerate(source, 1) if line.strip() == statement)
        lines.append((module, n, source[n-1].strip()))
    return lines


def live_source(frame, index, age):
    module, n, statement = source_lines()[index]
    text = statement[:max(0,int(age*15))] + ('_' if int(age*2)%2==0 else '')
    label = printed(f'{module.upper()}.PY / {n:03}',18,GOLD,'sans',1.6)
    print_at(frame,label,85,1620)
    if text:
        print_at(frame,printed(text,22,'#91A69D','sans',1),330,1617)


def render_frame(t):
    t = min(DURATION,max(0,t))
    index = max(0,bisect_right(CUE_MS, MUSIC_START_MS + t*1000+.000001)-1)
    word,en,folio,verse,translation = SCENES[index]
    age = t-(CUE_MS[index]-MUSIC_START_MS)/1000
    chapter_start = next(i for i,s in enumerate(SCENES) if s[0]==word)
    chapter_age = t-(CUE_MS[chapter_start]-MUSIC_START_MS)/1000
    frame = letterhead().copy()
    for (x,y),(char,color) in stage(t).cells.items():
        box = (LEFT+x*CELL_W,TOP+y*CELL_H)
        stamp = glyph(char)
        frame.paste(ImageColor.getrgb(color) if isinstance(color,str) else color, (*box,box[0]+CELL_W,box[1]+CELL_H),stamp)
    # A broad Korean initial and its italic English counterpart form one title.
    head = printed(word,203,CREAM,'serif-bold',0,4)
    # The first frame is a drawable title card for publishing as a reel.
    moving_type(frame,head,79,227,chapter_age+(.92 if index==0 else 0),chapter_start)
    ordinal = printed(f'{folio}  /  04',22,GOLD,'sans',2.3)
    print_at(frame,ordinal,W-84-ordinal.width,231)
    english = printed(en,68,'#DDC79F','italic',0,3)
    moving_type(frame,english,W-82-english.width,347,chapter_age+(.92 if index==0 else 0),chapter_start)
    caption = printed(verse,54,CREAM,'serif-bold',.5,2)
    moving_type(frame,caption,84,1415,age+(.92 if index==0 else 0),index)
    trans = printed(translation,33,'#B9C8B8','italic',0)
    moving_type(frame,trans,86,1511,age+(.92 if index==0 else -.12),index)
    live_source(frame,index,age)
    return frame

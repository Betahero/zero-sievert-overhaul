"""Draws the pictures of Last Train: freight wagons, the signal box, the depot, the station phone and the way out of the depot.
No game pictures are used."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'bunker'))
from props import Prop, LINE, STEEL, GREEN, WOOD, SAND, RUST, GOLD, RED, GLOW, PROPS, ladder, png, ramp
from art import Pic

BLUE  = ramp('1a2430 28394a 3b5468 577389 8aa3b2')
BRICK = ramp('2c1a17 46281f 65382b 84503c a87258')
ROOF  = ramp('1c1e21 2b2f33 3d4348 545b60 757c80')

def wagon(col, seed):
    """A freight container on a flat wagon, seen from the side."""
    p = Prop(72, 46); p.box(1, 0, 70, 11, 27, col)
    for x in range(5, 68, 4): p.rect(x, 12, 1, 23, col[1]); p.rect(x+1, 12, 1, 23, col[3])        # ribs
    p.rect(29, 12, 14, 24, LINE); p.rect(30, 13, 12, 22, col[2]); p.rect(36, 13, 1, 22, LINE)      # the doors
    for x in (33, 39): p.rect(x, 14, 1, 20, STEEL[3]); p.dot(x, 25, GOLD[3])
    p.rect(0, 37, 72, 4, LINE); p.rect(1, 38, 70, 2, STEEL[1])
    for x in (6, 16, 50, 60):
        p.rect(x+1, 39, 5, 7, LINE); p.rect(x, 40, 7, 5, LINE); p.rect(x+1, 40, 5, 5, STEEL[1]); p.rect(x+2, 41, 3, 3, STEEL[3]); p.dot(x+3, 42, LINE)
    p.rect(9, 17, 12, 5, SAND[4]); p.rect(10, 18, 7, 1, LINE); p.rect(10, 20, 9, 1, LINE)          # stencilled plate
    p.wear(col, seed, .10); return p

def signal():
    """A small hut with a lit window and a big lever, and a signal lamp on a pole."""
    p = Prop(48, 62); p.box(4, 14, 34, 14, 34, BRICK); p.rect(2, 12, 38, 12, LINE); p.rect(3, 13, 36, 10, ROOF[3]); p.rect(3, 13, 36, 1, ROOF[4])
    for y in range(30, 60, 5):
        p.rect(5, y, 32, 1, BRICK[1])
        for x in range(8 + (y//5 % 2)*4, 36, 8): p.rect(x, y-4, 1, 4, BRICK[1])
    p.rect(8, 31, 14, 11, LINE); p.rect(9, 32, 12, 9, GOLD[3]); p.rect(9, 32, 12, 2, GOLD[4]); p.rect(15, 32, 1, 9, LINE); p.rect(9, 36, 12, 1, LINE)
    p.rect(26, 34, 9, 27, LINE); p.rect(27, 35, 7, 25, WOOD[2]); p.rect(27, 35, 7, 1, WOOD[4]); p.dot(32, 48, STEEL[4])
    p.rect(9, 46, 9, 12, LINE); p.rect(10, 47, 7, 10, STEEL[2]); p.rect(12, 49, 3, 5, RED[3]); p.dot(13, 49, RED[4])   # the switch
    p.rect(42, 4, 2, 57, LINE); p.rect(39, 0, 8, 15, LINE); p.rect(41, 2, 4, 4, RED[3]); p.rect(41, 8, 4, 4, GLOW[1]); p.dot(42, 3, RED[4])
    p.wear(BRICK, 21, .10); return p

def depot(open_):
    """A long goods shed with a roller door."""
    p = Prop(112, 76); p.box(0, 10, 112, 26, 40, BRICK); p.rect(0, 8, 112, 30, LINE); p.rect(1, 9, 110, 28, ROOF[2]); p.rect(1, 9, 110, 1, ROOF[4])
    for x in range(8, 111, 9): p.rect(x, 10, 1, 26, ROOF[1]); p.rect(x+1, 10, 1, 26, ROOF[3])
    for x in (22, 78): p.rect(x, 0, 14, 16, LINE); p.rect(x+1, 1, 12, 14, STEEL[2]); p.rect(x+3, 4, 8, 8, LINE); p.rect(x+6, 3, 2, 10, STEEL[1])  # vents
    for y in range(43, 75, 5):
        p.rect(1, y, 110, 1, BRICK[1])
        for x in range(4 + (y//5 % 2)*4, 110, 8): p.rect(x, y-4, 1, 4, BRICK[1])
    p.wear(BRICK, 22, .10); p.wear(ROOF, 23, .10)
    p.rect(38, 41, 36, 35, LINE)
    if open_: p.rect(40, 43, 32, 33, (9, 9, 11)); p.rect(40, 43, 32, 5, STEEL[2]); p.rect(40, 45, 32, 1, STEEL[1]); p.rect(40, 70, 32, 6, (26, 25, 26))
    else:
        for y in range(43, 76): p.rect(40, y, 32, 1, STEEL[[3, 2, 2, 1][(y-43) % 4]])
        for x in range(40, 72): p.rect(x, 70, 1, 5, GOLD[3] if x % 8 < 4 else LINE)
    p.rect(78, 50, 7, 9, LINE); p.rect(79, 51, 5, 7, STEEL[2]); p.rect(80, 52, 3, 2, GLOW[3] if open_ else RED[3])
    for x in (12, 92): p.rect(x, 48, 13, 11, LINE); p.rect(x+1, 49, 11, 9, BLUE[1]); p.rect(x+6, 49, 1, 9, LINE); p.rect(x+2, 50, 3, 2, BLUE[3])
    return p

def phone():
    p = Prop(16, 34); p.rect(6, 18, 4, 16, LINE); p.rect(7, 18, 2, 15, STEEL[2]); p.box(1, 1, 14, 4, 17, RED)
    p.rect(3, 7, 10, 9, LINE); p.rect(4, 8, 3, 7, STEEL[1]); p.rect(4, 8, 3, 2, STEEL[4]); p.rect(4, 13, 3, 2, STEEL[4])
    for x in (9, 11):
        for y in (8, 10, 12): p.dot(x, y, SAND[4])
    p.rect(5, 2, 6, 2, SAND[4]); return p

def icon():
    s, p = wagon(BLUE, 5), Pic(256, 256)
    for y in range(256):
        for x in range(256): p.p[x, y] = s.p.get(((x-20)//3, (y-59)//3), (30, 31, 35))
    return p

PICS = {'wagon0': lambda: wagon(BLUE, 5), 'wagon1': lambda: wagon(RUST, 6), 'wagon2': lambda: wagon(GREEN, 7),
        'signal': signal, 'depot': lambda: depot(False), 'depot_open': lambda: depot(True), 'phone': phone, 'ladder': ladder}

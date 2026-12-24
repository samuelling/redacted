"""The Grand Staircase made whole. The model has treads and carpet but, on the long flights, nothing behind them; landings that stop short of the walls; nothing under the landing on the Cross Hall's side; and an arch with no lunette."""
import numpy as np
from .mesh import box, sliced, smooth, flat
G0, G1 = .1470588, .3255          # how high a step is, and how deep
B2, C2, D2 = 1.32, 3.82, 5.88
def steps():
    out = []
    for k in range(17): y0 = 5.09 + G1 * k + .040; y1 = 5.09 + G1 * (k + 1) + .050 if k < 16 else 10.38; z = B2 + G0 * (k + 1); out.append(box(9.546, y0, z - .235, 11.624, y1, z - .034, 'marble', skip='XYZz'))          # from the first landing up to the second
    for k in range(14): y0 = 10.30 - G1 * k - .040; y1 = y0 - G1 - .012; z = C2 + G0 * (k + 1); out.append(box(7.392, y1, z - .205, 9.554, y0, z - .034, 'marble', skip='xyZz'))          # and on, up into the dark
    for k, y in enumerate((6.39, 6.07, 5.74, 5.42, 5.09)): z = .587 + G0 * (k + 1); out.append(box(7.424, y - .30, z - .147, 9.505, y + .004, z - .046, 'marble', skip='xXyZz'))
    return [sliced(p, .5) for p in out]
def floors():
    s = .0016; return [sliced(p, .6) for p in (box(7.386, 3.505, 1.10, 11.624, 5.12, B2 - s, 'plaster', skip='xXyYz'), box(8.16, 3.24, 1.10, 10.86, 3.505, B2 - s, 'plaster', skip='xXyYz'), box(7.392, 6.42, .40, 9.53, 9.64, .587 - s, 'plaster', skip='xXyYz'), box(7.392, 10.26, 3.60, 11.62, 12.08, C2 - s, 'plaster', skip='xXyYz'))]
def front(H=5.32):
    """The side towards the Cross Hall: marble under the landing, the frame brought down to the floor, a lunette behind the fan."""
    P = [box(8.27, 3.345, .16, 10.76, 3.50, 1.272, 'marble', skip='xXYzZ'), box(8.27, 3.318, 0, 10.76, 3.36, .165, 'marble_black', .006, skip='xXYz'), box(8.27, 3.325, 1.205, 10.76, 3.36, 1.272, 'marble', .008, skip='xXYZ')]
    w = (10.74 - 8.29 - .16) / 3
    for i in range(3): x = 8.29 + .08 + i * w; P.append(box(x + .05, 3.328, .27, x + w - .05, 3.36, 1.12, 'marble', .012, skip='Y'))
    for x0, x1 in ((8.135, 8.292), (10.738, 10.895)): P += [box(x0, 3.305, .22, x1, 3.52, 1.60, 'marble', .004, skip='Yz'), box(x0 - .02, 3.285, 0, x1 + .02, 3.52, .235, 'marble_black', .006, skip='Yz')]
    P += [box(8.14, 3.318, 3.955, 10.90, 3.503, H - .02, 'trim', skip='xXzZ'), box(8.13, 3.262, 3.885, 10.90, 3.545, 3.965, 'trim', .008, skip='xX')]; return P

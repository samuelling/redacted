"""Refiner D's clay: the plush lion that sits on the gold tissue box (EFTA00000298, 299). Built about a metre big in
metaball clay (sculpt.Clay), run together, thinned, and scaled to its size by the builder. Front is -y, up is z.
It is a toy: a seated soft lion, round head, a shaggy mane, round ears, a muzzle, front paws, a tufted tail."""
import math

import sculpt as S


def lion_clay(tris_body=2600, tris_mane=1800):
    """(body Geo, mane Geo) of the seated plush lion, about 0.85 m tall before scaling."""
    b = S.Clay()
    b.ell((0, .05, .3), (.2, .21, .27))                                  # the sitting body, pear-shaped
    b.pair('ball', (.13, .1, .15), .14)                                  # haunches
    b.pair('ell', (.16, -.06, .05), (.065, .12, .05))                    # hind feet, forward
    b.pair('limb', [(.08, -.06, .32), (.085, -.12, .16), (.085, -.15, .04)], [.055, .05, .05])   # front legs
    b.pair('ball', (.085, -.18, .035), .06)                              # front paws
    b.ball((0, -.09, .62), .17)                                          # the head
    b.ell((0, -.23, .57), (.095, .07, .065))                             # muzzle
    b.ball((0, -.3, .6), .03)                                            # the nose
    b.pair('ball', (.13, -.05, .77), .05)                                # ears
    b.limb([(0, .24, .1), (.12, .33, .05), (.24, .3, .12), (.28, .24, .2)], .025)   # tail
    m = S.Clay()
    import random
    r = random.Random(11)
    for i in range(22):                                                  # the mane: shaggy tufts round the face, two rings, and behind it
        a = i * math.tau / 22; rr = .19 + r.uniform(-.01, .02); m.ball((rr * math.cos(a), -.05 + r.uniform(-.02, .02), .62 + rr * math.sin(a)), .06 + r.uniform(0, .015))
        a2 = a + .14; r2 = .26 + r.uniform(-.015, .025); m.ball((r2 * math.cos(a2), -.02 + r.uniform(-.02, .02), .62 + r2 * math.sin(a2)), .045 + r.uniform(0, .015))
        m.ball((.14 * math.cos(a), .05, .62 + .14 * math.sin(a)), .07)
    m.ball((.28, .24, .2), .06)                                          # the tail's tuft
    return b.geo(tris_body, .02), m.geo(tris_mane, .02)

from pathlib import Path
from functools import lru_cache
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).parent
W, H = 2000, 1440
SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"
SANS = "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf"
INK = "#263333"
MUTED = "#58665d"


@lru_cache(maxsize=24)
def texture(w, h, color, seed, amplitude):
    rng = np.random.default_rng(seed)
    yy, xx = np.ogrid[:h, :w]
    drift = np.sin(xx / 145 + seed) * 2.8 + np.sin(xx / 47 + seed) * .8
    fibers = rng.normal(0, .34, h)
    fiber = np.interp(np.clip(yy + drift, 0, h - 1), np.arange(h), fibers)
    field = (np.sin((yy + drift) / 2.3) * .16 + fiber +
             np.sin((yy + drift) / 16) * .25 + rng.normal(0, .13, (h, w)))
    field += (0.50 - xx / w) * .62 + (0.45 - yy / h) * .24
    rgb = np.asarray(color) + amplitude * field[..., None]
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))


def font(size, serif=False):
    return ImageFont.truetype(SERIF if serif else SANS, size)


def text(d, xy, message, size=34, color=INK, serif=False):
    d.text(xy, message, font=font(size, serif), fill=color)


def canvas(number, title, deck):
    yy, xx = np.ogrid[:H, :W]
    v = 7 - 29 * np.hypot((xx - 540) / W, (yy - 400) / H)
    grain = np.random.default_rng(42).normal(0, 1.15, (H, W))
    img = Image.fromarray(np.uint8(np.clip(np.array([237, 232, 219]) +
                                         (v + grain)[..., None], 0, 255)))
    d = ImageDraw.Draw(img)
    text(d, (103, 70), f"T I D E L I N E   /   S T U D I O   P L A T E   {number}", 29, MUTED)
    text(d, (100, 105), title, 87, serif=True)
    text(d, (105, 212), deck, 35, MUTED)
    d.line((105, 274, W-105, 274), fill="#a49e8c", width=2)
    return img


def tile(c, r, on):
    shade = (166, 144, 111)
    if on:
        shade = [(44, 80, 77), (49, 101, 98), (66, 116, 111), (70, 101, 97),
                 (149, 133, 87), (178, 134, 83), (169, 104, 71)][r]
    p = texture(94, 102, shade, 16+(c+r*13)%31, 16).copy()
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, 93, 101), 3, outline="#534838", width=1)
    d.line((4, 1, 89, 1), fill=tuple(min(i+24,255) for i in shade), width=2)
    if on:
        base = lambda x, k: 54 + 18*math.sin((x + k*72) / 232) + 10*math.sin(x / 97 + k)
        for k, shift in enumerate([-13, 0, 13]):
            pts = [(x, base(c*104+x, r)+shift) for x in range(94)]
            d.line(pts, fill=["#8a7255", "#e7c888", "#c5a678"][k], width=[2, 4, 2][k])
    d.ellipse((41, 79, 53, 91), fill="#6a6d61", outline="#e1cf9d", width=1)
    return p


def studio(number, title, deck, complete, line1, line2, file):
    img = canvas(number, title, deck)
    bx, by, bw, bh = 262, 338, 1476, 922
    shadow = Image.new("L", (W, H))
    ImageDraw.Draw(shadow).rounded_rectangle((bx + 10, by+24, bx+bw+22, by+bh+26),
                                            12, fill=124)
    img.paste((50, 42, 33), (0, 0, W, H), shadow.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((bx, by+8, bx+bw, by+bh+9), 7, fill="#45332a")
    img.paste(texture(bw,bh,(83,58,43),92,34), (bx,by))
    d.rectangle((bx+2,by+2,bx+bw-2,by+bh-2), outline="#b08b61", width=3)
    d.rectangle((bx+40,by+43,bx+bw-40,by+bh-49), fill="#3f352c", outline="#997c5c", width=3)
    img.paste(texture(bw-90,bh-101,(78,65,52),12,20), (bx+45,by+48))
    for r in range(7):
        order = list(range(13)) if r % 2 == 0 else list(reversed(range(13)))
        for c in range(13):
            x, y = bx+67+c*104, by+65+r*111
            d.rounded_rectangle((x+1,y+4,x+97,y+107), 4, fill="#302920")
            img.paste(tile(c,r,r*13+order.index(c)<complete), (x,y))
    d.line((bx+58, by+853, bx+bw-58,by+853), fill="#ac8a63", width=1)
    text(d, (bx+65,by+869), "F I E L D    0 1   /   S P R I N G", 23, "#e1c393")
    text(d, (bx+bw-290,by+869), f"{complete:02d} / 91    T U R N S", 23, "#e1c393")
    text(d, (105, 1316), line1, 33)
    text(d, (105, 1364), line2, 27, MUTED)
    img.save(OUT / file, optimize=True)


def diagram():
    img = canvas("04", "Anatomy of a turn", "Exploded isometric  /  dimensions in millimetres  /  not to scale")
    d = ImageDraw.Draw(img)

    def slab(cx, cy, w, deep, th, top, front, right):
        a = (cx-w, cy); b = (cx+int(w*.68),cy-int(deep*.63))
        c = (cx+w,cy); e = (cx-int(w*.68),cy+int(deep*.63))
        d.polygon([a,b,c,e], fill=top, outline="#463e35", width=2)
        for p,q,cl in [(a,e,front),(e,c,right)]:
            d.polygon([p,q,(q[0],q[1]+th),(p[0],p[1]+th)], fill=cl, outline="#463e35", width=2)
        return a,b,c,e

    for x in [340, 798, 958]:
        for y in range(402, 1080, 18):
            d.line((x,y,x,y+7), fill="#a29c8d", width=2)
    slab(709, 998, 475, 220, 22, "#9d805e", "#8d714f", "#77583f")
    a,b,c,e = slab(709, 783, 475, 220, 17, "#5d4b3b", "#765e48", "#573c2b")
    for r in range(7):
        for col in range(13):
            u,v=(col+.5)/13,(r+.5)/7
            x=a[0]+(b[0]-a[0])*u+(e[0]-a[0])*v
            y=a[1]+(b[1]-a[1])*u+(e[1]-a[1])*v
            d.ellipse((x-6,y-4,x+6,y+4), fill="#d0b894", outline="#271f19")
    slab(709, 580, 475, 220, 31, "#a17c52", "#805b3d", "#60432f")
    slab(709, 580, 421, 177, 2, "#ede8da", "#ede8da", "#ede8da")
    slab(652, 437, 85, 49, 13, "#3d746d", "#315850", "#274b44")
    d.line((579, 437, 714, 419), fill="#e1b977", width=5)
    d.ellipse((652, 445, 675, 456), fill="#bdad91", outline="#473a31", width=2)
    notes = [
        (412, 735, "01   REVERSIBLE TURN", "36 × 39 × 6 beech; steel rivet through both faces."),
        (563, 1130, "02   WALNUT BORDER", "16 × 12 trim; open face, no glazing."),
        (771, 1130, "03   MAGNET FIELD", "91 recessed Ø8 discs; centers at 40 × 42 pitch."),
        (1008, 1130, "04   BIRCH BACKER", "560 × 350 × 12 panel; screw-on French cleat."),
    ]
    for y, start, label, copy in notes:
        d.line((start, y+10, 1249, y+10), fill="#8a7b65", width=2)
        d.ellipse((1245,y+6,1253,y+14), fill="#8a7b65")
        text(d,(1271,y-14),label,34,INK)
        text(d,(1271,y+40),copy,25,MUTED)
    d.line((105, 1260, W-105, 1260), fill="#a49e8c", width=2)
    text(d, (105,1302), "Pull → roll → reseat. The same rivet meets the magnet from either face.", 36)
    text(d, (105,1358), "Test one cell for grip and release before drilling the field.  /  Sectional mockup", 26, MUTED)
    img.save(OUT/"04-exploded.png",optimize=True)


if __name__ == "__main__":
    studio("01", "The held breath", "DAY ONE  /  All faces quiet; the first turn is still to come.", 0,
           "A quiet field of beech framed in walnut.", "560 × 350 mm  /  91 hand-turned slats  /  FRONT ELEVATION", "01-empty.png")
    studio("02", "The first tide", "WEEK ONE  /  Seven finishes put a pencil of light across the top row.", 7,
           "The order is fixed. The pace belongs to you.", "Seven completed tasks shown  /  NORTH LIGHT STUDY", "02-week.png")
    studio("03", "A season in relief", "MONTH THREE  /  Layered blue-green bands meet a rust-colored shallows.", 84,
           "Rows breathe even where the season ended early.", "84 completed tasks shown  /  A few quiet cells are intentional", "03-season.png")
    diagram()

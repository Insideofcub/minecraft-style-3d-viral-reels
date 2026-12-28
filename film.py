from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, ctypes as ct, random, math
from math import sin, cos, pi
from functools import lru_cache

draw = ct.CDLL("./raster.so").draw
draw.restype = None
draw.argtypes = [
    ct.c_void_p,
    ct.c_void_p,
    ct.c_int,
    ct.c_void_p,
    ct.c_float,
    ct.c_void_p,
]


def rgb(c):
    return tuple(bytes.fromhex(c))


def ease(x):
    return 0.5 - 0.5 * cos(pi * min(1, max(0, x)))


def rot(x, y, z):
    a, b, c, d, e, f = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
    return np.array(
        [
            [c * e, b * d * e - a * f, a * d * e + b * f],
            [c * f, b * d * f + a * e, a * d * f - b * e],
            [-d, b * c, a * c],
        ]
    )


groups = []


class obj:
    def __init__(self, name, data=None, p=None, xyz=(0, 0, 0)):
        self.p = p
        self.loc = xyz
        self.r = (0, 0, 0)
        self.scale = (1, 1, 1)
        self.blocks = []
        groups.append(self)

    def bake(self):
        self.data = np.array(
            [
                [
                    x,
                    y,
                    z,
                    *((rot(0, o.y, 0) * [a / 2, d / 2, h / 2]).T.flatten()),
                    *rgb(c),
                ]
                for x, y, z, a, d, h, c, o in self.blocks
            ]
        )

    def get(self):
        m = rot(*self.r) * self.scale
        v = np.array(self.loc)
        if self.p:
            v = self.p.pos + self.p.m @ v
            m = self.p.m @ m
        self.pos = v
        self.m = m
        out = self.data.copy()
        out[:, :12] = (out[:, :12].reshape(-1, 3) @ m.T).reshape(-1, 12)
        out[:, :3] += v
        return out


class Tilt:
    y = 0

    @property
    def rotation_euler(self):
        return self


def box(p, *args):
    o = Tilt()
    p.blocks.append((*args, o))
    return o


gold = "ffc467"
pearl = "fff2cf"
hair = "25182a"
cast = []
for side in [-1, 1]:
    g = side < 0
    skin = "ec996d" if g else "c77a54"
    fabric = "bc1949" if g else "152840"
    r = obj("Meher" if g else "Adil")
    h = obj("Head", None, r, (0, 0, 2.75))

    def H(*a):
        return box(h, *a)

    def B(*a):
        return box(r, *a)

    H(0, 0, -0.03, 1.16, 0.99, 1.09, skin)
    H(0, 0.04, 0.494, 1.31, 1.1, 0.335, hair)
    H(0, 0.44, 0.04, 1.32, 0.34, 1.06, hair)
    eyes = []
    arms = []
    feet = []
    for i in (-1, 1):
        H(0.586 * i, 0.02, 0.18, 0.139, 1.03, 0.46, hair)
        H(0.311 * i, -0.51, -0.22, 0.19, 0.04, 0.067, "e46c69" if g else "b45947")
        eye = obj("Lids", None, h, (i * 0.284, -0.501, -0.062))
        pupil = obj("Iris", None, eye)
        brow = obj("Brow", None, h, (i * 0.287, -0.532, 0.145))
        eyes.append((eye, pupil, brow))
        box(eye, 0, 0, 0, 0.238, 0.037, 0.194, pearl)
        box(eye, 0.012 * i, -0.033, 0.099, 0.273, 0.048, 0.049, hair)
        if g:
            box(eye, 0.159 * i, -0.034, 0.137, 0.066, 0.04, 0.03, hair)
        box(pupil, 0, -0.031, 0, 0.129, 0.046, 0.202, "492232")
        box(pupil, 0, -0.056, 0.016, 0.089, 0.014, 0.151, "1a1323")
        box(pupil, -0.027, -0.067, 0.05, 0.047, 0.02, 0.047, "fff9f0")
        box(brow, 0, 0, 0, 0.248, 0.05, 0.045 if g else 0.068, hair)
        if g:
            H(i * 0.61, -0.438, -0.228, 0.063, 0.085, 0.203, gold)
            for z, w, c in [
                (-0.319, 0.149, gold),
                (-0.373, 0.202, pearl),
                (-0.433, 0.064, gold),
            ]:
                H(i * 0.61, -0.438, z, w, 0.12, 0.061, c)
            H(i * 0.429, -0.518, 0.338, 0.39, 0.137, 0.202, hair).rotation_euler.y = (
                i * 0.29
            )
        else:
            H(i * 0.462, -0.49, -0.428, 0.224, 0.064, 0.198, "452632")
            H(i * 0.544, -0.491, -0.322, 0.08, 0.05, 0.12, "452632")
        leg = obj("Step", None, r, (i * 0.2, 0, 0.897))
        feet.append(leg)
        box(leg, 0, 0, -0.398, 0.35, 0.391, 0.827, "6b1536" if g else "1c2234")
        box(leg, 0, -0.058, -0.794, 0.397, 0.58, 0.22, "321f2b")
        box(leg, 0, -0.346, -0.76, 0.39, 0.03, 0.041, gold if g else "875439")
        arm = obj("Upper arm", None, r, (i * 0.573, 0, 1.946))
        elbow = obj("Elbow", None, arm, (0, 0, -0.498))
        arms.append((arm, elbow))
        box(arm, 0, 0, -0.191, 0.31, 0.4, 0.615, fabric)
        box(arm, 0, 0, -0.369, 0.321, 0.41, 0.063, gold if g else "293955")
        box(elbow, 0, 0, -0.21, 0.273, 0.34, 0.49, skin if g else fabric)
        box(elbow, 0, 0, -0.53, 0.266, 0.347, 0.256, skin)
        box(elbow, -i * 0.115, -0.15, -0.457, 0.106, 0.138, 0.169, skin)
        for z in ([-0.21, -0.29, -0.364] if g else [-0.368]):
            box(elbow, 0, 0, z, 0.294, 0.357, 0.053, gold if g else pearl)
    mouth = obj("Smile", None, h, (0, -0.523, -0.314))
    box(mouth, 0, 0, 0, 0.203, 0.04, 0.058, "811836" if g else "642638")
    for i in (-1, 1):
        box(
            mouth, i * 0.111, 0, 0.029, 0.052, 0.037, 0.043, "811836" if g else "642638"
        )
    box(mouth, 0, -0.025, 0.013, 0.145, 0.023, 0.017, pearl)
    B(0, 0, 1.4, 0.854, 0.55, 1.39, fabric)
    B(0, 0, 2.101, 0.395, 0.434, 0.189, skin)
    if g:
        H(0, 0.472, 0.538, 0.84, 0.866, 0.733, hair)
        for a in np.arange(0, 2 * pi, 0.41):
            H(
                0.44 * cos(a),
                0.727,
                0.534 + 0.437 * sin(a),
                0.148,
                0.34,
                0.154,
                pearl if cos(a) > 0.04 else "ff6e65",
            )
        for i in range(5):
            H(
                -0.592,
                -0.411,
                0.53 - i * 0.093,
                0.125,
                0.233,
                0.121,
                "ef344e" if i % 2 else "fff1c1",
            )
        H(0, -0.529, 0.016, 0.065, 0.05, 0.067, "b71835")
        H(0, -0.56, 0.513, 0.04, 0.048, 0.36, gold)
        H(0, -0.57, 0.317, 0.123, 0.05, 0.127, gold).rotation_euler.y = 0.785
        H(0, -0.608, 0.317, 0.064, 0.04, 0.064, "28a1a3")
        for i in range(10):
            w = 1.36 - 0.055 * i
            B(
                0,
                0,
                0.255 + 0.103 * i,
                w,
                0.94 - i * 0.035,
                0.117,
                gold if i in (0, 2, 9) else "951234" if i % 2 else fabric,
            )
            if i in (1, 5, 8):
                for v in range(-3, 4):
                    B(
                        v * w * 0.129,
                        -0.477 + i * 0.0175,
                        0.255 + 0.103 * i,
                        0.05,
                        0.033,
                        0.049,
                        pearl,
                    ).rotation_euler.y = 0.78
        for q in range(-3, 4):
            B(q * 0.093, -0.303, 1.94 + q * q * 0.013, 0.103, 0.061, 0.068, gold)
        for x, c, w in [
            (0, "ee3652", 0.29),
            (0.142, gold, 0.038),
            (-0.142, gold, 0.038),
        ]:
            B(x, -0.363, 1.611, w, 0.094, 1.19, c).rotation_euler.y = -0.75
        B(0, 0.414, 1.482, 0.97, 0.205, 1.85, "78163b")
    else:
        for x, z, w, d, c in [
            (-0.339, 0.39, 0.51, 0.37, hair),
            (-0.487, 0.268, 0.207, 0.33, hair),
            (0.07, 0.574, 0.66, 0.29, hair),
            (0.29, 0.745, 0.59, 0.231, hair),
            (-0.18, 0.818, 0.59, 0.21, "372232"),
            (-0.461, 0.65, 0.414, 0.23, "362232"),
        ]:
            H(x, -0.156, z, w, 0.91, d, c)
        H(-0.377, -0.62, 0.616, 0.48, 0.034, 0.054, "5c3640").rotation_euler.y = -0.36
        H(0, -0.453, -0.534, 1.01, 0.23, 0.136, "422434")
        H(0, -0.528, -0.404, 0.465, 0.061, 0.05, "54303a")
        B(0, 0, 2.055, 0.73, 0.655, 0.178, "781d38")
        for i in [-1, 1]:
            B(i * 0.305, -0.329, 1.524, 0.147, 0.12, 1.18, "a9243b")
            B(i * 0.305, -0.405, 1.037, 0.15, 0.034, 0.048, gold)
            B(
                i * 0.198, -0.319, 1.869, 0.086, 0.111, 0.507, "344562"
            ).rotation_euler.y = (i * 0.52)
        for q in range(5):
            B(0, -0.293, 1.836 - 0.183 * q, 0.062, 0.039, 0.06, gold)
    cast.append((r, h, eyes, arms, feet, mouth))
for o in groups:
    o.bake()
actors = groups[:]
worlds = []


def build(k):
    random.seed(473 + k)
    U = random.uniform
    pick = random.choice
    w = obj("Court")

    def B(*args):
        return box(w, *args)

    # Broad river, stepped ghats and arcades
    for x in range(-10, 11):
        for y in range(-7, 10):
            B(
                x * 2.4,
                y * 2.4,
                -0.53,
                2.41,
                2.41,
                0.22,
                "254462" if k != 0 else "994664",
            )
    for i in range(490):
        B(
            U(-13, 13),
            U(-8, 12),
            -0.41,
            U(0.13, 1.04),
            0.066,
            0.025,
            pick(["fe9975", "a187a1", "608ba4", "457193"]),
        )
    for i in range(-21, 22):
        x = i * 1.04
        y = U(11, 14)
        z = U(0.8, 3.46)
        B(x, y, z - 2, 1.12, 1.53, 4, "271936")
        for q in range(4):
            B(x, y, z + 0.15 * q, 1.24 - 0.22 * q, 1.57 - 0.231 * q, 0.179, "502038")
        for m in [-0.32, 0, 0.32]:
            for n in range(4):
                if U(0, 1) < 0.5:
                    B(
                        x + m,
                        y - 0.786,
                        z - 0.29 - n * 0.52,
                        0.124,
                        0.045,
                        0.236,
                        "ffba68",
                    )
    for x in [-7.6, -4.6, 4.6, 7.6]:
        y = 8.8
        for z, d, h, c in [
            (1.96, 1.62, 5, "56304e"),
            (4.48, 2.03, 0.26, "ac4e43"),
            (5.86, 2.2, 0.27, "ac4e43"),
            (7.24, 0.075, 1.26, gold),
        ]:
            B(x, y, z, d, d, h, c)
        for m in [-0.67, 0.67]:
            for n in [-0.67, 0.67]:
                B(x + m, y + n, 5.1, 0.15, 0.15, 1.33, "a35c5f")
        for j in range(7):
            d = 1.88 - 0.236 * j
            B(x, y, 6.09 + 0.147 * j, d, d, 0.177, "e38855" if j % 2 else "ba5347")
        for z in [1, 2.52, 3.91, 5.04]:
            B(x, y - 0.836, z, 0.334, 0.113, 0.63, "ffc368")
            B(x, y - 0.84, z + 0.356, 0.189, 0.086, 0.19, "ffdb88")
    for x in range(-9, 10):
        for y in range(-9, 10):
            if (
                (k == 0 and abs(y) > 2)
                or (k == 1 and x * x + y * y > 21)
                or (k == 2 and abs(x) > 3)
                or (k == 3 and x * x + y * y > 32)
            ):
                continue
            B(
                x,
                y,
                -0.239,
                0.997,
                0.997,
                0.471,
                pick(
                    [
                        ["7c4047", "844953"],
                        ["513059", "452952"],
                        ["263656", "283657"],
                        ["4c2242", "542340"],
                    ][k]
                ),
            )
            for m in [-0.48, 0.48]:
                B(
                    x + m,
                    y,
                    0,
                    0.012,
                    0.98,
                    0.009,
                    "d88954" if abs(x) == 2 else "825467",
                )
            B(x, y, 0.001, 0.084, 0.084, 0.012, "cc8555").rotation_euler.y = 0
    if k in (1, 3):
        for i in range(20):
            a = pi * i / 10
            for j in range(12):
                b = a + 0.112 * sin(j * pi / 11)
                r = 1.32 + j * 0.226
                for f in [-1, 1]:
                    B(
                        r * cos(a + f * (b - a)),
                        r * sin(a + f * (b - a)),
                        0.014,
                        0.106,
                        0.106,
                        0.024,
                        "ffbe58" if i % 2 else "e44055",
                    )
    if k == 2:
        for side in (-1, 1):
            for i in range(-6, 7):
                x = side * 3.35
                y = 1.66 * i
                B(x, y, 2.92, 0.42, 0.47, 6.33, "712743")
                for z, d in [
                    (0, 0.88),
                    (0.42, 0.65),
                    (4.29, 0.63),
                    (4.67, 0.84),
                    (5.04, 1.2),
                ]:
                    B(x, y, z, d, 0.67, 0.249, "ca7151")
                B(x * 0.82, y, 3.81, 0.06, 0.067, 1.79, gold)
                B(x * 0.82, y, 3.02, 0.35, 0.33, 0.544, "ffee93")
                for z in (2.7, 3.33):
                    B(x * 0.82, y, z, 0.41, 0.41, 0.106, "e58b43")
    for i in range(-14, 15):
        x = i * 0.59
        y = 2.47 if k == 0 else 4.66
        if k != 2:
            B(x, y, 0.57, 0.64, 0.09, 0.092, "ce7758")
            B(x, y, 0.235, 0.161, 0.166, 0.68, "784055")
            if not i % 3:
                B(x, y, 0.751, 0.42, 0.44, 0.15, "b85232")
                B(x, y, 0.902, 0.123, 0.122, 0.184, "ffed95")
        if k == 3 or k == 1:
            B(x, y + 1, 4.17 + 0.052 * x * x, 0.077, 0.074, 0.148, "ffde78")
    w.bake()
    worlds.append(w.data)


for k in range(4):
    build(k)
random.seed(7)
motes = [
    (random.random(), random.random(), random.random(), random.random())
    for _ in range(145)
]
energy = np.full(1730, 0.15)
skies = []
shade = Image.new("RGBA", (1, 1280))
for y in range(1280):
    shade.putpixel((0, y), (19, 7, 36, int(138 * ease((520 - y) / 302))))
shade = shade.resize((720, 1280))
for top, mid, end in [
    ("2e143c", "a34062", "ffc364"),
    ("0b102f", "383871", "fd8e63"),
    ("050c24", "1a3462", "ec7782"),
    ("1a103f", "6c215b", "ff9164"),
]:
    Y = np.arange(1280)
    skies.append(
        np.tile(
            np.stack(
                [
                    np.interp(Y, [0, 440, 850], v)
                    for v in zip(*map(rgb, [top, mid, end]))
                ],
                axis=1,
            )[:, None, :],
            (1, 720, 1),
        ).astype("uint8")
    )


# Build the glyphs from Hindi text shaped before voxelization.
@lru_cache(None)
def letters(word, color):
    font = ImageFont.truetype("NotoSansDevanagari-Bold.ttf", 151)
    m = Image.new("L", (2200, 400))
    ImageDraw.Draw(m).text((80, 40), word, font=font, fill=255, stroke_width=1)
    m = m.crop(m.getbbox())
    m = m.resize((round(m.width / 5), round(m.height / 5)), Image.Resampling.LANCZOS)
    mask = np.asarray(m) > 108
    rows = []
    rng = random.Random(37)
    for y, row in enumerate(mask):
        edges = np.where(np.diff(np.r_[False, row, False]))[0]
        for l, r in edges.reshape(-1, 2):
            for i in range(l, r, 3):
                width = min(3, r - i)
                rows.append(
                    [
                        i + width * 0.5 - m.width / 2,
                        0,
                        m.height / 2 - y,
                        width * 0.505,
                        0,
                        0,
                        0,
                        2.3,
                        0,
                        0,
                        0,
                        0.513,
                        *[v * rng.uniform(0.94, 1.065) for v in rgb(color)],
                    ]
                )
    return np.array(rows), m.width, m.height


def title(word, color, age, remaining, yp, limit, bank, fly=False):
    base, wid, hi = letters(word, color)
    if age < 0:
        return
    blocks = base.copy()
    fraction = blocks[:, 0] / wid + 0.5
    enter = np.clip((age - 0.17 * fraction) / 0.235, 0, 1)
    leave = ease(1 - remaining / 0.37)
    blocks = blocks[enter > 0]
    enter = enter[enter > 0]
    if not len(blocks):
        return
    blocks[:, 2] -= hi * (1 - enter) ** 2
    blocks[:, 1] += wid * 0.34 * (1 - enter) ** 2
    blocks[:, 2] += 1.25 * np.sin(enter * pi)
    depth = 5.7 * (1 - (0.85 if fly else 0.16) * leave)
    pos = (
        eye
        + forward * depth
        + up * ((640 - yp + leave * (320 if fly else 80)) * 5.7 / focal)
        + right * 0.17 * sin(age * 2)
    )
    m = np.stack([right, forward, up], axis=1) @ rot(
        -0.105, 0.058 * cos(age * 2) + bank, -0.24 * sin(age * 1.6) - 0.38 * leave
    )
    size = min(limit / wid, 132 / hi) * 5.7 / focal * (1 + 0.06 * sin(age * 2.15))
    blocks[:, :12] = (blocks[:, :12].reshape(-1, 3) @ m.T * size).reshape(-1, 12)
    blocks[:, :3] += pos
    data.append(blocks)


def deco(x, y, z, size, color):
    return [x, y, z, size, 0, 0, 0, size, 0, 0, 0, size, *rgb(color)]


# A gold plume with a turquoise eye
plume = []
for i in range(23):
    z = (i - 10) * 0.052
    for j in range(-6, 7):
        if j and (i < 5 or abs(j) > 5.7 * sin(pi * (i - 4) / 19) ** 0.76):
            continue
        r = (j / 3.35) ** 2 + ((i - 16) / 4.2) ** 2
        c = (
            "162350"
            if r < 0.21
            else (
                "07cbd0"
                if r < 0.69
                else (
                    "ffd14e"
                    if r < 1.26
                    else "fff8bd" if not j else ("ffae3e" if i % 2 else "ee693a")
                )
            )
        )
        plume.append(deco(0.044 * j + 0.104 * z * z, 0, z + 0.021 * abs(j), 0.027, c))
plume = np.array(plume)
cues = []  # Assigned by render.py before rendering.
cuts = [
    0,
    2.78,
    5.96,
    8.88,
    11.96,
    14.16,
    17.44,
    20.74,
    23.22,
    26.57,
    28.64,
    31.16,
    34.6,
]


def frame(f):
    global eye, forward, up, right, focal, data
    t = f / 30
    idx = sum(t >= s[0] for s in cues) - 1
    start, second, line, line2 = cues[idx]
    end = cues[idx + 1][0]
    j = sum(t >= s for s in cuts) - 1
    p = (t - cuts[j]) / (cuts[j + 1] - cuts[j])
    u = ease(p)
    beat = sin((t - 0.58) * 2 * pi / 0.848)
    pulse = np.clip((energy[min(len(energy) - 1, int(t * 50))] - 0.085) * 5.3, 0, 1)
    k = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3][j]
    tx = cy = 0
    tz = 2.82
    w = 4.75
    height = 2.6
    angle = 0.21 * sin(t)
    tilt = roll = 0
    dist = 1.12
    look = 0.28
    reach = shy = hold = run = lift = 0
    if j == 0:
        angle = -0.66 + 0.84 * u
        w = 8.2 - 3.79 * u
        height = 5.52 - 3.35 * u
        roll = 0.13 * sin(pi * p)
        lift = 0.91
        dist = 1.44 - 0.39 * u
    elif j == 1:
        tx = -1.16
        angle = -0.3 + 0.4 * p
        w = 3.02 - 0.45 * u
        tz = 2.73
        shy = u
        roll = 0.07 * sin(2 * pi * p)
        reach = 0.58 * u
    elif j == 2:
        tx = 1.16
        angle = 0.3 - 0.51 * u
        w = 2.58 + 0.8 * p
        look = 0.23
        reach = 0.75
        shy = 1 - u
    elif j == 3:
        angle = -0.08 + 2 * pi * u
        tilt = 1.38 * sin(pi * p)
        w = 5.03 + 4.05 * sin(pi * p)
        tz = 2.58 - 0.96 * sin(pi * p)
        roll = 0.24 * sin(p * 2 * pi)
        dist = 1.14 + 0.59 * sin(pi * p)
        reach = 0.62
    elif j == 4:
        w = 4.55 - 1.15 * u
        tz = 2.51 - 0.45 * u
        angle = 0.44 - 0.83 * p
        reach = 0.63 + 0.37 * u
        dist = 1.07 - 0.18 * u
        shy = u
    elif j == 5:
        w = 3.82 + 1.17 * p
        tz = 2.12 + 0.58 * u
        angle = -0.39 + 0.77 * u
        reach = 1
        dist = 0.89
        lift = u
        shy = 1 - u
    elif j == 6:
        cy = 5.49 - 6.44 * p
        run = 1
        angle = 0.22 * cos(pi * p)
        height = 1.52 + 2.84 * u
        w = 5.7 - 0.58 * p
        roll = 0.105 * sin(2 * pi * p)
        look = 0.17
    elif j == 7:
        tx = -1.16
        angle = -0.27 + 0.42 * p
        w = 2.71 + 0.52 * p
        reach = 0.45
        look = 0.42
        shy = 0.64 * u
    elif j == 8:
        dist = 1.19 + 0.74 * u
        angle = -0.16 + 0.42 * p
        w = 5.54 + 1.14 * u
        height = 2.42 + 4.46 * u
        shy = 0.8
        roll = -0.13 * sin(p * pi)
        look = 0.59
    elif j == 9:
        tx = 1.18
        angle = 0.27 - 0.4 * p
        w = 3.25 - 0.56 * u
        shy = 1 - u
        reach = u * 0.46
        look = 0.25
    elif j == 10:
        dist = 1.62 - 0.73 * u
        angle = -0.52 + 0.96 * u
        w = 5.58 - 1.58 * u
        reach = u
        look = 0.41
        tilt = 0.34 * sin(p * pi)
    else:
        hold = ease(p * 1.76)
        dist = 0.89 - 0.319 * hold
        reach = 1
        angle = 0.44 - 0.92 * u
        tz = 2.71
        w = 4 - 0.55 * hold + 6.77 * ease((p - 0.61) / 0.39)
        height = 2.98 + 5.63 * ease((p - 0.62) / 0.38)
        roll = 0.07 * sin(p * pi)
    walk = sin(2 * pi * t / 0.848) * (
        run if run else 0.59 * sin(pi * p) if j in [0, 3, 8, 10] else 0
    )
    for n, (r, h, eyes, arms, feet, mouth) in enumerate(cast):
        s = n * 2 - 1
        reachNow = reach
        if j in (1, 2, 7, 9):
            reachNow = reach + 0.32 * sin(p * pi)
        r.loc = (
            s * dist,
            cy + s * 0.414 * hold,
            0.016 + 0.117 * abs(walk) + 0.011 * beat,
        )
        r.r = (-0.14 * run, -s * 0.025 * hold, -s * (0.14 + 0.32 * reach + 0.76 * hold))
        h.r = (
            0.24 * shy - 0.19 * lift + 0.048 * cos(t * 3 + s),
            s * (0.037 + 0.064 * sin(2 * t + s) + 0.08 * hold),
            -s * (look - 0.29 * reach + 0.091 * sin(2 * t + s)),
        )
        for i, (lid, iris, brow) in zip([-1, 1], eyes):
            lid.scale = (
                1,
                1,
                max(
                    0.06,
                    (1 - 0.95 * max(0, 1 - abs((t + 0.37 * s) % 3.18 - 1.31) / 0.121))
                    * (1 - hold),
                ),
            )
            iris.loc = (-s * 0.034 + 0.019 * sin(3 * t), 0, 0.016 * (lift - shy))
            brow.r = (0, i * (0.052 + 0.31 * shy - 0.16 * lift + 0.064 * sin(4 * t)), 0)
            brow.loc = (
                0.287 * i,
                -0.532,
                0.15 + 0.049 * lift + 0.028 * sin(2.4 * t + s + i),
            )
        for i, leg in zip([-1, 1], feet):
            leg.r = (-i * 0.76 * walk, 0.12 * i * walk * (1 - run), 0)
            leg.loc = (i * 0.2, 0, 0.895 + 0.081 * max(0, i * walk))
        for i, (a, e) in zip([-1, 1], arms):
            inner = i == -s
            v = (reachNow if inner else 0.055) * (1 - hold) + hold * (
                0.79 if inner else 1
            )
            a.r = (
                -0.046 - 1.13 * v + 0.65 * i * walk + 0.058 * sin(3 * t + s),
                -i * (0.146 + 0.15 * sin(2 * t) * v),
                -s * 0.32 * v,
            )
            e.r = (
                -0.08 - 0.72 * v - 0.69 * run - 0.27 * v * sin(2.4 * t) - 0.29 * hold,
                -i * 0.045,
                0,
            )
        mouth.scale = (
            1,
            1,
            1 + (n == 1) * pulse * 1.36 * (0.5 + 0.5 * sin(21 * t)) * (1 - hold),
        )
    solids = [g.get() for g in actors]
    # Project the animated silhouettes onto the floor.
    shadows = np.concatenate(solids).copy()
    M = np.array([[1, 0, 0.21 * cos(0.64 * t)], [0, 1, 0.27], [0, 0, 0.001]])
    shadows[:, :12] = (shadows[:, :12].reshape(-1, 3) @ M.T).reshape(-1, 12)
    shadows[:, 2] += 0.033
    shadows[:, 12:] = [32, 17, 41]
    data = [worlds[k], shadows] + solids

    def path(a):
        x = 0.12 * sin(a * 4)
        y = cy - 0.99
        z = 2.04 + 0.08 * cos(5 * a)
        if j == 0:
            x = 1.94 * sin(a * 2.21)
            z = 3.46 + 0.27 * sin(4 * a)
            y = -0.02
        if j in [1, 7]:
            x = -0.59 + 0.12 * sin(a * 3)
            z = 1.95 + 0.08 * beat
        if j in [2, 9]:
            x = 0.55 + 0.11 * sin(a * 3)
            z = 1.98 + 0.14 * cos(a * 3)
        if j == 3:
            x = 1.95 * sin(a * 3.23)
            y = 1.95 * cos(a * 3.23)
            z = 2.42 + 0.64 * sin(a * 3)
        if j == 5:
            z += 1.14 * ease((a - 14.76) / 1.68)
            y += 0.84 * u
        if j == 6:
            x = 0.58 * sin(a * 3)
            z = 1.62 + 0.33 * sin(a * 4)
            y -= 0.45
        if j == 8:
            x = 2.65 * sin(a * 2.31)
            z = 3.36 + 0.37 * sin(a * 3)
            y = 0.12
        if j == 11:
            x = 1.84 * cos(3 * a)
            y = 1.65 * sin(3 * a)
            z = 0.97 + 0.88 * ease((a - 31.5) / 2)
        return np.array([x, y, z])

    pos = path(t)
    feather = plume.copy()
    mat = rot(0.22 * cos(3 * t), 0.91 * sin(2.8 * t), 0.5 * sin(4 * t)) * (
        0.66 if j in (1, 2, 4, 7, 9, 10) else 0.92
    )
    feather[:, :12] = (feather[:, :12].reshape(-1, 3) @ mat.T).reshape(-1, 12)
    feather[:, :3] += pos
    data.append(feather)
    data.append(
        np.array(
            [
                deco(
                    *(
                        path(t - m * 0.018)
                        + np.array([0.041 * sin(m * 4), 0.061 * cos(m * 3), -0.008 * m])
                    ),
                    0.026 * (1 - m / 32),
                    "ffdc87"
                )
                for m in range(1, 31)
            ]
        )
    )
    focal = 1220
    pitch = tilt + math.atan2(height - tz, focal * w / 720) * (1 - tilt / 1.57)
    forward = np.array([-sin(angle) * cos(pitch), cos(angle) * cos(pitch), -sin(pitch)])
    eye = np.array([tx, cy, tz]) - forward * (focal * w / 720)
    right = np.array([cos(angle), sin(angle), 0])
    up = np.cross(right, forward)
    right, up = right * cos(roll) + up * sin(roll), up * cos(roll) - right * sin(roll)
    camera = np.array([eye, right, up, forward, pos], dtype="f")
    fog = np.array(
        [[121, 71, 127], [77, 57, 117], [53, 57, 103], [118, 47, 96]][k], dtype="f"
    )
    back = Image.fromarray(skies[k])
    d = ImageDraw.Draw(back)
    for x, y, z, a in motes:
        xx = (x * 720 - angle * 154) % 720
        yy = y * 720
        r = 1 + int(1.13 + sin(a * 6 + t * 2))
        d.rectangle((xx - r, yy - r, xx + r, yy + r), fill="#ffebb1")
    x = 549 - 78 * angle if k != 0 else 152 + 404 * ease(t / 8.88)
    y = 434 + 38 * cos(0.74 * t)
    for q in range(-12, 13):
        b = int(math.sqrt(99**2 - (q * 8) ** 2) / 8) * 8
        d.rectangle(
            (x - b, y + q * 8, x + b, y + q * 8 + 8),
            fill="#ffbb57" if k == 0 and t < 2.78 else "#fff1bf",
        )
    arr = np.array(back)
    buf = np.ascontiguousarray(np.concatenate(data), dtype="f")
    draw(
        arr.ctypes.data,
        buf.ctypes.data,
        len(buf),
        camera.ctypes.data,
        focal,
        fog.ctypes.data,
    )
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    for n, (x, y, z, a) in enumerate(motes[:68]):
        xx = (x * 720 + 63 * sin(a * 7 + t * 0.82) - angle * 370 * z) % 720
        yy = (y * 1280 + (1 if k == 0 else -1) * t * (35 + 80 * z)) % 1280
        if 128 < xx < 590 and 481 < yy < 980:
            continue
        r = 1 + int(z * z * 7)
        if k == 0 or k == 3:
            s = t * 2 + x * 7
            b = r * (0.5 + abs(cos(s)))
            d.polygon(
                [
                    (xx + b * cos(s), yy + b * sin(s)),
                    (xx - r * sin(s), yy + r * cos(s)),
                    (xx - b * cos(s), yy - b * sin(s)),
                    (xx + r * sin(s), yy - r * cos(s)),
                ],
                fill=["#ffbb4a", "#ff7644", "#ff5776"][n % 3],
            )
        elif k == 2 and n % 4 == 0:
            d.rectangle(
                (xx - r * 2, yy - r * 3, xx + r * 2, yy + r * 3), fill="#ff933a"
            )
            d.rectangle((xx - r, yy - r * 2, xx + r, yy + r * 2), fill="#ffef8b")
        else:
            d.rectangle((xx - r, yy - r, xx + r, yy + r), fill="#ffdf80")
    im.paste(shade, (0, 0), shade)
    data = []
    for ii, word in enumerate([line, line2]):
        if not word:
            continue
        age = t - (second if ii else start)
        yy = (164 + 165 * ii if line2 else 248) + 12 * sin(t * 2)
        color = (
            ("ff5576" if idx in (1, 4, 5, 7, 8) or idx == 8 else "ffcb66")
            if ii or idx == 8
            else "fff4db"
        )
        title(
            word,
            color,
            age + 0.135,
            end - t,
            yy,
            531,
            0.043 * sin(2 * t),
            idx in (1, 3, 5, 7),
        )
    if data:
        arr = np.array(im)
        buf = np.ascontiguousarray(np.concatenate(data), dtype="f")
        fog[:] = -1
        draw(
            arr.ctypes.data,
            buf.ctypes.data,
            len(buf),
            camera.ctypes.data,
            focal,
            fog.ctypes.data,
        )
        im = Image.fromarray(arr)
    small = im.resize((144, 256), Image.Resampling.BILINEAR)
    glow = small.point(lambda x: max(0, x - 181) * 2).filter(
        ImageFilter.GaussianBlur(3)
    )
    im = ImageChops.add(im, glow.resize(im.size, Image.Resampling.BILINEAR))
    if t > 34.11:
        im = Image.blend(
            im, Image.new("RGB", im.size, "#120d21"), ease((t - 34.11) / 0.49)
        )
    return im

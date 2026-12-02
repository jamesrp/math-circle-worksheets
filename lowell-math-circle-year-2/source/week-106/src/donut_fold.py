# Draws the first donut board of 2-5 Problem 12 (four stripes) folded into a donut:
# figs/d_fold_torus.png (a line drawing found by ray marching, so hidden lines are right)
# and figs/d_fold.tex (flat board -> tube -> donut, with the stripe numbers placed by projection).
# Gluing B (top to bottom) rolls the board into a tube whose rings are the stripes;
# gluing A (the tube's two ends) closes it into a donut cut into four slices, 1, 2, 3, 4 around the hole.
import numpy as np
from PIL import Image

R, r, e = 2.0, 0.85, np.radians(38)
W = 1400
XH, span = 3.0, 2.5
H = int(W * span / XH)
xs = np.linspace(-XH, XH, W)
ys = np.linspace(span, -span, H)
SX, SY = np.meshgrid(xs, ys)
d = np.array([0.0, np.cos(e), -np.sin(e)])     # looking toward +Y and down
up = np.array([0.0, np.sin(e), np.cos(e)])
right = np.array([1.0, 0.0, 0.0])
O = SX[..., None] * right + SY[..., None] * up - 10 * d
t = np.zeros((H, W))
hit = np.zeros((H, W), bool)
for _ in range(200):
    P = O + t[..., None] * d
    q = np.sqrt(P[..., 0] ** 2 + P[..., 1] ** 2) - R
    s = np.sqrt(q ** 2 + P[..., 2] ** 2) - r
    hit |= s < 1e-4
    t = np.where(hit, t, t + s)
P = O + t[..., None] * d
u = np.degrees(np.arctan2(P[..., 1], P[..., 0])) % 360
sec = np.where(hit, ((u - 135) % 360 // 90).astype(int), -1)   # 0: left, 1: front, 2: right, 3: back
depth = np.where(hit, t, 99.0)
edge = np.zeros((H, W), bool)
for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a, b = sec, np.roll(np.roll(sec, dy, 0), dx, 1)
    da, db = depth, np.roll(np.roll(depth, dy, 0), dx, 1)
    edge |= (a != b) | ((np.abs(da - db) > 0.25) & hit)
k = 3
thick = edge.copy()
for dy in range(-k, k + 1):
    for dx in range(-k, k + 1):
        if dy * dy + dx * dx <= k * k:
            thick |= np.roll(np.roll(edge, dy, 0), dx, 1)
# light shading so the donut reads as solid; prints as pale gray
c = np.sqrt(P[..., 0] ** 2 + P[..., 1] ** 2)
n = np.stack([(P[..., 0] / np.maximum(c, 1e-9)) * (c - R), (P[..., 1] / np.maximum(c, 1e-9)) * (c - R), P[..., 2]], -1) / r
light = np.array([-0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
shade = np.clip((n * light).sum(-1), 0, 1)
img = np.where(hit, 205 + 50 * shade, 255)
img = np.where(thick, 0, img)
Image.fromarray(img.astype(np.uint8)).save('figs/d_fold_torus.png')

def proj(p):
    p = np.array(p)
    return (p @ right, p @ up)
labels = []
for i, uc in enumerate((180, 270, 0, 90)):
    a = np.radians(uc)
    v = np.radians(70)   # on top of the tube, toward the viewer
    p = ((R + r * np.cos(v)) * np.cos(a), (R + r * np.cos(v)) * np.sin(a), r * np.sin(v))
    x, y = proj(p)
    labels.append((i + 1, (x + XH) / (2 * XH), (y + span) / (2 * span)))
width = 5.0
hgt = width * H / W
nodes = '\n'.join(r'\node at (%.3f,%.3f) {\large %d};' % (fx * width, fy * hgt, k) for k, fx, fy in labels)
board = r'''\begin{tikzpicture}[line join=round,scale=0.46]
\draw[very thick] (1.3,0) -- (1.3,5.2); \draw[very thick] (2.6,0) -- (2.6,5.2); \draw[very thick] (3.9,0) -- (3.9,5.2);
\foreach \i/\x in {1/0.65,2/1.95,3/3.25,4/4.55} \node at (\x,2.6) {\small \i};
\draw[very thick] (0,0) rectangle (5.2,5.2);
\node at (-0.5,2.6) {\small\bfseries A}; \node at (5.7,2.6) {\small\bfseries A};
\node at (2.6,-0.5) {\small\bfseries B}; \node at (2.6,5.7) {\small\bfseries B};
\end{tikzpicture}'''
tube = r'''\begin{tikzpicture}[line join=round,very thick]
\draw (0,0.65) -- (4,0.65); \draw (0,-0.65) -- (4,-0.65);
\draw (0,0) ellipse (0.25 and 0.65);
\foreach \x in {1,2,3} {\draw (\x,0.65) arc (90:270:0.25 and 0.65); \draw[thin,dashed] (\x,-0.65) arc (-90:90:0.25 and 0.65);}
\draw (4,0.65) arc (90:270:0.25 and 0.65); \draw[thin,dashed] (4,-0.65) arc (-90:90:0.25 and 0.65);
\foreach \i/\x in {1/0.6,2/1.6,3/2.6,4/3.6} \node at (\x,0) {\small \i};
\node at (-0.55,0) {\small\bfseries A}; \node at (4.5,0) {\small\bfseries A};
\end{tikzpicture}'''
donut = r'''\begin{tikzpicture}
\node[anchor=south west,inner sep=0] at (0,0) {\includegraphics[width=%.1fcm]{figs/d_fold_torus.png}};
%s
\end{tikzpicture}''' % (width, nodes)
arrow = lambda s: r'\raisebox{0.9cm}{\begin{tabular}{c}\small %s\\[-2pt]$\longrightarrow$\end{tabular}}' % s
fig = r'\raisebox{0.15cm}{%s}\,%s\,\raisebox{0.55cm}{%s}\,%s\,%s' % (board, arrow('glue B'), tube, arrow('glue A'), donut)
open('figs/d_fold.tex', 'w').write(fig + '\n')
print(labels)

# 模版3「格子海报」（草稿）：6×7 浅色网格 + 少数红格 + 一格一个大字 + 闲置抠图随机落格、跨格线
# 用法：python3 tools_grid.py OUT_DIR CODE1,CODE2,... [--seed 7] [--words "宜家专场|现在预订"] [--reds 3] [--noprice]
import sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

repo = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
args = sys.argv[2:]
def opt(name, default):
    if name in args:
        k = args.index(name); v = args[k + 1]; del args[k:k + 2]; return v
    return default
seed = int(opt('--seed', '7'))
words = opt('--words', '宜家专场|现在预订').split('|')
nred = int(opt('--reds', '3'))  # 红格数量，只放在物品身后，不单独占空格
noprice = '--noprice' in args
if noprice: args.remove('--noprice')
codes = args[0].split(',')
data = json.load(open(os.path.join(repo, 'items.json')))
items = {i['code']: i for i in data['items']}

S = 2; W, H = 1080 * S, 1440 * S
RED = (255, 36, 66); CELL = (214, 228, 245); INK = (34, 34, 38)
FC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FS = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
F = lambda f, sz: ImageFont.truetype(f, int(sz * S), index=2 if f == FC else 0)
img = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(img)

COLS, ROWS = 6, 7
X0, Y0, CS, GAP = 60, 196, 156, 4.8          # 网格左上角、格子边长、格缝
def box(r, c, h=1, w=1):
    x = X0 + c * (CS + GAP); y = Y0 + r * (CS + GAP)
    return (x * S, y * S, (x + w * CS + (w - 1) * GAP) * S, (y + h * CS + (h - 1) * GAP) * S)

# 大字路线：第一组从左上往右下走，第二组沿右边往下拐
path1 = [(0, 1), (0, 2), (1, 2), (1, 3)]
path2 = [(3, 5), (4, 5), (5, 5), (6, 5)]
paths = [path1, path2]
chars = {}
for wd, p in zip(words, paths):
    for ch, rc in zip(wd, p): chars[rc] = ch
text_cells = {(2, 3), (2, 4), (2, 5)}       # 英文小标语占的格子
rng = random.Random(seed)
free = [(r, c) for r in range(ROWS) for c in range(COLS) if (r, c) not in chars and (r, c) not in text_cells]
reds = set()

# 物品：大件先放，随机找一块全空的位置
SPAN = {'F02': (2, 2), 'F03': (2, 1), 'H10': (2, 1)}
order = sorted(codes, key=lambda k: -SPAN.get(k, (1, 1))[0] * SPAN.get(k, (1, 1))[1])
used = set(chars) | text_cells; placed = []; itemcells = set()
def near(r, c, h, w):  # 周围一圈有没有别的物品（让物品分散）
    return any((r + i, c + j) in itemcells for i in range(-1, h + 1) for j in range(-1, w + 1))
for k in order:
    h, w = SPAN.get(k, (1, 1))
    spots = [(r, c) for r in range(ROWS - h + 1) for c in range(COLS - w + 1)
             if all((r + i, c + j) not in used for i in range(h) for j in range(w))]
    if not spots: print('放不下', k); continue
    roomy = [p for p in spots if not near(p[0], p[1], h, w)]
    r, c = rng.choice(roomy or spots)
    for i in range(h):
        for j in range(w): used.add((r + i, c + j)); itemcells.add((r + i, c + j))
    placed.append((k, r, c, h, w))

# 红格：随机挑几件物品，把它们脚下的一格涂红，红色只当物品的背景
def reddish(k):  # 本身是红色的物品（如红置物架）放红格上会糊掉，跳过
    import numpy as np
    a = np.asarray(Image.open(os.path.join(repo, 'img', 'cut', k + '.png')).convert('RGBA')).astype(int)
    m = a[:, :, 3] > 128; r_, g_, b_ = (a[:, :, i][m].mean() for i in range(3))
    return r_ > g_ + 40 and r_ > b_ + 40
cand = [p for p in placed if not reddish(p[0])]
for k, r, c, h, w in rng.sample(cand, min(nred, len(cand))):
    reds.add((r + h - 1, c + w - 1) if w > 1 and rng.random() < .5 else (r + h - 1, c))
# 画格子
for r in range(ROWS):
    for c in range(COLS):
        d.rectangle(box(r, c), fill=RED if (r, c) in reds else CELL)
fz = F(FC, 112)
for (r, c), ch in chars.items():
    x0, y0, x1, y1 = box(r, c); d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 4 * S), ch, font=fz, fill=RED, anchor='mm')
x0, y0, _, _ = box(2, 3)
d.multiline_text((x0 + 10 * S, y0 + 16 * S), 'IKEA pieces from a\ngraduate moving home.\nPre-order now,\npick up from 1/20.', font=F(FB, 30), fill=RED, spacing=4 * S)

lab = F(FS, 19)
for k, r, c, h, w in sorted(placed, key=lambda t: t[1]):
    im = Image.open(os.path.join(repo, 'img', 'cut', k + '.png'))
    x0, y0, x1, y1 = box(r, c, h, w); bw, bh = x1 - x0, y1 - y0
    capped = any((r - 1, c + j) in chars or (r - 1, c + j) in text_cells for j in range(w))  # 上面是字就不许往上探
    sc = min(bw * 1.08 / im.width, bh * (0.96 if capped else 1.12) / im.height)   # 比格子大一点，故意压住格线
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    dx = rng.uniform(-0.08, 0.08) * bw; dy = 0 if capped else rng.uniform(-0.12, 0.02) * bh
    px = int((x0 + x1) / 2 - im.width / 2 + dx); py = int(y1 - im.height + dy)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([px + im.width * .15, py + im.height - 10 * S, px + im.width * .85, py + im.height + 8 * S], fill=60)
    img.paste((90, 100, 120), (0, 0), sh.filter(ImageFilter.GaussianBlur(6 * S)))
    img.paste(im, (px, py), im)
for k, r, c, h, w in ([] if noprice else placed):  # 价签最后画，不会被别的物品盖住
    x0, y0, x1, y1 = box(r, c, h, w)
    p = items[k].get('price') or 0
    t = f"{k} · {'FREE' if not p else '$' + str(p)}"
    on_red = (r + h - 1, c) in reds
    tb = d.textbbox((x0 + 8 * S, y1 - 8 * S), t, font=lab, anchor='ld')  # 价签：同色底小牌子，压在物品上也看得清
    d.rectangle((tb[0] - 6 * S, tb[1] - 4 * S, tb[2] + 6 * S, tb[3] + 4 * S), fill=RED if on_red else CELL)
    d.text((x0 + 8 * S, y1 - 8 * S), t, font=lab, fill='white' if on_red else RED, anchor='ld')

# 上下小字
fc = F(FC, 22); fcb = F(FC, 26)
d.multiline_text((60 * S, 48 * S), '毕业回国闲置\n宜家专场 · ' + str(len(codes)) + ' 件', font=fcb, fill=RED, spacing=6 * S)
d.multiline_text((420 * S, 48 * S), 'Move-out sale\nJersey City, NJ 07306', font=F(FS, 22), fill=RED, spacing=6 * S)
d.multiline_text((1020 * S, 48 * S), '现在付定金预订\n1/20 起取货', font=fc, fill=RED, spacing=6 * S, align='right', anchor='ra')
yb = Y0 + ROWS * (CS + GAP) + 10
cols = [('自提地点', 'JSQ PATH 站附近'), ('联系', '小红书 9491806204'), ('取货', '1/20 起 · 1/27 前')]
for n, (a, b) in enumerate(cols):
    x = 60 + n * 330
    d.line([(x * S, yb * S), ((x + 300) * S, yb * S)], fill=RED, width=2 * S)
    d.text((x * S, (yb + 12) * S), a, font=F(FC, 18), fill=RED)
    d.text((x * S, (yb + 40) * S), b, font=F(FC, 26), fill=RED)

img.resize((1080, 1440), Image.LANCZOS).save(os.path.join(out, 'grid.png'))
print('grid.png', [p[0] for p in placed], 'seed', seed)

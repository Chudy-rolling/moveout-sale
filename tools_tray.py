# 模版2「白卡陈列」：斜放的白色条纹卡片当底座，上面按网格摆闲置抠图，底部大字。
# 用法：python3 tools_tray.py OUT_DIR [CODE1,CODE2,...] [--title "MOVE OUT|SALE|1/27"] [--date "12 / 2026"]
#        [--top "第一行|第二行|第三行"]（中上小字） [--note "右下小字"] [--tl "IKEA|宜家专场|完整清单见网站"]（左上角，第一行英文会放大）
# 横版（网站顶部海报入口）：加 --wide，出 tray-wide.png，存成 img/poster-xxx-wide.jpg 并写进 items.json 的 shop.poster
# 预告版：--title "PRE-ORDER|NOW|1/20" --tl "IKEA|宜家专场|完整清单见网站" --top "毕业回国闲置|JSQ 自提|Jersey City, NJ 07306" --date "" --note "现在付定金预订 · 1/20 起取货" --big F02
#   不给编号就用 items.json 的 shop.trayPicks，没有就取在售里有实拍图、价格最高的 9 件
#   抠图缓存在 img/cut/CODE.png；没有缓存会用 rembg 现抠（需 pip install "rembg[cpu]"）
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

repo = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
args = sys.argv[2:]
def opt(name, default):
    if name in args:
        k = args.index(name); v = args[k + 1]; del args[k:k + 2]; return v
    return default
title = opt('--title', 'MOVE OUT|SALE|1/27').split('|')
date = opt('--date', '12 / 2026')  # 左下小字，给空字符串就不显示
top = opt('--top', '毕业回国 · 闲置清仓|1月27日前全部出|Jersey City 自提').split('|')
note = opt('--note', '')
tl = opt('--tl', 'JSQ')
big = set(opt('--big', '').split(','))
qr = opt('--qr', '')  # 右上角换成二维码（发微信用），如 --qr https://chudy-rolling.github.io/moveout-sale/#ikea
wide = '--wide' in args
if wide: args.remove('--wide')  # 横版 1600×860，用于网站顶部海报入口  # 重点物品放大 1.35 倍，如 --big F02

data = json.load(open(os.path.join(repo, 'items.json')))
items = {i['code']: i for i in data['items']}
def real_photos(i): return [p for p in (i.get('photos') or []) if '-ref' not in p]
if args:
    codes = args[0].split(',')
else:
    codes = data.get('shop', {}).get('trayPicks') or [
        i['code'] for i in sorted(data['items'], key=lambda i: -(i.get('price') or 0))
        if i['status'] == '在售' and real_photos(i)][:9]

def cutout(code):
    p = os.path.join(repo, 'img', 'cut', code + '.png')
    if os.path.exists(p): return Image.open(p)
    from rembg import remove, new_session
    import numpy as np
    from scipy import ndimage
    i = items[code]; src = (real_photos(i) or i.get('photos'))[0]
    im = Image.open(os.path.join(repo, src)).convert('RGB'); im.thumbnail((1200, 1200))
    o = remove(im, session=new_session('isnet-general-use'), post_process_mask=True)
    a = np.array(o); m = a[:, :, 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=4))
    if n > 1:  # 只留最大的一块（去掉参照物易拉罐等）
        k = ndimage.sum(m, lab, range(1, n + 1)).argmax() + 1; a[lab != k, 3] = 0
    o = Image.fromarray(a); o = o.crop(o.getbbox()); o.thumbnail((800, 800))
    os.makedirs(os.path.dirname(p), exist_ok=True); o.save(p, optimize=True); return o

S = 2; W0, H0 = (1600, 860) if wide else (1080, 1440); W, H = W0 * S, H0 * S
Z = 0.78 if wide else 1  # 卡片和物品的缩放
RED = (255, 36, 66)
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FS = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FC = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F = lambda f, sz: ImageFont.truetype(f, sz * S, index=2 if f == FC else 0)

img = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(img)
LAY = []  # 同步记录元素位置（输出尺寸坐标），用来在 Canva 里重搭
_text = d.text
def _rec_text(xy, text, font=None, anchor=None, **kw):
    bb = d.textbbox(xy, text, font=font, anchor=anchor)
    LAY.append({'t': 'text', 'text': text, 'x': round(bb[0] / S, 1), 'y': round(bb[1] / S, 1), 'w': round((bb[2] - bb[0]) / S, 1), 'h': round((bb[3] - bb[1]) / S, 1), 'size': round(font.size / S), 'align': 'end' if anchor and anchor[0] == 'r' else 'center' if anchor and anchor[0] == 'm' else 'start'})
    return _text(xy, text, font=font, anchor=anchor, **kw)
d.text = _rec_text
c, s = math.cos(math.radians(30)), math.sin(math.radians(30))
L, Wd = 1000 * S * Z, 560 * S * Z; ox, oy = ((690, 530) if wide else (-50, 790)); ox, oy = ox * S, oy * S
def P(u, v, z=0): return (ox + (u + v) * c, oy + (-u + v) * s - z)
def rrect(r=44 * S * Z, n=10):
    pts = []
    for cu, cv, a0 in [(L - r, r, -90), (L - r, Wd - r, 0), (r, Wd - r, 90), (r, r, 180)]:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n); pts.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return pts

# 文字层
XR = W0 - 34; MX = 420 if wide else 560  # 右对齐边、中间一列的位置
fc = F(FC, 22)
tls = tl.split('|'); y = 36
if len(tls) > 1 and all(ord(ch) < 128 for ch in tls[0]):  # 第一行英文就放大，如 IKEA
    d.text((30 * S, 24 * S), tls[0], font=F(FB, 76), fill=RED); y = 112; tls = tls[1:]
for k, line in enumerate(tls):
    d.text((34 * S, y * S), line, font=F(FC, 26 if k == 0 else 22) if any(ord(ch) > 127 for ch in line) else F(FB, 30), fill=RED); y += 36 if k == 0 else 32
y = 34  # 中上：前两行放大（毕业回国闲置、地点自提），后面小字
for k, line in enumerate(top):
    lg = k < 2 and len(top) > 2
    d.text((MX * S, y * S), line, font=F(FC, 30 if lg else 22), fill=RED); y += 42 if lg else 32
if qr:
    import qrcode
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=0); q.add_data(qr); q.make(fit=True)
    qs = 150 * S; qi = q.make_image(fill_color=RED, back_color='white').convert('RGB').resize((qs, qs), Image.NEAREST)
    img.paste(qi, (XR * S - qs, 34 * S))
    d.text((XR * S, 34 * S + qs + 10 * S), '扫码看完整清单', font=fc, fill=RED, anchor='ra')
else:
    d.text((XR * S, 36 * S), '小红书 9491806204', font=fc, fill=RED, anchor='ra')
if date: d.text((34 * S, 1072 * S), date, font=fc if any(ord(ch) > 127 for ch in date) else F(FS, 22), fill=RED)
if wide:  # 横版：说明和大字都靠左，卡片在右边压住大字一角
    d.text((34 * S, 500 * S), note or f'{len(codes)} 件 · 更多见主页', font=F(FC, 26), fill=RED)
    fb = F(FB, 140)
    d.text((28 * S, 548 * S), title[0], font=fb, fill=RED)
    d.text((28 * S, 668 * S), '  '.join(title[1:]), font=fb, fill=RED)
else:
    d.text((1046 * S, 1072 * S), note or f'{len(codes)} 件 · 更多见主页', font=F(FC, 26), fill=RED, anchor='ra')
    fb = F(FB, 170)
    d.text((30 * S, 1100 * S), title[0], font=fb, fill=RED)
    d.text((30 * S, 1242 * S), title[1], font=fb, fill=RED)
    if len(title) > 2: d.text((1050 * S, 1242 * S), title[2], font=fb, fill=RED, anchor='ra')

# 卡片底座：厚度 + 面 + 条纹
face = [P(u, v) for u, v in rrect()]
d.polygon([P(u, v, -10 * S) for u, v in rrect()], fill=(222, 222, 226))
d.polygon(face, fill=(250, 250, 251), outline=(214, 214, 218), width=2 * S)
LAY.append({'t': 'poly', 'name': 'edge', 'pts': [(round(x / S, 1), round(y / S, 1)) for x, y in [P(u, v, -10 * S) for u, v in rrect()]], 'color': '#dedee2'})
LAY.append({'t': 'poly', 'name': 'face', 'pts': [(round(x / S, 1), round(y / S, 1)) for x, y in face], 'color': '#fafafb'})
_v = 14 * S; _r = 44 * S * Z
while _v < Wd:  # 条纹：每条做成细长四边形，只取卡片内部的一段
    _u0 = _r if (_v < _r or _v > Wd - _r) else 0; _u0 = max(_u0, 6 * S); _u1 = L - _u0
    q = [P(_u0, _v - S), P(_u1, _v - S), P(_u1, _v + S), P(_u0, _v + S)]
    LAY.append({'t': 'stripe', 'pts': [(round(x / S, 1), round(y / S, 1)) for x, y in q]}); _v += 14 * S
fm = Image.new('L', (W, H), 0); ImageDraw.Draw(fm).polygon(face, fill=255)
ln = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(ln); v = 14 * S
while v < Wd: ld.line([P(-50 * S, v), P(L + 50 * S, v)], fill=255, width=2 * S); v += 14 * S
img.paste((228, 228, 232), (0, 0), ImageChops.multiply(ln, fm))

# 摆放规则：3 列，越高越瘦的放越后排；按面积统一大小，高度上限后排 250px、其余 212px，宽度上限 250px
cuts = {k: cutout(k) for k in codes}
order = sorted(codes, key=lambda k: -cuts[k].height / cuts[k].width)
cols = 3; rows = math.ceil(len(order) / cols)
us = [0.14, 0.40, 0.66]; vs = [0.2 + 0.64 * r / max(rows - 1, 1) for r in range(rows)]
place = []
for n, k in enumerate(order):
    r, col = divmod(n, cols)
    v = min(vs[r] + 0.1, 0.94) if k in big else vs[r]  # 放大的物品往卡片前沿挪，少挡后排
    u = max(us[col] - 0.08, 0.06) if k in big else us[col]
    place.append((k, u * L, v * Wd, r))
place.sort(key=lambda t: P(t[1], t[2])[1])
lab = F(FS, 17 if wide else 19); labels = []
for k, u, v, r in place:
    x, y = P(u, v); im = cuts[k]
    t = (225 if r == 0 else 200) * S * Z  # 按面积统一大小：宽的物品（椅子、盘子）不会被缩得很小
    sc = t / math.sqrt(im.width * im.height); w, h = im.width * sc, im.height * sc
    hmax = (250 if r == 0 else 212) * S * Z
    if h > hmax: w, h = w * hmax / h, hmax
    if w > 250 * S * Z: w, h = 250 * S * Z, h * 250 * S * Z / w
    if k in big: w, h = w * 1.35, h * 1.35
    im = im.resize((int(w), int(h)), Image.LANCZOS)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([x - w * .5, y - w * .13, x + w * .5, y + w * .13], fill=70)
    img.paste((120, 120, 128), (0, 0), sh.filter(ImageFilter.GaussianBlur(8 * S)))
    img.paste(im, (int(x - w / 2), int(y - h + 4 * S)), im); labels.append((k, x, y))
    LAY.append({'t': 'img', 'code': k, 'x': round((x - w / 2) / S, 1), 'y': round((y - h + 4 * S) / S, 1), 'w': round(w / S, 1), 'h': round(h / S, 1)})
for k, x, y in labels:
    p = items[k].get('price') or 0
    d.text((x, y + 8 * S), f"{k} · {'FREE' if not p else '$' + str(p)}", font=lab, fill=RED, anchor='ma')

fn = 'tray-wide.png' if wide else 'tray.png'
json.dump({'W': W0, 'H': H0, 'layout': LAY}, open(os.path.join(out, fn.replace('.png', '-layout.json')), 'w'), ensure_ascii=False, indent=1)
img.resize((W0, H0), Image.LANCZOS).save(os.path.join(out, fn))
print(fn, codes)

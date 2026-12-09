# Generates Xiaohongshu cover + list images from items.json
# 模版1「白底清单」 usage: python3 tools_xhs.py OUTPUT_DIR   (writes cover.png + list-1.png, list-2.png …)
import json,sys,html,os,subprocess
repo=os.path.dirname(os.path.abspath(__file__)); out=sys.argv[1]
d=json.load(open(os.path.join(repo,'items.json'))); shop=d['shop']
RANK={"在售":0,"已预订":1,"已售出":2}
items=sorted([i for i in d['items'] if i['status'] in RANK and i.get('channel')!='Vinted'],key=lambda i:(RANK[i['status']],i['code']))
on=[i for i in items if i['status']!='已售出']
e=html.escape
src=lambda p:'file://'+os.path.join(repo,p)
FONT="'Noto Sans CJK SC',sans-serif"; SERIF="'Noto Serif CJK SC',serif"
base=f"""<style>*{{box-sizing:border-box;margin:0}}body{{width:1080px;font-family:{FONT};color:#18241d;background:#fff}}
.tag{{position:absolute;top:22px;left:22px;background:#d85f35;color:#fff;font-weight:700;font-size:44px;padding:6px 22px 6px 44px;border-radius:6px 18px 18px 6px}}
.tag:before{{content:"";position:absolute;left:16px;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;background:#fff}}</style>"""
# cover
picks=[c for c in shop.get('coverPicks',[]) if any(i['code']==c and i['status']!='已售出' for i in items)]
picks=(picks+[i['code'] for i in on if i['code'] not in picks and i['photos'] and not i.get('photoLabel')])[:4]
cells=''.join(f'<div style="position:relative;border-radius:24px;overflow:hidden;background:#eef4ee"><img src="{src(it["photos"][0])}" style="width:100%;height:100%;object-fit:cover;display:block"><span class="tag">${it["price"]}</span></div>' for c in picks for it in [next(x for x in items if x['code']==c)])
SHORT={'植物/园艺':'植物园艺','家居装饰':'家居装饰','电器/数码':'电器数码','服饰鞋包':'服饰鞋包','书/文具':'书和文具'}
cats=[]
for i in on:
    c=i['category']
    if c!='其他' and c not in cats: cats.append(c)
tagline=' · '.join(SHORT.get(c,c) for c in cats[:3]) or '生活好物'
lo=min([i['price'] for i in on if i['price']] or [0])
RED='#ff2442'; LAT="'Inter Display','Inter',sans-serif"
sold_n=len(items)-len(on)
def price(i): return '免费' if not i['price'] else '$'+str(i['price'])
corner=f"""<div style="position:absolute;top:34px;left:34px;color:{RED}"><div style="font-family:{LAT};font-weight:700;font-size:64px;line-height:1;letter-spacing:-1px">NJ 07306</div><div style="font-size:30px;font-weight:700;margin-top:12px">JSQ 自提</div></div>
<div style="position:absolute;top:34px;left:560px;color:{RED};font-weight:700"><div style="font-size:30px;line-height:42px">毕业回国闲置</div><div style="font-size:30px;line-height:42px">完整清单见网站</div><div style="font-size:22px;line-height:32px">主页简介 / 评论区有链接</div></div>
<div style="position:absolute;top:34px;right:34px;color:{RED};font-size:22px;font-weight:700">小红书 9491806204</div>"""
cells=''.join(f'<div style="position:relative;border-radius:10px;overflow:hidden;background:#f1f1f3"><img src="{src(it["photos"][0])}" style="width:100%;height:100%;object-fit:cover;display:block"><span style="position:absolute;left:14px;bottom:14px;background:#fff;color:{RED};font-family:{LAT};font-weight:700;font-size:30px;padding:4px 14px;border-radius:8px">{e(it["code"])} · {price(it)}</span></div>' for c in picks for it in [next(i for i in items if i['code']==c)])
cover=f"""<html><head><meta charset=utf-8>{base}</head><body style="height:1440px;background:#fff;position:relative;overflow:hidden">{corner}
<div style="position:absolute;top:232px;left:34px;right:34px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:380px 380px;gap:14px">{cells}</div>
<div style="position:absolute;top:1040px;left:34px;color:{RED};font-size:26px;font-weight:700">{e(tagline)}</div>
<div style="position:absolute;top:1040px;right:34px;color:{RED};font-size:26px;font-weight:700">${lo} 起 · 在售 {len(on)} 件</div>
<div style="position:absolute;top:1078px;left:28px;right:30px;color:{RED};font-family:{LAT};font-weight:700;font-size:170px;line-height:142px;letter-spacing:-6px">MOVE OUT<div style="display:flex;justify-content:space-between"><span>SALE</span><span>1/27</span></div></div>
</body></html>"""
# list：拆成 3:4 分页，每页 2×3；只放在售 / 已预订 / 预告，按品类排
CAT_ORDER=["植物/园艺","家居装饰","家具","电器/数码","厨房","服饰鞋包","书/文具","其他"]
show=[i for i in d['items'] if i['status'] in ('在售','已预订','预告') and i.get('channel')!='Vinted' and i.get('photos')]
show.sort(key=lambda i:(CAT_ORDER.index(i['category']) if i['category'] in CAT_ORDER else 99,{'在售':0,'已预订':1,'预告':2}[i['status']],i['code']))
pages=[show[k:k+6] for k in range(0,len(show),6)]
def cell(i):
    st={'已预订':('已预订','#fff3df','#a0600a'),'预告':('预告 · 1/20 取货','#e8f0ff','#2450b8')}.get(i['status'])
    badge=f'<span style="background:{st[1]};color:{st[2]};font-size:22px;padding:2px 12px;border-radius:999px;margin-left:8px;vertical-align:4px">{st[0]}</span>' if st else ''
    return f"""<div><div style="position:relative;height:272px;border-radius:10px;overflow:hidden;background:#f1f1f3"><img src="{src(i['photos'][0])}" style="width:100%;height:100%;object-fit:{'contain;padding:14px;background:#fff' if '-ref' in i['photos'][0] else 'cover'};display:block"></div>
<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:12px"><span style="font-family:{LAT};font-weight:700;font-size:26px;color:#8a8a90">{e(i['code'])}{badge}</span><span style="font-family:{LAT};font-weight:700;font-size:40px;color:{RED}">{price(i)}</span></div>
<div style="font-size:30px;font-weight:700;color:#222226;line-height:1.3;margin-top:4px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">{e(i.get('short') or i['name'])}</div></div>"""
lsts=[]
for n,pg in enumerate(pages):
    cats_here=[]
    for i in pg:
        if i['category'] not in cats_here: cats_here.append(i['category'])
    lsts.append(f"""<html><head><meta charset=utf-8>{base}</head><body style="height:1440px;background:#fff;position:relative;overflow:hidden">
<div style="position:absolute;top:34px;left:34px;color:{RED};font-size:44px;font-weight:700">{e(' · '.join(cats_here))}</div>
<div style="position:absolute;top:44px;right:34px;color:{RED};font-family:{LAT};font-weight:700;font-size:30px">{n+1} / {len(pages)}</div>
<div style="position:absolute;top:124px;left:34px;right:34px;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,384px);gap:20px 20px">{''.join(cell(i) for i in pg)}</div>
<div style="position:absolute;bottom:34px;left:34px;right:34px;display:flex;justify-content:space-between;color:{RED};font-size:24px;font-weight:700"><span>已出 {sold_n} 件 · 完整清单见网站</span><span>NJ 07306 · JSQ 自提</span></div>
</body></html>""")
for name,h in [('cover',cover)]+[(f'list-{n+1}',h) for n,h in enumerate(lsts)]:
    open(os.path.join(out,name+'.html'),'w').write(h)
# render PNGs
import asyncio
from playwright.async_api import async_playwright
async def render():
    async with async_playwright() as p:
        exe='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
        b=await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1440})
        for name in ['cover']+[f'list-{n+1}' for n in range(len(lsts))]:
            await pg.goto('file://'+os.path.join(os.path.abspath(out),name+'.html')); await pg.wait_for_timeout(800)
            await pg.screenshot(path=os.path.join(out,name+'.png'))
        await b.close()
asyncio.run(render())
print('ok',picks,len(show),'cover.png + '+', '.join(f'list-{n+1}.png' for n in range(len(lsts))))

# ---- themed set card: python3 tools_xhs.py OUT --set 标题 CODE1,CODE2,... ----
if '--set' in sys.argv:
    k=sys.argv.index('--set'); title=sys.argv[k+1]; codes=sys.argv[k+2].split(',')
    sel=[next(i for i in d['items'] if i['code']==c) for c in codes]
    price=lambda p:'免费' if p==0 else f'${p}'
    lo=min(i['price'] for i in sel); n=len(sel)
    cols=2; rows=(n+1)//2; rh=500 if rows<=2 else 340
    cells=''.join(f'''<div style="display:grid;grid-template-rows:{rh-86}px 86px;background:#fff;border-radius:24px;overflow:hidden">
<div style="position:relative;background:#eef4ee"><img src="{src(i['photos'][0])}" style="width:100%;height:100%;object-fit:cover;display:block"><span class="tag">{price(i['price'])}</span>
<span style="position:absolute;left:18px;bottom:16px;background:rgba(0,0,0,.55);color:#fff;font-size:26px;padding:2px 14px;border-radius:999px">{e(i['code'])}</span></div>
<div style="padding:0 22px;display:flex;align-items:center;font-size:30px;font-weight:700;color:#18241d;line-height:1.2">{e(i.get('short') or i['name'][:12])}</div></div>''' for i in sel)
    lo_txt='免费起' if lo==0 else f'${lo} 起'
    html_=f"""<html><head><meta charset=utf-8>{base}</head><body style="height:1440px;background:#1d4a33;color:#f1f7f2;padding:60px 56px">
<div style="font-size:32px;opacity:.85;letter-spacing:2px">毕业回国 · JSQ 出闲置二手</div>
<div style="font-family:{SERIF};font-weight:700;font-size:104px;line-height:1.1;margin-top:18px">{e(title)}</div>
<div style="display:flex;gap:16px;margin-top:24px;align-items:center"><span style="background:#d85f35;color:#fff;font-size:40px;font-weight:700;padding:6px 24px;border-radius:999px">{lo_txt}</span><span style="font-size:36px">{n} 件 · Journal Square 自提</span></div>
<div style="display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:{rh}px;gap:20px;margin-top:40px">{cells}</div>
</body></html>"""
    fn=os.path.join(out,'set.html'); open(fn,'w').write(html_)
    async def r2():
        async with async_playwright() as p:
            exe='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
            b=await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
            pg=await b.new_page(viewport={'width':1080,'height':1440})
            await pg.goto('file://'+os.path.abspath(fn)); await pg.wait_for_timeout(800)
            await pg.screenshot(path=os.path.join(out,'set.png')); await b.close()
    asyncio.run(r2()); print('set',os.path.join(out,'set.png'))

# ---- single item card: python3 tools_xhs.py OUT --item CODE "标题" "副标题" "实拍,官方图" ----
if '--item' in sys.argv:
    k=sys.argv.index('--item'); code=sys.argv[k+1]; title=sys.argv[k+2]; sub=sys.argv[k+3]
    labels=(sys.argv[k+4] if len(sys.argv)>k+4 else '').split(',')
    pos=(sys.argv[k+5] if len(sys.argv)>k+5 else '').split(',')
    it=next(i for i in d['items'] if i['code']==code)
    price='免费' if it['price']==0 else f"${it['price']}"
    chips=''.join(f'<span style="border:2px solid rgba(241,247,242,.6);border-radius:999px;padding:4px 18px;font-size:30px">{e(c)}</span>' for c in sub.split('·') if c.strip())
    ph=it['photos'][:2]
    cells=''.join(f'''<div style="position:relative;border-radius:24px;overflow:hidden;background:#eef4ee"><img src="{src(p)}" style="width:100%;height:100%;object-fit:cover;object-position:{pos[n] if n<len(pos) and pos[n] else 'top'};display:block">
{f'<span style="position:absolute;left:16px;bottom:16px;background:rgba(0,0,0,.6);color:#fff;font-size:26px;padding:4px 16px;border-radius:999px">{e(labels[n])}</span>' if n<len(labels) and labels[n] else ''}</div>''' for n,p in enumerate(ph))
    html_=f"""<html><head><meta charset=utf-8>{base}</head><body style="height:1440px;background:#1d4a33;color:#f1f7f2;padding:56px 56px">
<div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:30px;opacity:.85;letter-spacing:2px">毕业回国 · JSQ 出闲置二手</span><span style="background:rgba(0,0,0,.35);border-radius:999px;padding:2px 16px;font-size:28px">{e(code)}</span></div>
<div style="font-family:{SERIF};font-weight:700;font-size:84px;line-height:1.12;margin-top:20px">{e(title)}</div>
<div style="display:flex;gap:14px;margin-top:24px;align-items:center;flex-wrap:wrap"><span style="background:#d85f35;color:#fff;font-size:44px;font-weight:700;padding:4px 26px;border-radius:999px">{price}</span>{chips}</div>
<div style="display:grid;grid-template-columns:repeat({len(ph)},1fr);height:{1440-56-56-430}px;gap:20px;margin-top:40px">{cells}</div>
<div style="margin-top:26px;font-size:30px;opacity:.85">📍 Journal Square PATH 站附近自提</div>
</body></html>"""
    fn=os.path.join(out,f'item-{code}.html'); open(fn,'w').write(html_)
    async def r3():
        async with async_playwright() as p:
            exe='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
            b=await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
            pg=await b.new_page(viewport={'width':1080,'height':1440})
            await pg.goto('file://'+os.path.abspath(fn)); await pg.wait_for_timeout(800)
            await pg.screenshot(path=os.path.join(out,f'item-{code}.png')); await b.close()
    asyncio.run(r3()); print('item',os.path.join(out,f'item-{code}.png'))

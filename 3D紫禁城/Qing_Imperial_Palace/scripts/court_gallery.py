"""Recreate the offline, read-only inspection index from the three shot manifests."""

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = """<!doctype html>
<html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>盛世紫禁城 · 第六至八批检查图册</title>
<style>
*{box-sizing:border-box}body{background:#f6f2e9;color:#272321;margin:auto;font:16px/1.7 system-ui,sans-serif}
header,main{max-width:1280px;margin:auto;padding:2.5rem 4% 1rem}h1,h2{font-family:serif;margin:.25rem 0}
h1{font-size:clamp(1.9rem,4.5vw,3.4rem);letter-spacing:.06em}h2{font-size:1.7rem}
b{color:#963a25}small{color:#645c50}nav{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:1.2em;padding:.75em;background:#552019;position:sticky;top:0;z-index:2}
nav a{color:#ffefcb;text-decoration:none}nav a:hover{text-decoration:underline}a:focus-visible,button:focus-visible{outline:3px solid #d7983b}
section{scroll-margin-top:6rem;margin-bottom:3rem}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.8rem 1.5rem}
figure{margin:0}img{width:100%;height:auto;display:block}figcaption{padding:.48em 0;border-bottom:1px solid #d1c4ae}
figcaption small{display:block}dialog{background:#181716;color:#fff5e4;padding:14px;width:min(98vw,1120px);border:0}dialog::backdrop{background:#090807d9}
dialog img{object-fit:contain;max-height:74vh}button{background:none;color:inherit;border:1px solid #9a8167;cursor:pointer;padding:.45rem .81rem;font-size:1rem}
.tools{display:flex;gap:.45rem;align-items:center;flex-wrap:wrap;margin-top:.6rem}#title{flex:1;min-width:10em}
@media(max-width:740px){.grid{grid-template-columns:1fr}nav{gap:.68em;font-size:14px}}
</style>
<header id="top"><b>建模检查　／　106 – 160</b><h1>盛世紫禁城</h1>
<div>乾隆四十五年前后的宫城　·　55 张静态检查图</div>
<p>选择图片可放大，用左右方向键翻阅，按 Esc 返回。焦距以毫米计，正交视图标出宽度。赭色表示临时剖切面。局部检查隐藏了部分无关构件，灰模用于核查形体。</p></header>
<nav><a href="#b6">六　乾清宫</a><a href="#b7">七　养心殿</a><a href="#b8">八　御花园</a><a href="#top">回顶部</a></nav><main>"""
CLOSE = """</main>
<dialog id="zoom" aria-label="检查图放大查看"><img id="shot" alt="">
<div class="tools"><span id="title"></span><button id="prev">上一张</button><button id="next">下一张</button><button id="close">关闭</button></div></dialog>
<script>
const byId=id=>document.getElementById(id), dialog=byId('zoom'), photos=[...document.querySelectorAll('figure a')];
let current=0;
function show(i){
 current=(i+photos.length)%photos.length;
 const photo=photos[current], title=photo.querySelector('img').alt;
 byId('shot').src=photo.href;byId('shot').alt=title;byId('title').textContent=title;
 if(!dialog.open)dialog.showModal();
}
photos.forEach((el,i)=>el.addEventListener('click',e=>{if(dialog.showModal){e.preventDefault();show(i)}}));
byId('prev').onclick=()=>show(current-1);byId('next').onclick=()=>show(current+1);
byId('close').onclick=()=>dialog.close();
dialog.addEventListener('keydown',e=>{if(e.key==='ArrowRight')show(current+1);if(e.key==='ArrowLeft')show(current-1)});
</script></html>"""


def generate():
    parts = [PAGE]
    ids = []
    for n, title, note in [
        (6, "乾清宫", "先看原机位与偏轴窗光。现殿为嘉庆重建，减柱和暖阁等布局采用类比推演。"),
        (7, "养心殿", "从明间御案到两侧暖阁，再经穿堂至后寝。器物及寝具位置仍待考。"),
        (8, "御花园", "关注券门通行、山洞、两侧登道和亭基。树位、叠石和花石子图案为推演。"),
    ]:
        views = json.loads((ROOT / f"logs/机位{n}.json").read_text(encoding="utf8"))
        parts.append(
            f'<section id="b{n}"><h2>{n:02}　{title}</h2><p>{note}</p><div class="grid">'
        )
        for key in sorted(views, key=int):
            rec = views[key]
            ids.append(int(key))
            img = rec["image"]
            path = f"preview/{img}.png"
            if not (ROOT / path).is_file():
                raise FileNotFoundError(path)
            name = escape(img.split("_", 1)[1])
            eye = " · ".join(f"{p:.2f}" for p in rec["eye"])
            lens = rec["optics"]
            label = f"{lens:g} mm" if lens > 0 else f"正交 {abs(lens):g} m"
            parts.append(
                f'<figure><a href="{escape(path)}"><img width="960" height="612" loading="lazy" src="{escape(path)}" alt="{key}　{name}"></a><figcaption><b>{key}</b>　{name}<small>{escape(rec["scope"])}　{label}　机位 ({eye})</small></figcaption></figure>'
            )
        parts.append("</div></section>")
    if ids != list(range(106, 161)):
        raise ValueError(ids)
    parts.append(CLOSE)
    (ROOT / "第六至八批检查图册.html").write_text("\n".join(parts) + "\n", encoding="utf8")


if __name__ == "__main__":
    generate()

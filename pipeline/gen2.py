#!/usr/bin/env python3
"""Pro-style Shorts overlay: word-synced karaoke captions, section number badges, location pins, flashes.
Usage: gen2.py <spec.json> <out_index.html>"""
import json, sys, html, re

def esc(s): return html.escape(s)

def chunks(words, maxw=3, maxc=13):
    out, cur = [], []
    for w in words:
        cur.append(w)
        txt = " ".join(x["w"] for x in cur)
        end = re.search(r"[.,?!]|\.\.\.$", w["w"]) is not None
        if end or len(cur) >= maxw or len(txt) >= maxc:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def build(spec):
    words = json.load(open(spec["words"]))
    D = spec["duration"]
    hl = set(x.upper() for x in spec.get("highlight", []))
    H, J = [], []
    # ---------- captions
    cs = chunks(words)
    for i, c in enumerate(cs):
        t0 = c[0]["s"]
        t1 = cs[i + 1][0]["s"] if i + 1 < len(cs) else min(D, c[-1]["e"] + 0.6)
        t1 = min(t1, c[-1]["e"] + 0.9)
        cid = f"c{i}"
        spans = []
        for k, w in enumerate(c):
            clean = re.sub(r"[^\w'\-$]", "", w["w"]).upper()
            word = w["w"].replace("...", "").upper()
            word = word.rstrip(",")
            cls = "kw" if clean.strip("'S") in hl or clean in hl else ""
            spans.append(f'<span class="cw {cls}" id="{cid}w{k}">{esc(word)}</span>')
        H.append(f'<div class="cap" id="{cid}">{" ".join(spans)}</div>')
        J.append(f'show("#{cid}",{t0:.3f},{t1:.3f});')
        for k, w in enumerate(c):
            ws = w["s"]; we = c[k + 1]["s"] if k + 1 < len(c) else t1
            clean = re.sub(r"[^\w'\-$]", "", w["w"]).upper()
            iskw = clean.strip("'S") in hl or clean in hl
            base = "#FFD43B" if iskw else "#FFFFFF"; on = "#FFD43B" if iskw else "#3BFF6F"
            J.append(f'act("#{cid}w{k}",{ws:.3f},{we:.3f},"{on}","{base}");')
    # ---------- section badges
    for i, b in enumerate(spec.get("badges", [])):
        bid = f"b{i}"
        H.append(f'<div class="badge" id="{bid}"><div class="bnum">{esc(b["num"])}</div><div class="btitle">{esc(b["title"])}</div></div>')
        J.append(f'badge("#{bid}",{b["t0"]},{b["t1"]});')
    # ---------- location pins
    pin = '<svg viewBox="0 0 24 24" width="46" height="46"><path fill="#FF3B3B" d="M12 2C8 2 5 5.1 5 9c0 5.2 7 13 7 13s7-7.8 7-13c0-3.9-3-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>'
    for i, p in enumerate(spec.get("pins", [])):
        pid = f"p{i}"
        sub = f'<div class="psub">{esc(p["sub"])}</div>' if p.get("sub") else ""
        H.append(f'<div class="pin" id="{pid}">{pin}<div><div class="ptxt">{esc(p["text"])}</div>{sub}</div></div>')
        J.append(f'pinIn("#{pid}",{p["t0"]},{p["t1"]});')
    # ---------- flashes
    for t in spec.get("flashes", []):
        J.append(f'flash({t});')
    # ---------- optional top hook label
    if spec.get("toplabel"):
        tl_ = spec["toplabel"]
        H.append(f'<div class="toplab" id="tlab">{esc(tl_["text"])}</div>')
        J.append(f'badge("#tlab",{tl_["t0"]},{tl_["t1"]});')
    # ---------- hook title card
    if spec.get("hook"):
        hk = spec["hook"]
        H.append(f'<div class="hook" id="hook"><div class="h1">{esc(hk["l1"])}</div><div class="h2"><span>{esc(hk["l2"])}</span></div></div>')
        J.append(f'hookIn("#hook",{hk.get("t0",0.0)},{hk["t1"]});')
    # ---------- quote cards (typewriter reveal)
    for i, q in enumerate(spec.get("quotes", [])):
        qid = f"q{i}"
        lab = q.get("label", "")
        labh = f'<div class="qlab">{esc(lab)}</div>' if lab else ""
        H.append(f'<div class="quote" id="{qid}">{labh}<div class="qtxt" id="{qid}t">{esc(q["text"])}</div></div>')
        J.append(f'quoteIn("#{qid}",{q["t0"]},{q["t1"]},{q.get("type", 1.0)});')
    # ---------- progress bar
    if spec.get("progress"):
        H.append('<div id="pbg"></div><div id="pbar"></div>')
        J.append(f'tl.fromTo("#pbar",{{scaleX:0}},{{scaleX:1,duration:{D},ease:"none",immediateRender:false}},0);')
    return D, "\n".join(H), "\n".join(J)

CSS = r"""
@font-face{font-family:'MS';font-weight:900;font-style:normal;src:url('assets/fonts/montserrat-latin-900-normal.woff2') format('woff2')}
@font-face{font-family:'MS';font-weight:900;font-style:italic;src:url('assets/fonts/montserrat-latin-900-italic.woff2') format('woff2')}
@font-face{font-family:'MS';font-weight:800;font-style:normal;src:url('assets/fonts/montserrat-latin-800-normal.woff2') format('woff2')}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:transparent}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'MS',sans-serif;color:#fff}
.cap{position:absolute;left:60px;right:60px;top:1130px;text-align:center;opacity:0;font-weight:900;font-size:90px;line-height:1.08;letter-spacing:-.01em;
  -webkit-text-stroke:14px #000;paint-order:stroke fill;filter:drop-shadow(0 6px 0 rgba(0,0,0,.85)) drop-shadow(0 10px 24px rgba(0,0,0,.55))}
.cw{display:inline-block;color:#fff;transform-origin:50% 60%;margin:0 .13em}
.cw.kw{color:#FFD43B}
.cw.on{color:#3BFF6F}
.cw.kw.on{color:#FFD43B}
.badge{position:absolute;left:0;right:0;top:250px;text-align:center;opacity:0}
.bnum{font-weight:900;font-style:italic;font-size:190px;line-height:1;color:#FFD43B;-webkit-text-stroke:16px #000;paint-order:stroke fill;filter:drop-shadow(0 8px 0 #000)}
.btitle{display:inline-block;margin-top:14px;font-weight:900;font-size:54px;color:#000;background:#fff;padding:10px 26px 8px;border-radius:14px;letter-spacing:.01em;box-shadow:0 8px 0 rgba(0,0,0,.6)}
.toplab{position:absolute;left:0;right:0;top:270px;text-align:center;opacity:0;font-weight:900;font-size:64px;color:#000}
.toplab{display:block}
.toplab::before{content:none}
.pin{position:absolute;left:70px;top:1460px;display:flex;align-items:center;gap:16px;opacity:0;background:rgba(10,10,12,.88);border:3px solid rgba(255,255,255,.9);
  border-radius:22px;padding:16px 30px 16px 20px;max-width:940px;box-shadow:0 10px 30px rgba(0,0,0,.5)}
.ptxt{font-weight:900;font-size:44px;line-height:1.1;text-transform:uppercase}
.psub{font-weight:800;font-size:32px;color:#FFD43B;margin-top:4px;text-transform:uppercase}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#pbg{position:absolute;left:0;right:0;top:0;height:12px;background:rgba(0,0,0,.45)}
#pbar{position:absolute;left:0;right:0;top:0;height:12px;background:linear-gradient(90deg,#FFD43B,#FF8A00);transform-origin:0 50%;transform:scaleX(0);box-shadow:0 0 18px rgba(255,180,0,.8)}
.hook{position:absolute;left:50px;right:50px;top:300px;text-align:center;opacity:0}
.hook .h1{font-weight:900;font-size:118px;line-height:1;color:#fff;-webkit-text-stroke:16px #000;paint-order:stroke fill;filter:drop-shadow(0 8px 0 #000);letter-spacing:-.01em}
.hook .h2{margin-top:18px}
.hook .h2 span{display:inline-block;font-weight:900;font-size:64px;color:#000;background:#FFD43B;padding:12px 28px 8px;border-radius:12px;transform:rotate(-2deg);box-shadow:0 10px 0 rgba(0,0,0,.7)}
.quote{position:absolute;left:70px;right:70px;top:310px;opacity:0;background:rgba(8,8,10,.86);border-left:12px solid #FF3B3B;border-radius:18px;padding:26px 34px 30px;box-shadow:0 14px 40px rgba(0,0,0,.6)}
.qlab{font-weight:900;font-size:30px;letter-spacing:.14em;color:#FF3B3B;margin-bottom:10px}
.qlab::before{content:"";display:inline-block;width:20px;height:20px;border-radius:50%;background:#FF3B3B;margin-right:14px;vertical-align:1px;box-shadow:0 0 14px #FF3B3B}
.qtxt{font-weight:800;font-style:italic;font-size:54px;line-height:1.15;color:#fff;clip-path:inset(0 100% 0 0)}
"""

def page(D, body, js):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
<div id="ov" class="clip" data-start="0" data-duration="{D}" data-track-index="1" style="position:absolute;inset:0">
{body}
<div id="flash"></div>
</div></div>
<script>
var tl;
function show(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,scale:.78,y:18}},{{opacity:1,scale:1,y:0,duration:.13,ease:"back.out(2.6)",immediateRender:false}},a);
  tl.to(sel,{{opacity:0,duration:.04}},b-0.04);
}}
function act(sel,a,b,on,base){{
  tl.fromTo(sel,{{scale:1}},{{scale:1.12,duration:.08,ease:"power2.out",immediateRender:false}},a);
  tl.to(sel,{{scale:1,duration:.1}},a+0.08);
  tl.set(sel,{{color:on}},a);
  tl.set(sel,{{color:base}},b);
}}
function badge(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.22,ease:"back.out(2)",immediateRender:false}},a);
  tl.to(sel,{{opacity:0,y:-20,duration:.15}},b-0.15);
}}
function pinIn(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,x:-80}},{{opacity:1,x:0,duration:.25,ease:"power3.out",immediateRender:false}},a);
  tl.to(sel,{{opacity:0,x:-40,duration:.15}},b-0.15);
}}
function hookIn(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.25,ease:"back.out(1.8)",immediateRender:false}},a);
  tl.fromTo(sel+" .h2 span",{{scale:0,rotation:-12}},{{scale:1,rotation:-2,duration:.3,ease:"back.out(2.5)",immediateRender:false}},a+0.18);
  tl.to(sel,{{opacity:0,scale:.9,duration:.15}},b-0.15);
}}
function quoteIn(sel,a,b,ty){{
  tl.fromTo(sel,{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.22,ease:"power3.out",immediateRender:false}},a);
  tl.fromTo(sel+"t",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:ty,ease:"none",immediateRender:false}},a+0.1);
  tl.to(sel,{{opacity:0,y:-20,duration:.15}},b-0.15);
}}
function flash(a){{
  tl.fromTo("#flash",{{opacity:0}},{{opacity:.75,duration:.05,immediateRender:false}},a-0.02);
  tl.to("#flash",{{opacity:0,duration:.22,ease:"power2.out"}},a+0.03);
}}
document.fonts.ready.then(function(){{
  document.querySelectorAll('.cap').forEach(function(el){{el.style.opacity=1;var fs=90;while(el.offsetHeight>230&&fs>60){{fs-=4;el.style.fontSize=fs+'px';}}el.style.opacity=0;}});
  tl=gsap.timeline({{paused:true}});
{js}
  tl.set({{}},{{}},{D});
  window.__timelines=window.__timelines||{{}};
  window.__timelines["main"]=tl;
  tl.seek(0);
}});
</script></body></html>'''

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    D, body, js = build(spec)
    open(sys.argv[2], "w").write(page(D, body, js))
    print("ok", D)

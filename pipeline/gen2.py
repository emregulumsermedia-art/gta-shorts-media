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
    # ---------- theme
    th = spec.get("theme", {})
    acc = th.get("accent", "#3BFF6F")
    if th.get("accent") and th["accent"] != "#7CFF4F":
        a_ = th["accent"]
        H.append(f'<style>.ft2{{color:{a_}}}.step .sn{{background:{a_}}}.step .stx{{border-color:{a_}}}.subj.hot{{border-color:{a_};box-shadow:0 0 40px {a_}66,0 12px 30px rgba(0,0,0,.6)}}.subj.hot .sname{{color:{a_}}}.kd span{{color:{a_}}}.klab{{color:{a_}}}</style>')
    if th.get("bar"):
        H.append(f'<style>#pbar{{background:{th["bar"]};box-shadow:0 0 18px {th.get("glow","rgba(124,255,79,.7)")}}}</style>')
    # ---------- CCTV/HUD frame
    if spec.get("hud"):
        hd = spec["hud"]
        H.append(f'<div id="hud"><i class="hb tl"></i><i class="hb tr"></i><i class="hb bl"></i><i class="hb br"></i>'
                 f'<div class="hrec"><b id="rdot"></b>REC</div><div class="hcam">{esc(hd.get("cam","CAM 01"))}</div></div>')
        J.append(f'tl.fromTo("#hud",{{opacity:0}},{{opacity:1,duration:.4,immediateRender:false}},{hd.get("t0",0)});')
        t = 0.0
        while t < D:
            J.append(f'tl.set("#rdot",{{opacity:{1 if int(t*2)%2==0 else 0.15}}},{t:.2f});'); t += 0.5
    # ---------- case-file hook
    if spec.get("file"):
        f = spec["file"]
        H.append(f'<div class="file" id="file"><div class="fstamp">{esc(f.get("stamp","CLASSIFIED"))}</div>'
                 f'<div class="ft1">{esc(f["l1"])}</div><div class="ft2" id="ft2">{esc(f["l2"])}</div></div>')
        J.append(f'fileIn("#file",{f.get("t0",0)},{f["t1"]});')
    # ---------- step chips
    for i, st in enumerate(spec.get("steps", [])):
        sid = f"st{i}"
        H.append(f'<div class="step" id="{sid}"><span class="sn">STEP {esc(st["n"])}</span><span class="stx">{esc(st["text"])}</span></div>')
        J.append(f'stepIn("#{sid}",{st["t0"]},{st["t1"]});')
    # ---------- keypad code reveal
    for i, kp in enumerate(spec.get("keypads", [])):
        kid = f"kp{i}"
        boxes = "".join(f'<div class="kd" id="{kid}d{j}"><span>{esc(d)}</span></div>' for j,(d,_) in enumerate(kp["digits"]))
        lab = esc(kp.get("label","ACCESS CODE"))
        H.append(f'<div class="kpad {kp.get("cls","")}" id="{kid}"><div class="klab">{lab}</div><div class="krow">{boxes}</div><div class="kok" id="{kid}ok">{esc(kp.get("ok","ACCESS GRANTED"))}</div></div>')
        J.append(f'kpIn("#{kid}",{kp["t0"]},{kp["t1"]});')
        for j,(d,t) in enumerate(kp["digits"]):
            J.append(f'kdIn("#{kid}d{j}",{t});')
        if kp.get("ok_t"):
            J.append(f'okIn("#{kid}ok",{kp["ok_t"]});')
    # ---------- subject dossier cards
    for i, sb in enumerate(spec.get("subjects", [])):
        sid = f"sb{i}"
        H.append(f'<div class="subj {"hot" if sb.get("hot") else ""}" id="{sid}" style="top:{sb.get("top", 300 + i*150)}px">'
                 f'<div class="stag">{esc(sb["tag"])}</div><div class="sname">{esc(sb["name"])}</div>'
                 f'<div class="sst">{esc(sb.get("status",""))}</div></div>')
        J.append(f'subjIn("#{sid}",{sb["t0"]},{sb["t1"]});')
    # ---------- end tag
    if spec.get("tag"):
        tg = spec["tag"]
        H.append(f'<div class="etag" id="etag"><div class="et1">{esc(tg["text"])}</div><div class="et2">{esc(tg["sub"])}</div></div>')
        J.append(f'stepIn("#etag",{tg["t0"]},{tg["t1"]});')
    return D, "\n".join(H), "\n".join(J).replace("#3BFF6F", acc)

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
#hud{position:absolute;inset:0;opacity:0;pointer-events:none}
.hb{position:absolute;width:90px;height:90px;border:0 solid rgba(255,255,255,.75)}
.hb.tl{left:40px;top:60px;border-left-width:6px;border-top-width:6px}
.hb.tr{right:40px;top:60px;border-right-width:6px;border-top-width:6px}
.hb.bl{left:40px;bottom:70px;border-left-width:6px;border-bottom-width:6px}
.hb.br{right:40px;bottom:70px;border-right-width:6px;border-bottom-width:6px}
.hrec{position:absolute;left:150px;top:78px;font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:34px;letter-spacing:.12em;color:#fff;text-shadow:0 2px 8px #000}
#rdot{display:inline-block;width:22px;height:22px;border-radius:50%;background:#FF2D2D;margin-right:14px;vertical-align:1px;box-shadow:0 0 16px #FF2D2D}
.hcam{position:absolute;right:150px;top:78px;font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.1em;color:rgba(255,255,255,.9);text-shadow:0 2px 8px #000}
.file{position:absolute;left:70px;right:70px;top:300px;opacity:0;text-align:center}
.fstamp{display:inline-block;font-weight:900;font-size:46px;letter-spacing:.28em;color:#FF2D2D;border:7px solid #FF2D2D;padding:8px 26px 4px 38px;transform:rotate(-4deg);margin-bottom:26px;background:rgba(0,0,0,.35);text-shadow:0 0 18px rgba(255,45,45,.5)}
.ft1{font-weight:900;font-size:124px;line-height:.98;color:#fff;-webkit-text-stroke:14px #000;paint-order:stroke fill;filter:drop-shadow(0 8px 0 #000);letter-spacing:-.015em}
.ft2{margin-top:20px;display:inline-block;font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:38px;color:#7CFF4F;background:rgba(0,0,0,.78);padding:10px 22px;border-radius:8px;letter-spacing:.06em;clip-path:inset(0 100% 0 0)}
.step{position:absolute;left:0;right:0;top:220px;text-align:center;opacity:0}
.step .sn{display:inline-block;font-weight:900;font-size:34px;color:#000;background:#7CFF4F;padding:10px 18px 7px;border-radius:10px 0 0 10px;letter-spacing:.08em;vertical-align:middle}
.step .stx{display:inline-block;font-weight:900;font-size:34px;color:#fff;background:rgba(8,10,8,.85);padding:10px 22px 7px;border-radius:0 10px 10px 0;letter-spacing:.04em;vertical-align:middle;border:3px solid #7CFF4F;border-left:0}
.kpad{position:absolute;left:0;right:0;top:330px;text-align:center;opacity:0}
.klab{font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:32px;letter-spacing:.3em;color:#7CFF4F;margin-bottom:16px;text-shadow:0 0 12px rgba(124,255,79,.6),0 2px 6px #000}
.krow{display:flex;justify-content:center;gap:22px}
.kd{width:150px;height:190px;border-radius:20px;background:rgba(6,12,6,.86);border:5px solid rgba(124,255,79,.35);display:flex;align-items:center;justify-content:center;box-shadow:0 12px 30px rgba(0,0,0,.6)}
.kd span{font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:130px;color:#7CFF4F;opacity:0;text-shadow:0 0 26px rgba(124,255,79,.9)}
.kpad.six .krow{gap:14px}.kpad.six .kd{width:150px;height:180px}.kpad.six .kd span{font-size:118px}.kpad.wide .kd{width:230px}.kpad.wide .kd span{font-size:118px}
.kok{margin-top:20px;display:inline-block;font-weight:900;font-size:40px;letter-spacing:.16em;color:#000;background:#7CFF4F;padding:10px 26px 6px;border-radius:10px;opacity:0}
.subj{position:absolute;left:90px;right:90px;opacity:0;display:flex;align-items:center;gap:22px;background:rgba(10,10,10,.88);border:4px solid rgba(255,255,255,.85);border-radius:18px;padding:20px 28px;box-shadow:0 12px 30px rgba(0,0,0,.6)}
.subj .stag{font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:30px;color:#9aa;letter-spacing:.08em;white-space:nowrap}
.subj .sname{flex:1;font-weight:900;font-size:50px;color:#fff;letter-spacing:.01em}
.subj .sst{font-weight:900;font-size:28px;color:#FF2D2D;border:4px solid #FF2D2D;padding:6px 12px 3px;border-radius:6px;letter-spacing:.12em;transform:rotate(-6deg)}
.subj.hot{border-color:#7CFF4F;box-shadow:0 0 40px rgba(124,255,79,.45),0 12px 30px rgba(0,0,0,.6)}
.subj.hot .sname{color:#7CFF4F}
.etag{position:absolute;left:0;right:0;top:300px;text-align:center;opacity:0}
.et1{display:inline-block;font-weight:900;font-size:64px;color:#000;background:#FFD43B;padding:12px 30px 8px;border-radius:12px;transform:rotate(-2deg);box-shadow:0 10px 0 rgba(0,0,0,.7)}
.et2{margin-top:22px;font-weight:900;font-size:38px;color:#fff;-webkit-text-stroke:8px #000;paint-order:stroke fill;letter-spacing:.04em}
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
function fileIn(sel,a,b){{
  tl.fromTo(sel,{{opacity:0}},{{opacity:1,duration:.08,immediateRender:false}},a);
  tl.fromTo(sel+" .fstamp",{{scale:2.4,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-4,duration:.22,ease:"power4.in",immediateRender:false}},a+0.05);
  tl.fromTo(sel+" .ft1",{{y:40,opacity:0}},{{y:0,opacity:1,duration:.28,ease:"power3.out",immediateRender:false}},a+0.22);
  tl.fromTo(sel+" .ft2",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:.7,ease:"steps(22)",immediateRender:false}},a+0.5);
  tl.to(sel,{{opacity:0,scale:.95,duration:.15}},b-0.15);
}}
function stepIn(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,y:-24}},{{opacity:1,y:0,duration:.22,ease:"power3.out",immediateRender:false}},a);
  tl.to(sel,{{opacity:0,y:-14,duration:.15}},b-0.15);
}}
function kpIn(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)",immediateRender:false}},a);
  tl.to(sel,{{opacity:0,duration:.15}},b-0.15);
}}
function kdIn(sel,a){{
  tl.fromTo(sel+" span",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:.14,ease:"power3.out",immediateRender:false}},a);
  tl.fromTo(sel,{{borderColor:"rgba(124,255,79,1)",backgroundColor:"rgba(40,90,30,.9)"}},{{borderColor:"rgba(124,255,79,.8)",backgroundColor:"rgba(6,12,6,.86)",duration:.35,immediateRender:false}},a);
}}
function okIn(sel,a){{
  tl.fromTo(sel,{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2.5)",immediateRender:false}},a);
}}
function subjIn(sel,a,b){{
  tl.fromTo(sel,{{opacity:0,x:120}},{{opacity:1,x:0,duration:.22,ease:"power3.out",immediateRender:false}},a);
  tl.fromTo(sel+" .sst",{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:.16,ease:"power4.in",immediateRender:false}},a+0.25);
  tl.to(sel,{{opacity:0,x:-60,duration:.15}},b-0.15);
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

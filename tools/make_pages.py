#!/usr/bin/env python3
"""apps.json 에서 "page" 가 있는 앱마다 소개 페이지 <id>/index.html 을 만든다.

  python3 tools/make_pages.py

page: {"shots": ["img/<id>/1.jpg", ...], "orient": "portrait" | "landscape"}
페이지는 홍보 쇼츠(video), 스크린샷, 특징, 사양, 참여/설치 버튼을 보여 준다. 한/영 전환은 index.html 과 같은 방식.
"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://sssnaplab.github.io/snaplab-site/"
E = html.escape


def bi(o, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} lang="ko">{E(o["ko"])}</{tag}><{tag}{c} lang="en">{E(o["en"])}</{tag}>'


def cta(a):
    test = f"https://play.google.com/apps/testing/{a['package']}"
    if a["status"] == "live":
        return (f'<a class="go" href="https://play.google.com/store/apps/details?id={a["package"]}">'
                '<span lang="ko">Google Play에서 받기 →</span><span lang="en">Get it on Google Play →</span></a>')
    if a["status"] in ("open", "releasing", "review"):
        return (f'<a class="go" href="{test}"><span lang="ko">테스트 참여하기 →</span><span lang="en">Join the test →</span></a>'
                '<p class="note"><span lang="ko">먼저 <a href="https://groups.google.com/g/snaplab-testers">snaplab-testers 그룹</a>에 가입하고, '
                '이 버튼에서 "테스터 되기"를 누른 뒤 1~2시간 뒤에 설치해 주세요.</span>'
                '<span lang="en">Join the <a href="https://groups.google.com/g/snaplab-testers">snaplab-testers group</a> first, tap '
                '"Become a tester", then install 1–2 hours later.</span></p>')
    return ""


def page(a):
    p = a["page"]; land = p.get("orient") == "landscape"
    shots = "".join(f'<img src="../{s}" alt="" loading="lazy">' for s in p["shots"])
    feats = "".join(f'<ul lang="{l}">' + "".join(f"<li>{E(f)}</li>" for f in a["features"][l]) + "</ul>" for l in ("ko", "en"))
    spec = "".join(bi(r["k"], "dt") + bi(r["v"], "dd") for r in a.get("spec", []))
    age = f'<span class="age">{E(a["age"])}</span>' if a.get("age") else ""
    vid = (f'<div class="short"><iframe src="https://www.youtube-nocookie.com/embed/{a["video"]}" title="{E(a["name"]["en"])} short" '
           'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>') if a.get("video") else ""
    return f"""<!doctype html>
<html lang="ko">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(a["short"]["en"])} · SnapLab</title>
<meta name="description" content="{E(a["pitch"]["ko"])}">
<meta property="og:title" content="{E(a["name"]["ko"])}">
<meta property="og:description" content="{E(a["pitch"]["ko"])}">
<meta property="og:image" content="{SITE}{a["icon"]}">
<link rel="icon" href="../{a["icon"]}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gothic+A1:wght@400;600;800;900&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
:root {{ --bg:#f2f4f8; --panel:#fff; --ink:#10141d; --muted:#5a6273; --line:#d9dee8; --blue:#2a5bf0; --snap:#f2c200;
  --font:"Gothic A1","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif; --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#0c0f15; --panel:#141923; --ink:#e9edf5; --muted:#98a1b3; --line:#262d3b; --blue:#6f93ff; color-scheme:dark; }} }}
:root[data-theme="dark"] {{ --bg:#0c0f15; --panel:#141923; --ink:#e9edf5; --muted:#98a1b3; --line:#262d3b; --blue:#6f93ff; color-scheme:dark; }}
* {{ box-sizing:border-box }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.65 var(--font); }}
html:not([data-lang="en"]) [lang="en"] {{ display:none!important }} html[data-lang="en"] [lang="ko"] {{ display:none!important }}
.wrap {{ max-width:1080px; margin:0 auto; padding:0 max(16px,env(safe-area-inset-left,0px)) 0 max(16px,env(safe-area-inset-right,0px)); }}
a {{ color:var(--blue); text-underline-offset:3px }}
header {{ display:flex; justify-content:space-between; align-items:center; padding:20px 0; gap:12px }}
.back {{ font-weight:800; text-decoration:none; color:var(--ink) }}
.lang {{ display:flex; border:1px solid var(--line); border-radius:999px; padding:3px; background:var(--panel) }}
.lang button {{ font:500 13px var(--mono); border:0; background:transparent; color:var(--muted); padding:5px 12px; border-radius:999px; cursor:pointer }}
.lang button[aria-pressed="true"] {{ background:var(--ink); color:var(--bg) }}
.hero {{ display:grid; grid-template-columns:1fr auto; gap:32px; align-items:start; padding:16px 0 40px }}
.hero > *, .cols > * {{ min-width:0 }}
.id {{ display:flex; gap:20px; align-items:center }} h1 {{ overflow-wrap:anywhere }}
.id img {{ width:96px; height:96px; border-radius:22px; box-shadow:0 8px 24px rgba(0,0,0,.18) }}
h1 {{ font-size:clamp(28px,5vw,44px); line-height:1.15; margin:0; letter-spacing:-.02em; font-weight:900 }}
.age {{ font:500 13px var(--mono); border:1px solid var(--line); border-radius:6px; padding:2px 6px; margin-left:10px; vertical-align:middle; color:var(--muted) }}
.pitch {{ font-size:19px; color:var(--muted); margin:16px 0 0; max-width:36em }}
.go {{ display:inline-block; margin-top:24px; background:var(--blue); color:#fff; font-weight:800; padding:12px 22px; border-radius:12px; text-decoration:none }}
.note {{ font-size:14px; color:var(--muted); max-width:34em }}
.short {{ width:300px; aspect-ratio:9/16; border-radius:18px; overflow:hidden; background:#000; box-shadow:0 12px 32px rgba(0,0,0,.25) }}
.short iframe {{ width:100%; height:100%; border:0; display:block }}
h2 {{ font-size:22px; margin:40px 0 16px; font-weight:900 }}
.shots {{ display:flex; gap:14px; overflow-x:auto; padding-bottom:12px; scroll-snap-type:x mandatory }}
.shots img {{ height:{360 if land else 520}px; max-width:none; border-radius:14px; border:1px solid var(--line); scroll-snap-align:start; flex:none }}
.cols {{ display:grid; grid-template-columns:1.4fr 1fr; gap:32px; padding-bottom:56px }}
ul {{ margin:0; padding-left:20px }} li {{ margin:6px 0 }}
dl {{ display:grid; grid-template-columns:auto 1fr; gap:8px 16px; margin:0; background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:18px }}
dt {{ font:500 13px var(--mono); color:var(--muted) }} dd {{ margin:0; font-weight:600 }}
footer {{ border-top:1px solid var(--line); padding:20px 0 40px; color:var(--muted); font-size:14px }}
@media (max-width:760px) {{ .hero,.cols {{ grid-template-columns:1fr }} .short {{ width:100%; max-width:340px; margin:0 auto }}
  .shots img {{ height:{220 if land else 400}px }} .id img {{ width:72px; height:72px }} }}
</style>
<body>
<div class="wrap">
<header><a class="back" href="../#{a["id"]}"><span lang="ko">← SnapLab 전체 앱</span><span lang="en">← All SnapLab apps</span></a>
<div class="lang"><button data-l="ko">한국어</button><button data-l="en">EN</button></div></header>
<section class="hero"><div>
<div class="id"><img src="../{a["icon"]}" alt=""><h1>{bi(a["name"])}{age}</h1></div>
{bi(a["pitch"], "p", "pitch")}
{cta(a)}
</div>{vid}</section>
<h2><span lang="ko">스크린샷</span><span lang="en">Screenshots</span></h2>
<div class="shots">{shots}</div>
<div class="cols"><div><h2><span lang="ko">이런 게임이에요</span><span lang="en">What's inside</span></h2>{feats}</div>
<div><h2><span lang="ko">정보</span><span lang="en">Details</span></h2><dl>
<dt lang="ko">버전</dt><dt lang="en">Version</dt><dd>{E(a["version"])}</dd>{spec}
<dt lang="ko">개인정보</dt><dt lang="en">Privacy</dt><dd><a href="../privacy.html">privacy.html</a></dd></dl></div></div>
</div>
<footer><div class="wrap">SnapLab · <a href="mailto:snaplabpresent@gmail.com">snaplabpresent@gmail.com</a></div></footer>
<script>
(function () {{
  var k = 'snaplab-lang', l;
  try {{ l = localStorage.getItem(k); }} catch (e) {{}}
  if (!l) l = (navigator.language || 'ko').toLowerCase().indexOf('ko') === 0 ? 'ko' : 'en';
  function set(v) {{ document.documentElement.dataset.lang = v; document.documentElement.lang = v;
    document.querySelectorAll('.lang button').forEach(function (b) {{ b.setAttribute('aria-pressed', String(b.dataset.l === v)); }});
    try {{ localStorage.setItem(k, v); }} catch (e) {{}} }}
  set(l);
  document.querySelectorAll('.lang button').forEach(function (b) {{ b.addEventListener('click', function () {{ set(b.dataset.l); }}); }});
}})();
</script>
"""


d = json.load(open(os.path.join(ROOT, "apps.json"), encoding="utf-8"))
for a in (d if isinstance(d, list) else d["apps"]):
    if a.get("page"):
        os.makedirs(os.path.join(ROOT, a["id"]), exist_ok=True)
        open(os.path.join(ROOT, a["id"], "index.html"), "w", encoding="utf-8").write(page(a))
        print("wrote", a["id"] + "/index.html")

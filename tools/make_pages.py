#!/usr/bin/env python3
"""apps.json 에서 "page" 가 있는 앱마다 소개 페이지 <id>/index.html 을 만든다.

  python3 tools/make_pages.py

page: {"shots": ["img/<id>/1.jpg", ...], "orient": "portrait" | "landscape"}
페이지는 홍보 쇼츠(video), 스크린샷, 특징, 사양, 참여/설치 버튼을 보여 준다. 모양은 assets/ 의 토큰과 스타일을 홈과 같이 쓴다(DESIGN.md).
"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://sssnaplab.github.io/snaplab-site/"
E = html.escape


def bi(o, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} lang="ko">{E(o["ko"])}</{tag}><{tag}{c} lang="en">{E(o["en"])}</{tag}>'


def lb(ko, en):
    return bi({"ko": ko, "en": en})


def cta(a):
    """(버튼, 안내문). 홈의 app.js 와 같은 문구를 쓴다."""
    test = f"https://play.google.com/apps/testing/{a['package']}"
    if a["status"] == "live":
        return (f'<a class="btn" href="https://play.google.com/store/apps/details?id={a["package"]}">'
                + lb("Google Play에서 받기", "Get It on Google Play") + "</a>", "")
    if a["status"] in ("open", "releasing"):
        return (f'<a class="btn" href="{test}">' + lb("테스트 참여하기", "Join the Test") + "</a>",
                lb("먼저 테스터 그룹에 가입하고, “테스터 되기”를 누른 뒤 1~2시간 뒤에 설치해 주세요.",
                   "Join the tester group first, tap “Become a tester”, then install 1–2 hours later.")
                + ' <a href="https://groups.google.com/g/snaplab-testers">' + lb("그룹 가입하기", "Join the group") + "</a>")
    if a["status"] == "review":
        return "", lb("Google 검토가 끝나면 테스트에 참여할 수 있습니다.", "You can join once Google finishes its review.")
    return "", ""


def privacy(a):
    u = a.get("privacy", "")
    return u if u.startswith("https://") else "../" + u


def page(a):
    p = a["page"]; land = p.get("orient") == "landscape"
    shots = "".join(f'<img src="../{E(s)}" alt="{E(a["short"]["en"])} {i}" loading="lazy">' for i, s in enumerate(p["shots"], 1))
    feats = "".join(f'<ul lang="{l}">' + "".join(f"<li>{E(f)}</li>" for f in a["features"][l]) + "</ul>" for l in ("ko", "en"))
    rows = [({"ko": "버전", "en": "Version"}, E(a["version"]))] + [(r["k"], bi(r["v"])) for r in a.get("spec", [])]
    if a.get("privacy"):
        rows.append(({"ko": "개인정보", "en": "Privacy"}, f'<a href="{E(privacy(a))}">' + lb("처리방침 보기", "View policy") + "</a>"))
    spec = "".join(f"<div><dt>{bi(k)}</dt><dd>{v}</dd></div>" for k, v in rows)
    age = f'<span class="age">{E(a["age"])}</span>' if a.get("age") else ""
    btn, note = cta(a)
    vid = (f'<div class="short"><iframe src="https://www.youtube-nocookie.com/embed/{a["video"]}" title="{E(a["name"]["en"])} video" '
           'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>') if a.get("video") else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(a["short"]["en"])} · SnapLab</title>
<meta name="description" content="{E(a["pitch"]["ko"])}">
<meta property="og:title" content="{E(a["name"]["ko"])}">
<meta property="og:description" content="{E(a["pitch"]["ko"])}">
<meta property="og:image" content="{SITE}{a["icon"]}">
<link rel="icon" href="../{a["icon"]}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="../assets/tokens.css">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body class="app">
<header class="nav"><div class="wrap">
<a class="mark" href="../"><i></i>SnapLab</a>
<a class="link" href="../#apps">{lb("전체 앱", "All Apps")}</a>
<button class="lang" type="button" id="lang"><span lang="ko" aria-label="Switch to English">English</span><span lang="en" aria-label="한국어로 보기">한국어</span></button>
</div></header>
<main>
<div class="wrap{" top-area" if vid else ""}"{"" if vid else ' style="padding-block:var(--s8)"'}><div>
<div class="top"><div class="icon"><img src="../{a["icon"]}" alt=""></div><h1>{bi(a["name"])}{age}</h1></div>
<p class="pitch">{bi(a["pitch"])}</p>
{f'<div class="act">{btn}</div>' if btn else ""}
{f'<p class="note">{note}</p>' if note else ""}
</div>{vid}</div>
<section class="alt" aria-labelledby="shots-h"><div class="wrap"><h2 id="shots-h">{lb("화면 미리 보기.", "Take a look.")}</h2></div>
<div class="strip{" land" if land else ""}" tabindex="0" role="group" aria-label="Screenshots">{shots}</div></section>
<section><div class="wrap cols">
<div><h2>{lb("특징", "Features")}</h2>{feats}</div>
<div><h2>{lb("정보", "Information")}</h2><dl>{spec}</dl></div>
</div></section>
</main>
<footer><div class="wrap"><span>© 2026 SnapLab</span><a href="mailto:snaplabpresent@gmail.com">snaplabpresent@gmail.com</a></div></footer>
<script src="../assets/lang.js"></script>
</body>
</html>
"""


d = json.load(open(os.path.join(ROOT, "apps.json"), encoding="utf-8"))
for a in d["apps"]:
    if a.get("page"):
        os.makedirs(os.path.join(ROOT, a["id"]), exist_ok=True)
        open(os.path.join(ROOT, a["id"], "index.html"), "w", encoding="utf-8").write(page(a))
        print("wrote", a["id"] + "/index.html")

#!/usr/bin/env python3
"""레드소파 사이트 정적 빌드: data/site.json -> public/

페이지마다 고유 title/description/canonical/OG, JSON-LD(@graph),
robots.txt, sitemap.xml, llms.txt, .htaccess(301) 를 생성한다.
"""
import json, html, os, shutil, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "public")
S = DATA["site"]
O = S["origin"]
ORG_ID = O + "/#organization"
SITE_ID = O + "/#website"
TODAY = date.today().isoformat()
SVC = {s["slug"]: s for s in DATA["services"]}
e = html.escape

NAV = [("/about/", "회사 소개"), ("/services/", "서비스"), ("/work/", "프로젝트"),
       ("/insights/", "인사이트"), ("/contact/", "문의")]

pages = []  # (path, priority) for sitemap


def org():
    a = S["address"]
    d = {
        "@type": "Organization", "@id": ORG_ID,
        "name": S["name"], "alternateName": [S["brand"], S["legalNameEn"], "redsofa"],
        "legalName": S["legalName"], "url": O + "/", "logo": O + S["logo"],
        "description": S["definition"], "email": S["email"], "telephone": S["telephone"],
        "address": {"@type": "PostalAddress", "streetAddress": a["streetKo"],
                    "addressLocality": a["localityKo"], "addressRegion": a["regionKo"],
                    "addressCountry": a["country"]},
        "areaServed": "KR",
        "knowsAbout": ["UX 컨설팅", "AI 서비스 UX", "UX/UI 디자인", "서비스 디자인",
                       "금융 앱 UX", "디자인 시스템", "브랜드 경험"],
        "sameAs": S["sameAs"],
        "memberOf": {"@type": "Organization", "name": S["memberOf"]},
    }
    if a.get("postalCode"):
        d["address"]["postalCode"] = a["postalCode"]
    return d


def website():
    return {"@type": "WebSite", "@id": SITE_ID, "url": O + "/", "name": S["name"],
            "alternateName": S["brand"], "inLanguage": "ko-KR", "publisher": {"@id": ORG_ID}}


def crumbs(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": O + p}
        for i, (n, p) in enumerate(trail)]}


def page(path, title, desc, body, h1, trail=None, extra=None, ptype="WebPage",
         og_image=None, priority="0.6"):
    url = O + path
    graph = [org(), website(), {
        "@type": ptype, "@id": url + "#webpage", "url": url, "name": title,
        "description": desc, "inLanguage": "ko-KR", "isPartOf": {"@id": SITE_ID},
        "about": {"@id": ORG_ID}, "dateModified": TODAY}]
    if trail:
        graph.append(crumbs(trail))
    graph += extra or []
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph},
                    ensure_ascii=False, indent=1)
    og = O + (og_image or S["ogDefault"])
    nav = "\n".join(
        f'        <li><a href="{p}"{" aria-current=\"page\"" if path.startswith(p) else ""}>{n}</a></li>'
        for p, n in NAV)
    bc = ""
    if trail and len(trail) > 1:
        items = "".join(
            f'<li><a href="{p}">{e(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{e(n)}</li>'
            for i, (n, p) in enumerate(trail))
        bc = f'<nav class="breadcrumb" aria-label="현재 위치"><ol>{items}</ol></nav>\n'
    doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{url}">
  <link rel="alternate" hreflang="ko" href="{url}">
  <link rel="alternate" hreflang="x-default" href="{url}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta property="og:type" content="{'article' if ptype == 'ItemPage' else 'website'}">
  <meta property="og:locale" content="ko_KR">
  <meta property="og:site_name" content="{e(S['name'])}">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="{og}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" href="/assets/img/favicon.png">
  <link rel="stylesheet" href="/assets/css/site.css">
  <script type="application/ld+json">
{ld}
  </script>
</head>
<body>
  <a class="skip" href="#content">본문 바로가기</a>
  <header class="site-header">
    <a class="logo" href="/" aria-label="레드소파 홈">REDSOFA</a>
    <nav aria-label="주요 메뉴">
      <ul>
{nav}
      </ul>
    </nav>
  </header>
  <main id="content">
    {bc}<h1>{e(h1)}</h1>
{body}
  </main>
  <footer class="site-footer">
    <p><strong>{e(S['legalName'])}</strong> ({e(S['legalNameEn'])})</p>
    <p>{e(S['tagline'])}</p>
    <address>
      {e(S['address']['full'])}<br>
      <span lang="en">{e(S['address']['fullEn'])}</span><br>
      전화 <a href="tel:{S['telephone']}">{S['telephoneDisplay']}</a> ·
      이메일 <a href="mailto:{S['email']}">{S['email']}</a>
    </address>
  </footer>
</body>
</html>
"""
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    pages.append((path, priority))


def work_card(w, level="h3"):
    s = SVC[w["service"]]
    summ = f'\n        <p>{e(w["summary"])}</p>' if w["summary"] else ""
    return f"""      <li>
        <article class="card">
          <{level}><a href="/work/{w['slug']}/">{e(w['title'])}</a></{level}>
          <p class="meta">{e(w['client'])} · {e(w['industry'])} · {e(w['platform'])} · {e(s['name'])}</p>{summ}
        </article>
      </li>"""


def creative(w):
    return {"@type": "CreativeWork", "@id": f"{O}/work/{w['slug']}/#work",
            "name": w["title"], "url": f"{O}/work/{w['slug']}/",
            "creator": {"@id": ORG_ID}, "inLanguage": "ko-KR",
            "about": SVC[w["service"]]["name"], "genre": w["industry"],
            "mentions": {"@type": "Organization", "name": w["client"]},
            **({"description": w["summary"]} if w["summary"] else {}),
            **({"temporalCoverage": w["period"]} if w.get("period") else {}),
            **({"abstract": "과제: " + w["challenge"]} if w.get("challenge") else {}),
            **({"text": " ".join(f"{label}: {w[k]}" for k, label, _ in CASE[1:] if w.get(k))
                + (f" 레드소파 역할: {w['role']}" if w.get("role") else "")}
               if any(w.get(k) for k, _, _ in CASE[1:]) or w.get("role") else {})}


CASE = [("challenge", "과제", "고객이 해결하려던 비즈니스·사용자 문제"),
        ("approach", "접근 방법", "리서치·설계·디자인에서 한 핵심 결정 2~3가지"),
        ("result", "결과", "오픈 시점, 개선 지표(가능하면 수치), 고객 반응")]


def facts_extra(w):
    out = []
    for key, label, hint in [("period", "기간", "수행 기간(예: 2024.03–2024.09)"), ("role", "역할", "레드소파의 역할(예: UX 컨설팅 · UI 디자인 · 퍼블리싱)")]:
        if w.get(key):
            out.append(f"      <dt>{label}</dt><dd>{e(w[key])}</dd>")
        else:
            out.append(f'      <!-- TODO(사실 확인): data/site.json 의 "{key}" 에 {hint} -->')
    return "\n".join(out)


def case_sections(w):
    """내용이 있는 항목만 섹션으로 출력. 빈 항목은 TODO 주석만 남겨 빈 h2가 노출되지 않게 한다."""
    out = []
    for key, label, hint in CASE:
        if w.get(key):
            out.append(f'    <section aria-labelledby="{key}">\n      <h2 id="{key}">{label}</h2>\n      <p>{e(w[key])}</p>\n    </section>')
        else:
            out.append(f'    <!-- TODO(콘텐츠): data/site.json 의 "{key}" 에 {hint} 를 넣으면 "{label}" 섹션이 생성됩니다. -->')
    return "\n".join(out)


def faq_ld(items):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}}
        for q in items]}


def faq_html(items):
    if not items:
        return ""
    qa = "\n".join(f"""      <div class="qa">
        <h3>{e(q['q'])}</h3>
        <p>{e(q['a'])}</p>
      </div>""" for q in items)
    return f"""    <section aria-labelledby="faq">
      <h2 id="faq">자주 묻는 질문</h2>
{qa}
    </section>"""


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), OUT, dirs_exist_ok=True)
    W = DATA["work"]
    featured = [w for w in W if w.get("featured")]

    # ---------- Home ----------
    svc_items = "\n".join(f"""      <li>
        <h3><a href="/services/{s['slug']}/">{e(s['name'])} <span lang="en">{e(s['nameEn'])}</span></a></h3>
        <p>{e(s['summary'])}</p>
        <p class="meta">{e(s['keywords'])}</p>
      </li>""" for s in DATA["services"])
    body = f"""    <p class="lead">{e(S['definition'])}</p>
    <p><a class="cta" href="/contact/">프로젝트 문의하기</a></p>

    <section aria-labelledby="problems">
      <h2 id="problems">우리가 함께 푸는 문제</h2>
      <!-- TODO(콘텐츠): 고객이 실제로 가져오는 비즈니스 과제 3가지를 확정해 주세요. 아래는 기존 사이트 문구 기반 초안입니다. -->
      <ul class="grid">
        <li><h3>AI를 도입했지만 현업이 쓰지 않는 서비스</h3><p>AI 기능을 사용자와 운영자가 실제 업무에서 쓸 수 있는 흐름으로 다시 설계합니다.</p></li>
        <li><h3>복잡한 금융·플랫폼 서비스의 사용성</h3><p>사용자가 예측하지 못하는 부분까지 섬세하게 설계해 핵심 업무를 단순하게 만듭니다.</p></li>
        <li><h3>채널마다 다른 브랜드 경험</h3><p>디자인 시스템과 브랜드 가이드로 웹·앱·오프라인 접점의 경험을 하나로 맞춥니다.</p></li>
      </ul>
    </section>

    <section aria-labelledby="services">
      <h2 id="services">서비스</h2>
      <ul class="grid">
{svc_items}
      </ul>
      <p><a href="/services/">서비스 전체 보기</a></p>
    </section>

    <section aria-labelledby="featured">
      <h2 id="featured">대표 프로젝트: AI 서비스</h2>
      <ul class="grid">
{chr(10).join(work_card(w) for w in featured)}
      </ul>
      <p><a href="/work/">프로젝트 {len(W)}건 전체 보기</a></p>
    </section>

    <section aria-labelledby="approach">
      <h2 id="approach">일하는 방식</h2>
      <!-- TODO(콘텐츠): 단계 이름과 산출물을 내부 방법론에 맞게 확정해 주세요. -->
      <ol class="steps">
        <li><h3>이해</h3><p>기업이 추구하는 가치와 비즈니스 목표, 사용자를 깊이 분석합니다.</p></li>
        <li><h3>설계</h3><p>문제의 본질에 맞는 서비스 구조와 경험을 설계합니다.</p></li>
        <li><h3>구축</h3><p>디자인, 인터랙션, 퍼블리싱까지 실제로 작동하는 결과물로 만듭니다.</p></li>
        <li><h3>운영·개선</h3><p>오픈 이후 운영하며 데이터와 사용자 반응으로 개선합니다.</p></li>
      </ol>
    </section>

    <section aria-labelledby="clients">
      <h2 id="clients">함께한 고객</h2>
      <ul class="clients">
{chr(10).join(f'        <li>{e(c)}</li>' for c in dict.fromkeys(w['client'] for w in W))}
      </ul>
    </section>

    <section aria-labelledby="insights">
      <h2 id="insights">인사이트</h2>
      <p>AI 서비스와 디지털 경험 설계에 대한 레드소파의 관점과 소식을 전합니다. <a href="/insights/">인사이트 보기</a></p>
    </section>"""
    page("/", f"{S['name']} {S['brand']} | AI 서비스·UX 컨설팅 회사", 
         "레드소파는 금융·통신·커머스 기업의 비즈니스를 이해하고 AI 서비스와 디지털 경험을 설계·구축하는 UX 컨설팅 회사입니다. IBK AI Hub, SKT AICC 콜봇 등.",
         body, "비즈니스를 이해하고, 경험을 설계해, AI 시대의 새로운 서비스를 만듭니다",
         extra=[{"@type": "ItemList", "name": "대표 프로젝트",
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{O}/work/{w['slug']}/"}
                                     for i, w in enumerate(featured)]}],
         priority="1.0")

    # ---------- About ----------
    body = f"""    <p class="lead">{e(S['definition'])}</p>

    <section aria-labelledby="mission">
      <h2 id="mission">Form follows experience</h2>
      <p>레드소파는 사용자에게 더 나은 환경을 제공하기 위해 변화하는 디지털 환경 속에서 끊임없이 진화합니다. 기업이 추구하는 가치를 이해하고 깊이 분석해, 창의적인 디자인과 콘텐츠로 삶의 가치를 높이고자 합니다.</p>
    </section>

    <section aria-labelledby="name">
      <h2 id="name">이름에 담은 뜻</h2>
      <dl>
        <dt>Red: Remember, Essence of Design</dt>
        <dd>세분화되는 사용자와 빠른 디지털 환경 변화 속에서도 핵심적인 본질을 잊지 않고, 언제나 초심의 태도로 최적의 경험을 설계합니다.</dd>
        <dt>Sofa: 小波, 작은 물결</dt>
        <dd>세상을 움직이는 큰 물결은 작은 물결에서 시작합니다. 레드소파는 큰 물결이 만들어지는 시작점이자 완성점을 향해 나아갑니다.</dd>
      </dl>
    </section>

    <section aria-labelledby="facts">
      <h2 id="facts">회사 정보</h2>
      <dl class="facts">
        <dt>법인명</dt><dd>{e(S['legalName'])} ({e(S['legalNameEn'])})</dd>
        <dt>주요 분야</dt><dd>{e(", ".join(x["name"] for x in DATA["services"]))}</dd>
        <dt>주요 고객</dt><dd>{e(', '.join(dict.fromkeys(w['client'] for w in W)))}</dd>
        <dt>소재지</dt><dd>{e(S['address']['full'])} (2023년 10월 판교에서 강남으로 이전)</dd>
        <dt>소속 단체</dt><dd>{e(S['memberOf'])}</dd>
        <!-- TODO(사실 확인): 대표자명, 임직원 수를 넣으면 AI 검색이 회사를 소개할 때 인용하기 좋습니다. 설립연도는 넣지 않습니다. -->
      </dl>
    </section>"""
    page("/about/", "회사 소개 | 레드소파 REDSOFA",
         "레드소파(REDSOFA)는 서울 강남에 있는 UX 컨설팅 회사로, 업무 시스템·AI 서비스 UX와 금융·플랫폼 UX를 전문으로 합니다.",
         body, "레드소파는 경험을 설계하는 UX 컨설팅 회사입니다",
         trail=[("홈", "/"), ("회사 소개", "/about/")], ptype="AboutPage", priority="0.8")

    # ---------- Services ----------
    items = "\n".join(f"""      <li>
        <article class="card">
          <h2><a href="/services/{s['slug']}/">{e(s['name'])} <span lang="en">{e(s['nameEn'])}</span></a></h2>
          <p>{e(s['summary'])}</p>
          <p class="meta">{e(s['keywords'])}</p>
        </article>
      </li>""" for s in DATA["services"])
    page("/services/", "서비스 | 레드소파 REDSOFA",
         "레드소파의 서비스: " + ", ".join(f"{x['name']}({x['nameEn']})" for x in DATA["services"]) + ".",
         f'    <p class="lead">전략에서 설계, 구축, 운영까지 디지털 서비스의 전 과정을 함께합니다.</p>\n    <ul class="grid">\n{items}\n    </ul>',
         "서비스", trail=[("홈", "/"), ("서비스", "/services/")], ptype="CollectionPage", priority="0.9",
         extra=[{"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": f"{O}/services/{s['slug']}/", "name": s["name"]}
             for i, s in enumerate(DATA["services"])]}])
    for s in DATA["services"]:
        related = [w for w in W if w["service"] == s["slug"]]
        rel = ""
        if related:
            rel = f"""    <section aria-labelledby="cases">
      <h2 id="cases">관련 프로젝트</h2>
      <ul class="grid">
{chr(10).join(work_card(w) for w in related)}
      </ul>
    </section>"""
        scope = "\n".join(f"        <li>{e(x)}</li>" for x in s["scope"])
        body = f"""    <p class="lead">{e(s['summary'])}</p>
    <p class="meta"><span lang="en">{e(s['nameEn'])}</span> · {e(s['keywords'])}</p>
    <section aria-labelledby="scope">
      <h2 id="scope">이런 일을 합니다</h2>
      <ul>
{scope}
      </ul>
    </section>
{rel}
{faq_html(s['faq'])}
    <p><a class="cta" href="/contact/">{e(s['name'])} 문의하기</a></p>"""
        extra = [{"@type": "Service", "@id": f"{O}/services/{s['slug']}/#service",
                  "name": s["name"], "alternateName": s["nameEn"], "description": s["summary"],
                  "serviceType": s["name"], "provider": {"@id": ORG_ID}, "areaServed": "KR",
                  "url": f"{O}/services/{s['slug']}/"}]
        if s["faq"]:
            extra.append(faq_ld(s["faq"]))
        desc = f"레드소파 {s['name']}({s['nameEn']}): {s['summary']} {s['keywords'].replace(' · ', ', ')}."
        page(f"/services/{s['slug']}/", f"{s['name']} | 레드소파 REDSOFA", desc, body, s["name"],
             trail=[("홈", "/"), ("서비스", "/services/"), (s["name"], f"/services/{s['slug']}/")],
             extra=extra, priority="0.8")

    # ---------- Work ----------
    groups = ""
    for s in DATA["services"]:
        ws = [w for w in W if w["service"] == s["slug"]]
        if ws:
            groups += f"""    <section aria-labelledby="g-{s['slug']}">
      <h2 id="g-{s['slug']}">{e(s['name'])}</h2>
      <ul class="grid">
{chr(10).join(work_card(w) for w in ws)}
      </ul>
    </section>
"""
    page("/work/", "프로젝트 | 레드소파 REDSOFA",
         f"레드소파가 수행한 프로젝트 {len(W)}건: IBK기업은행 AI Hub, SKT AICC 콜봇, 신한 SOL, KB Liiv Next, 현대백화점 H.Point 등 금융·AI·커머스 사례.",
         f'    <p class="lead">금융, 통신, 커머스, 문화 분야 고객과 함께 만든 디지털 서비스입니다.</p>\n{groups}',
         "프로젝트", trail=[("홈", "/"), ("프로젝트", "/work/")], ptype="CollectionPage", priority="0.9",
         extra=[{"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": f"{O}/work/{w['slug']}/", "name": w["title"]}
             for i, w in enumerate(W)]}])
    for w in W:
        s = SVC[w["service"]]
        summ = w["summary"] or ""
        summ_html = (f'    <p class="lead">{e(summ)}</p>' if summ else
                     "    <!-- TODO(콘텐츠): 프로젝트 요약 2~3문장 (무엇을, 누구를 위해, 왜) -->")
        body = f"""{summ_html}
    <dl class="facts">
      <dt>고객사</dt><dd>{e(w['client'])}</dd>
      <dt>산업</dt><dd>{e(w['industry'])}</dd>
      <dt>플랫폼</dt><dd>{e(w['platform'])}</dd>
      <dt>서비스</dt><dd><a href="/services/{s['slug']}/">{e(s['name'])}</a></dd>
{facts_extra(w)}
    </dl>
{case_sections(w)}
    <!-- 기존 상세 이미지는 <figure><img alt="화면 설명"><figcaption>설명</figcaption></figure> 로 옮겨 주세요. -->
    <p><a href="/work/">다른 프로젝트 보기</a> · <a class="cta" href="/contact/">비슷한 프로젝트 문의하기</a></p>"""
        desc = (summ if summ else f"레드소파 프로젝트 {w['title']}. 고객사 {w['client']}, 분야 {w['industry']}, 플랫폼 {w['platform']}, 서비스 영역 {s['name']}.")
        page(f"/work/{w['slug']}/", f"{w['title']} | 레드소파 프로젝트", desc[:150], body, w["title"],
             trail=[("홈", "/"), ("프로젝트", "/work/"), (w["title"], f"/work/{w['slug']}/")],
             extra=[creative(w)], ptype="ItemPage", priority="0.7")

    # ---------- Insights ----------
    arts = "\n".join(f"""      <li>
        <article class="card">
          <h2>{e(n['title'])}</h2>
          <p class="meta"><time datetime="{n['date'][:7]}">{n['date'][:4]}년 {int(n['date'][5:7])}월</time></p>
          {f"<p>{e(n['summary'])}</p>" if n['summary'] else ''}
        </article>
      </li>""" for n in DATA["news"])
    page("/insights/", "인사이트와 소식 | 레드소파 REDSOFA",
         "AI 서비스와 UX 설계에 대한 레드소파의 관점, 사내 UX 스터디, 전시·세미나 참관기와 회사 소식을 전합니다.",
         f"""    <p class="lead">AI 서비스와 디지털 경험 설계에 대한 관점과 레드소파의 소식입니다.</p>
    <!-- TODO(콘텐츠): 전문 아티클(예: 'AI 콜봇 운영 도구 UX 설계에서 배운 것')을 /insights/글-주소/ 로 추가하고 BlogPosting 스키마를 붙여 주세요. -->
    <ul class="list">
{arts}
    </ul>""",
         "인사이트", trail=[("홈", "/"), ("인사이트", "/insights/")], ptype="CollectionPage", priority="0.6")

    # ---------- Contact ----------
    body = f"""    <p class="lead">프로젝트 문의와 채용 지원은 아래 연락처로 보내 주세요.</p>
    <section aria-labelledby="inquiry">
      <h2 id="inquiry">프로젝트 문의</h2>
      <address>
        이메일 <a href="mailto:{S['email']}">{S['email']}</a><br>
        전화 <a href="tel:{S['telephone']}">{S['telephoneDisplay']}</a>
      </address>
    </section>
    <section aria-labelledby="location">
      <h2 id="location">오시는 길</h2>
      <p>{e(S['address']['full'])}</p>
      <p lang="en">{e(S['address']['fullEn'])}</p>
    </section>
    <section aria-labelledby="careers">
      <h2 id="careers">채용</h2>
      <p>UX/UI 디자인, UX/UI 기획, 퍼블리싱, 경영지원 분야에서 함께할 동료를 찾고 있습니다. 이메일로 상시 지원할 수 있습니다.</p>
      <!-- TODO(사실 확인): 현재 모집 중인 직무를 최신으로 맞춰 주세요. -->
    </section>"""
    page("/contact/", "프로젝트 문의·오시는 길 | 레드소파 REDSOFA",
         f"레드소파 프로젝트 문의 {S['email']}, {S['telephoneDisplay']}. {S['address']['full']}.",
         body, "레드소파에 문의하기", trail=[("홈", "/"), ("문의", "/contact/")], ptype="ContactPage",
         priority="0.7",
         extra=[{"@type": "ContactPoint", "contactType": "sales", "email": S["email"],
                 "telephone": S["telephone"], "availableLanguage": ["ko", "en"]}])

    write_aux(W)
    print(f"built {len(pages)} pages -> {OUT}")


def write_aux(W):
    # sitemap.xml
    urls = "\n".join(f"  <url><loc>{O}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>"
                     for p, pr in pages)
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    # robots.txt
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(f"""# 검색엔진과 AI 검색(답변 인용) 크롤러를 허용합니다.
# 모델 학습용 수집을 막으려면 GPTBot, Google-Extended, ClaudeBot, CCBot 블록을 Disallow: / 로 바꾸세요.
User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: CCBot
Allow: /

User-agent: Yeti
Allow: /

Sitemap: {O}/sitemap.xml
""")
    # llms.txt
    svc = "\n".join(f"- [{s['name']}]({O}/services/{s['slug']}/): {s['summary']}" for s in DATA["services"])
    wk = "\n".join(f"- [{w['title']}]({O}/work/{w['slug']}/): {w['client']}, {w['industry']}, {w['platform']}"
                   + (f". {w['summary']}" if w["summary"] else "")
                   + "".join(f" {label}: {w[k]}" for k, label in [("role", "역할"), ("challenge", "과제"), ("approach", "접근"), ("result", "결과")] if w.get(k))
                   for w in W)
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(f"""# {S['name']} ({S['brand']})

> {S['definition']}

- 법인명: {S['legalName']} ({S['legalNameEn']})
- 주소: {S['address']['full']}
- 연락처: {S['telephoneDisplay']}, {S['email']}

## 서비스

{svc}

## 프로젝트

{wk}

## 회사

- [회사 소개]({O}/about/)
- [인사이트와 소식]({O}/insights/)
- [문의·오시는 길]({O}/contact/)
""")
    # .htaccess (Apache): 대표 호스트·https 통일, 구 URL 301
    legacy = {"home.html": "/", "about.html": "/about/", "work.html": "/work/",
              "contact.html": "/contact/", "news.html": "/insights/"}
    legacy.update({w["legacy"]: f"/work/{w['slug']}/" for w in W})
    rules = "\n".join(f"RewriteRule ^html/{k.replace('.', '[.]')}$ {v} [R=301,L]" for k, v in legacy.items())
    host = O.split("://")[1]
    open(os.path.join(OUT, ".htaccess"), "w", encoding="utf-8").write(f"""# 대표 URL: {O}/
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html
AddDefaultCharset UTF-8

RewriteEngine On

# http -> https, non-www -> www (한 번에)
RewriteCond %{{HTTPS}} off [OR]
RewriteCond %{{HTTP_HOST}} !^{host.replace('.', '[.]')}$ [NC]
RewriteRule ^(.*)$ {O}/$1 [R=301,L]

# 구 /index.html -> /
RewriteRule ^index[.]html$ / [R=301,L]

# 구 /html/*.html -> 새 URL
{rules}
RewriteRule ^html/?$ / [R=301,L]

<IfModule mod_headers.c>
  <FilesMatch "\\.(css|js|png|jpe?g|webp|avif|svg|woff2?)$">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </FilesMatch>
</IfModule>
""")


if __name__ == "__main__":
    build()

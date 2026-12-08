# 레드소파 홈페이지 개편: SEO·GEO 정보구조

redsofa.co.kr 개편을 위한 정보구조(IA)와, 그 구조에 SEO·GEO(생성형 AI 검색) 요소를 적용한 정적 HTML입니다.
비주얼은 최소 스타일이며, 개편 디자인(Figma)을 입힐 때 **마크업·메타·구조화 데이터·URL을 그대로 유지**하는 것이 목적입니다.

## 구성

| 경로 | 설명 |
| --- | --- |
| `data/site.json` | 회사 정보, 서비스 5개, 프로젝트 17개, 소식. 콘텐츠는 여기서만 고칩니다 |
| `tools/build.py` | `data/site.json` → `public/` 생성 (Python 3, 외부 패키지 없음) |
| `static/` | CSS, 404, 파비콘, 기본 OG 이미지(임시) |
| `public/` | 빌드 결과. 웹 서버 문서 루트에 그대로 올립니다 |

```bash
python3 tools/build.py   # public/ 재생성
cd public && python3 -m http.server 8000
```

## 정보구조와 URL

```
/                                   홈 (회사 정의, 문제, 서비스, 대표 AI 프로젝트, 방법론, 고객, 인사이트)
/about/                             회사 소개 (AboutPage)
/services/                          서비스 목록 (CollectionPage + ItemList)
  /services/ux-consulting/       UX 컨설팅 (Service + FAQPage)
  /services/digital-product/     디지털 프로덕트
  /services/enterprise-ai-ux/    업무 시스템·AI 서비스 UX
  /services/brand-experience/    브랜드 경험
  /services/ai-creative/         AI 크리에이티브
/work/                              프로젝트 목록, 서비스별 그룹 (CollectionPage + ItemList)
  /work/{slug}/                     프로젝트 상세 17개 (ItemPage + CreativeWork)
/insights/                          인사이트와 소식 (기존 News)
/contact/                           문의·오시는 길·채용 (ContactPage)
```

모든 페이지 공통: `lang="ko"`, 고유 title·description, canonical, OG/Twitter, `Organization`·`WebSite`·`WebPage`·`BreadcrumbList` JSON-LD,
`header`/`nav`/`main`/`footer`/`address` 랜드마크, 페이지 주제를 담은 `h1` 1개, 크롤 가능한 `<a href>` 링크.

루트 파일: `robots.txt`(검색·AI 크롤러 허용, sitemap 안내), `sitemap.xml`(28개 URL), `llms.txt`(AI용 사이트 요약),
`.htaccess`(http/non-www → https://www 301, 기존 `/html/*.html` → 새 URL 301).

## 배포 전에 채워야 할 것

HTML 안의 `<!-- TODO(...) -->` 주석을 검색하세요.

- **사실 확인**: 대표자·임직원 수(about, 설립연도는 넣지 않음), 프로젝트별 기간과 역할, 현재 채용 직무
- **전화번호**: 기존 사이트 footer는 `02-6080-2341`, contact 페이지 '오시는 길'은 `031.698.2341`로 서로 다릅니다. 여기서는 02 번호를 사용했습니다
- **콘텐츠**: 프로젝트 17개 중 14개의 요약, 전체 프로젝트의 과제·접근·결과(`data/site.json`의 `summary`, `challenge`, `approach`, `result`), 홈 '함께 푸는 문제' 문구 확정
- **이미지**: 로고·파비콘·OG 이미지는 임시입니다. 실제 로고와 프로젝트별 OG 이미지(1200×630)로 교체하고, 상세 이미지는 `figure` + 설명형 `alt`로 넣어 주세요
- **우편번호**: `site.json`의 `address.postalCode`
- **AI 크롤러 정책**: `robots.txt`는 학습용 크롤러(GPTBot, Google-Extended, ClaudeBot, CCBot)까지 허용합니다. 학습을 막으려면 해당 블록을 `Disallow: /`로 바꾸세요
- 배포 후 Google Search Console, 네이버 서치어드바이저에 sitemap 제출

## 프로젝트 상세(Work) 페이지 규칙: AI 검색에 걸러지지 않게

메인 시안에서 대표 케이스의 과제·역할·성과를 뺐기 때문에, 이 정보는 상세 페이지에 반드시 들어가야 합니다.
상세에만 있어도 AI 검색은 읽을 수 있습니다. 아래 조건을 지키면 걸러지는 장치는 없습니다.

`data/site.json`의 각 `work` 항목에 다음 필드를 채우면 상세 페이지 HTML, `CreativeWork` JSON-LD, `llms.txt`에 함께 들어갑니다.

| 필드 | HTML | JSON-LD | llms.txt |
| --- | --- | --- | --- |
| `summary` | 리드 문단 | `description` | 포함 |
| `period` | 기간 (dl) | `temporalCoverage` | – |
| `role` | 역할 (dl) | `text` | 포함 |
| `challenge` | 과제 섹션 (h2) | `abstract` | 포함 |
| `approach` | 접근 방법 섹션 (h2) | `text` | 포함 |
| `result` | 결과 섹션 (h2) | `text` | 포함 |

디자인·개발 시 지켜야 할 것:

- 과제·역할·성과는 **이미지 안 글자가 아닌 HTML 텍스트**로 둡니다. 화면 캡처 이미지는 `figure` + 설명형 `alt`로 별도 배치합니다.
- **처음부터 펼쳐진 상태**로 보여 줍니다. 탭, 아코디언, '더보기', 호버로만 보이는 구조에 넣지 않습니다. 접힌 내용은 AI가 덜 중요하게 보거나 놓칠 수 있습니다.
- 클라이언트 JS로 나중에 불러오지 않고 **서버가 보내는 HTML에 바로** 들어가야 합니다. 많은 AI 크롤러는 JS를 실행하지 않습니다.
- 상세 페이지에 `noindex`를 넣지 않고, `robots.txt`에서 `/work/`를 막지 않습니다. 비밀유지 계약으로 공개가 어려운 수치는 비율·범위로 바꿔 씁니다.
- 메인·목록·서비스 페이지에서 상세로 가는 **`<a href>` 링크**를 유지합니다. 링크가 없으면 크롤러가 상세 페이지를 찾기 어렵습니다(`sitemap.xml`에도 포함되어 있음).

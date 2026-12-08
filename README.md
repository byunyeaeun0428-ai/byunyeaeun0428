# 레드소파 홈페이지 개편: SEO·GEO 정보구조

redsofa.co.kr 개편을 위한 정보구조(IA)와, 그 구조에 SEO·GEO(생성형 AI 검색) 요소를 적용한 정적 HTML입니다.
비주얼은 최소 스타일이며, 개편 디자인(Figma)을 입힐 때 **마크업·메타·구조화 데이터·URL을 그대로 유지**하는 것이 목적입니다.

## 구성

| 경로 | 설명 |
| --- | --- |
| `data/site.json` | 회사 정보, 서비스 4개, 프로젝트 17개, 소식. 콘텐츠는 여기서만 고칩니다 |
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
  /services/ai-service-design/                AI 서비스 설계 (Service + FAQPage)
  /services/ux-cx-strategy/                   UX·CX 전략과 리서치
  /services/digital-platform/                 디지털 플랫폼 구축·고도화
  /services/design-system-brand-experience/   디자인 시스템과 브랜드 경험
/work/                              프로젝트 목록, 서비스별 그룹 (CollectionPage + ItemList)
  /work/{slug}/                     프로젝트 상세 17개 (ItemPage + CreativeWork)
/insights/                          인사이트와 소식 (기존 News)
/contact/                           문의·오시는 길·채용 (ContactPage)
```

모든 페이지 공통: `lang="ko"`, 고유 title·description, canonical, OG/Twitter, `Organization`·`WebSite`·`WebPage`·`BreadcrumbList` JSON-LD,
`header`/`nav`/`main`/`footer`/`address` 랜드마크, 페이지 주제를 담은 `h1` 1개, 크롤 가능한 `<a href>` 링크.

루트 파일: `robots.txt`(검색·AI 크롤러 허용, sitemap 안내), `sitemap.xml`(27개 URL), `llms.txt`(AI용 사이트 요약),
`.htaccess`(http/non-www → https://www 301, 기존 `/html/*.html` → 새 URL 301).

## 배포 전에 채워야 할 것

HTML 안의 `<!-- TODO(...) -->` 주석을 검색하세요.

- **사실 확인**: 설립연도·대표자·임직원 수(about), 프로젝트별 기간과 역할, 현재 채용 직무
- **전화번호**: 기존 사이트 footer는 `02-6080-2341`, contact 페이지 '오시는 길'은 `031.698.2341`로 서로 다릅니다. 여기서는 02 번호를 사용했습니다
- **콘텐츠**: 프로젝트 17개 중 14개의 요약, 전체 프로젝트의 과제·접근·결과(`data/site.json`의 `summary`, `challenge`, `approach`, `result`), 홈 '함께 푸는 문제' 문구 확정
- **이미지**: 로고·파비콘·OG 이미지는 임시입니다. 실제 로고와 프로젝트별 OG 이미지(1200×630)로 교체하고, 상세 이미지는 `figure` + 설명형 `alt`로 넣어 주세요
- **우편번호**: `site.json`의 `address.postalCode`
- **AI 크롤러 정책**: `robots.txt`는 학습용 크롤러(GPTBot, Google-Extended, ClaudeBot, CCBot)까지 허용합니다. 학습을 막으려면 해당 블록을 `Disallow: /`로 바꾸세요
- 배포 후 Google Search Console, 네이버 서치어드바이저에 sitemap 제출

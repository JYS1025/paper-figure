<p align="center">
  <img src="docs/images/readme/hero.png" alt="Paper Figure — Draft visually. Keep it editable. A terminal-inspired brand illustration for the research-figure skills." width="100%"/>
</p>

<h1 align="center">연구의 구도를 잡고, 끝까지 편집 가능한 figure로.</h1>

<p align="center">이미지 모델의 시각 초안을 편집형 PowerPoint로.<br/>Codex·Claude·Antigravity (CLI·App·IDE)와 함께 구도를 설계하고, 설명을 재구성하고, 저장된 결과를 검토하세요.</p>

<p align="center">
  <a href="https://github.com/JYS1025/paper-figure/stargazers"><img src="docs/images/readme/badge-stars.svg" alt="GitHub stars" height="20"/></a>
  <a href="https://github.com/JYS1025/paper-figure/forks"><img src="docs/images/readme/badge-forks.svg" alt="GitHub forks" height="20"/></a>
  <a href="https://github.com/JYS1025/paper-figure/watchers"><img src="docs/images/readme/badge-watchers.svg" alt="GitHub watchers" height="20"/></a>
  <a href="docs/repository-badges.md"><img src="docs/images/readme/badge-views.svg" alt="GitHub page views in the 14 days preceding the date shown" height="20"/></a>
</p>

<p align="center"><a href="#빠른-시작"><img src="docs/images/readme/install-cli.svg" alt="Install via CLI" width="204" height="44"/></a></p>

<p align="center"><a href="#빠른-시작">빠른 시작</a> · <a href="#초안에서-편집형-figure로">결과물 보기</a> · <a href="#제작-과정">제작 과정</a> · <a href="#color-books">Color books</a> · <a href="#문서">문서</a></p>
<p align="center"><a href="README.md">English</a> · <a href="README.ko.md">한국어</a></p>

스타·포크·구독자는 매일 갱신하며, 조회수는 표시된 날짜 기준 GitHub 최근 14일 통계입니다. [집계 안내](docs/repository-badges.md).

> **Codex·Antigravity (CLI·App·IDE):** 사용 가능한 내장 이미지 기능(`generate_image` 또는 Antigravity의 `image-generator` 서브에이전트)으로 초안을 만든 뒤 편집형 PowerPoint로 재구성합니다. **Claude:** 네이티브 직접 제작으로 시작합니다. 기본 작업에 별도 서비스 선택이나 등록 단계가 없습니다. [환경별 제작 흐름](docs/claude-image-generation.md).

---

## 초안에서 편집형 figure로

시각적인 방향을 먼저 탐색하고, 글자·도형·첨자·연결선을 PowerPoint에서 수정할 수 있는 결과물로 완성합니다.

<table>
<tr>
<th width="50%">01 &nbsp; 이미지 모델의 전체 초안</th>
<th width="50%">02 &nbsp; PowerPoint 객체로 재구성</th>
</tr>
<tr>
<td valign="top"><a href="docs/images/document-evidence-draft.png"><img src="docs/images/document-evidence-draft.png" alt="문서 근거 예시를 위해 이미지 모델로 생성한 전체 구도 초안." width="100%"/></a></td>
<td valign="top"><a href="docs/images/document-evidence.png"><img src="docs/images/document-evidence.png" alt="편집 가능한 객체로 재구성한 문서 근거 예시의 실제 PPTX 렌더." width="100%"/></a></td>
</tr>
<tr>
<td>구도, 시각적 위계, 색상의 역할을 탐색합니다.</td>
<td>라벨·수식·행렬·화살표는 네이티브 객체, 픽토그램은 교체 가능한 이미지입니다.</td>
</tr>
</table>

**실제 파일로 확인하세요:** [편집형 PPTX](output/image-draft-sample-12/figure-v2.pptx) · [PDF](output/image-draft-sample-12/figure.pdf) · [전체 크기 비교](output/image-draft-sample-12/draft-vs-pptx.png) · [제작 기록](output/image-draft-sample-12/report.txt)

가상의 문서 근거 예시입니다. 최종 미리보기는 저장된 PPTX에서 렌더링했으며, 그 파일에 전체 초안 이미지를 넣지 않았습니다.

### 마스킹 이미지 모델링

![사진 패치, 가시 토큰 인코더, 마스크 토큰 복원, 디코더와 마스킹 위치의 손실로 구성한 편집형 학습 과정도.](docs/images/masked-reconstruction.png)

별도로 생성한 원본 사진 하나를 9개의 교체 가능한 그림 객체로 사용하고, 패치 번호·마스크·모듈·화살표는 네이티브 객체로 만들었습니다. 네 패치의 정체성이 각 단계에서 유지됩니다. 예측은 기호로 표시한 설명용 학습 과정도이며 실제 모델 결과가 아닙니다. [MAE](https://arxiv.org/abs/2111.06377)의 시각적 표현 원칙을 참고했습니다.

[편집형 PPTX](output/gallery-masked-reconstruction-14/figure-v2.pptx) · [PDF](output/gallery-masked-reconstruction-14/figure.pdf) · [이미지 모델 초안](output/gallery-masked-reconstruction-14/image-draft.png) · [초안 → PPTX 비교](output/gallery-masked-reconstruction-14/draft-vs-pptx.png) · [제작 기록](output/gallery-masked-reconstruction-14/report.md)

### 그래프 풀링

![8개 노드의 그래프, 명시적인 군집 할당 행렬, 3개 노드의 축약 그래프와 편집 가능한 수식.](docs/images/graph-pooling.png)

군집 영역·노드·연결선·행렬 셀·수식을 모두 PowerPoint 객체로 만들었습니다. 색상과 ID로 군집의 정체성을 함께 표시하고, 원본 그래프에서 계산한 값과 축약 행렬을 대조합니다. [DiffPool](https://arxiv.org/abs/1806.08804)을 참고한 hard assignment 예시이며, 실제 DiffPool은 soft assignment를 학습합니다.

[편집형 PPTX](output/gallery-graph-pooling-15/figure-v2.pptx) · [PDF](output/gallery-graph-pooling-15/figure.pdf) · [이미지 모델 초안](output/gallery-graph-pooling-15/image-draft.png) · [초안 → PPTX 비교](output/gallery-graph-pooling-15/draft-vs-pptx.png) · [제작 기록](output/gallery-graph-pooling-15/report.md)

두 예시는 Codex에서 제작하고 저장된 PPTX에서 미리보기를 렌더링했습니다. 제작 과정과 출력 형식의 예시이며, Claude 환경의 전체 실행 검증 결과는 아닙니다.

<details>
<summary><strong>다른 예시 보기: 미세유체 액적 선별</strong></summary>

![배양 채널, 형광 검출기, 제어기, 두 갈래 수집 경로로 구성된 편집형 액적 선별 과정도.](docs/images/microfluidic-sorting.png)

채널 경로, 액적, 라벨, 제어 연결이 네이티브 객체인 가상 과정도입니다. 장치 형상과 액적은 설명용 예시입니다.

[편집형 PPTX](output/image-first-test-03/figure.pptx) · [PDF](output/image-first-test-03/figure.pdf) · [이미지 모델 초안](output/image-first-test-03/image-draft.png) · [제작 기록](output/image-first-test-03/report.md)

</details>

## Paper Figure의 설계

![시각 초안을 편집 가능한 글자·수식·연결선·도형으로 재구성하고, 저장된 PowerPoint 파일을 렌더링해 검토하는 과정.](docs/images/readme/why-paper-figure.svg)

<table>
<tr>
<td width="50%" valign="top">
<h3>01 · 시각적 방향부터</h3>
<p>이미지 모델로 전체 구도를 탐색합니다. 초안을 검토하고 효과적인 배치와 위계를 최종 figure에 반영합니다.</p>
</td>
<td width="50%" valign="top">
<h3>02 · 개별 편집 가능한 객체</h3>
<p>PowerPoint에서 라벨, 모듈, 행렬 셀, 화살표를 수정합니다. 삽화는 독립적으로 배치하고 교체할 수 있습니다.</p>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>03 · 논문 크기에서의 디테일</h3>
<p>16개 color book을 활용하고, 실제 게재 폭에서 관계 표현, 회색조 가독성, 렌더링된 글꼴과 첨자를 검토합니다.</p>
</td>
<td width="50%" valign="top">
<h3>04 · 다음 수정까지 고려</h3>
<p>최신 PPTX에서 요청한 부분만 수정합니다. 사용자가 조정한 내용을 보존하고 저장된 결과를 확인합니다.</p>
</td>
</tr>
</table>

모델 구조도, 방법론, 과정도, 개념 설명 figure를 위한 스킬입니다. 통계 그래프와 일반 발표용 슬라이드는 범위에 포함하지 않습니다.

## 빠른 시작

### 1. 터미널에서 설치

Codex·Claude는 [skills CLI](https://github.com/vercel-labs/skills)를 사용하며 설치에는 **Node.js 22.20+**와 Git이 필요합니다. Antigravity는 전용 플러그인 번들(CLI는 `agy plugin install`, App 2.0/IDE는 플러그인 폴더 복사)을 사용합니다. ZIP을 따로 내려받을 필요는 없습니다.

Paper Figure는 GitHub 공개 저장소에서 배포합니다. GitHub 로그인이나 접근 권한 신청 없이 아래 명령으로 설치할 수 있습니다.

**Codex**

```sh
npx --yes skills@1.7.0 add https://github.com/JYS1025/paper-figure/tree/main/skills/paper-figure --agent codex --copy
```

**Claude Code**

```sh
npx --yes skills@1.7.0 add https://github.com/JYS1025/paper-figure/tree/main/ports/claude/paper-figure --agent claude-code --copy
```

**Antigravity (CLI · App · IDE)**

```sh
git clone https://github.com/JYS1025/paper-figure.git paper-figure

# Antigravity CLI (agy)
agy plugin install ./paper-figure/ports/antigravity/plugin

# Antigravity App 2.0 / IDE — 사용자 전역 (모든 워크스페이스)
mkdir -p ~/.gemini/config/plugins
cp -R ./paper-figure/ports/antigravity/plugin ~/.gemini/config/plugins/paper-figure

# Antigravity App 2.0 / IDE — 프로젝트 전용 (현재 워크스페이스)
mkdir -p .agents/plugins
cp -R ./paper-figure/ports/antigravity/plugin .agents/plugins/paper-figure
```

**Antigravity CLI**는 [`agy`](https://antigravity.google/docs/cli/install)를 먼저 설치한 뒤 `agy plugin list`로 확인하고 새 세션에서 `/paper-figure`를 호출하세요. **Antigravity App 2.0 / IDE**는 `plugin` 폴더를 `~/.gemini/config/plugins/paper-figure`(전역) 또는 `.agents/plugins/paper-figure`(프로젝트)에 복사하면 다음 턴부터 자동 로드되며 Customizations 화면에서 켜고 끌 수 있습니다(로고·추천 프롬프트 포함). 이미 저장소를 복제했다면 `git clone` 없이 실제 경로를 사용하세요. [Google의 Gemini CLI → Antigravity CLI 전환 안내](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/)에 맞춘 지원이며, `plugin.json`을 사용하지 않는 기존·기업용 Gemini CLI에서는 `ports/antigravity/plugin/skills/paper-figure/` 폴더만 스킬 경로에 직접 복사해 사용할 수 있습니다.

각 환경에 맞는 버전을 독립된 복사본으로 설치합니다. Codex·Claude 설치 명령에는 `--copy`를 유지하세요. 스킬 이름은 `paper-figure`로 같지만 제작 엔진이 다릅니다. Codex·Claude의 `skills` CLI 명령으로 모든 프로젝트에서 쓰려면 `--global`, 설치 확인을 생략하려면 `--yes`를 덧붙입니다. 업데이트는 직접 수정 내용을 백업한 후 [버전별 업데이트 안내](docs/installation.md#verify-and-update)를 따르세요.

| 범위 | Codex | Claude Code | Antigravity (CLI · App · IDE) |
|---|---|---|---|
| 프로젝트 | `.agents/skills/paper-figure/` | `.claude/skills/paper-figure/` | `.agents/plugins/paper-figure/` (App · IDE) |
| 사용자 | `~/.agents/skills/paper-figure/` | `~/.claude/skills/paper-figure/` | `~/.gemini/antigravity-cli/plugins/paper-figure/` (CLI)<br/>`~/.gemini/config/plugins/paper-figure/` (App · IDE) |

세 버전 모두 `SKILL.md` 진입점을 포함합니다. 저장소에는 Codex·Claude용 로컬 연결이 있으며, Antigravity는 전용 플러그인을 설치합니다. Antigravity는 프로젝트의 `.agents/skills/`를 사용자 전역 플러그인보다 우선 탐색하므로 대상 프로젝트에 같은 이름의 Codex 버전이 있는지 확인하세요. 스킬이 보이지 않으면 새 세션(App/IDE는 다음 턴)에서 확인하세요. [설치 상세·문제 해결](docs/installation.md).

<details>
<summary>ZIP 설치 및 claude.ai</summary>

[Codex ZIP](output/paper-figure-skill.zip) · [Claude ZIP](output/paper-figure-claude-skill.zip) · [Antigravity 플러그인 ZIP](output/paper-figure-antigravity-plugin.zip)

Codex·Claude는 압축을 푼 `paper-figure` 폴더를 위 표의 스킬 폴더에 넣습니다. Antigravity는 플러그인 ZIP을 푼 뒤 CLI에서는 `agy plugin install /path/to/extracted/paper-figure`로 설치하고, App/IDE에서는 추출한 `paper-figure` 폴더를 `~/.gemini/config/plugins/paper-figure` 또는 `.agents/plugins/paper-figure`에 복사합니다. claude.ai에서는 코드 실행·파일 생성이 가능한 환경에서 Claude ZIP을 사용자 지정 스킬로 업로드하세요. CLI는 로컬 에이전트의 스킬을 설치하며 클라우드 계정에는 업로드하지 않습니다.

</details>

### 2. 제작 방식과 도구 확인

각 환경의 기본 제작 흐름으로 진행하며, 현재 작업에서 이미 지정한 방식은 유지합니다. 서비스 선택 메뉴나 키 등록 질문으로 시작하지 않습니다.

| 기능 | Codex | Claude | Antigravity |
|---|---|---|---|
| 기본 이미지 작업 | 호스트 이미지 도구 → 편집형 재구성 | 네이티브 직접 제작 | 내장 이미지 기능(CLI `generate_image` · App/IDE `image-generator` 서브에이전트) → 편집형 재구성 |
| PPTX 제작 | 번들 Artifact Tool·Presentations | 공개 PptxGenJS·Python | 공개 PptxGenJS·Python |
| 구조 검사 | Python `lxml` | Python `lxml`, `Pillow` | Python `lxml`, `Pillow` |
| 렌더링 | 번들 렌더러 또는 PowerPoint | 사용 가능한 PPTX 렌더러 | 사용 가능한 PPTX 렌더러 |
| 수식 검토 | Python `pdfplumber` | Python `pdfplumber` | Python `pdfplumber` |

모든 방식에서 레퍼런스·관계·수식·실제 저장 파일을 검토합니다. 직접 제작은 제공된 사진과 픽토그램을 사용할 수 있으며 이미지 모델 초안을 생성했다고 표시하지 않습니다. 내장 도구가 없거나 실패하면 해당 상황을 설명하고, 다른 서비스로 자동 전환하지 않습니다.

<details>
<summary>Claude / Antigravity 제작 엔진의 로컬 환경 설정</summary>

Node.js 20+와 Python 3.10+를 사용합니다. 쓰기 가능한 Claude 또는 Antigravity 스킬 폴더에서 현재 환경을 먼저 확인합니다.

```sh
node scripts/preflight.mjs
```

패키지가 없고 설치가 허용된 환경에서는 다음 macOS/Linux 명령으로 로컬 설치할 수 있습니다.

```sh
npm install --omit=dev
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export FIGURE_PYTHON="$PWD/.venv/bin/python"
node scripts/preflight.mjs
```

LibreOffice, Poppler, 글꼴은 별도의 시스템 구성 요소입니다. 스킬 폴더 내 `.venv`는 `FIGURE_PYTHON` 미설정 시 자동 탐지됩니다. 기본 사전 점검은 제작 의존성만 확인하며 이미지 자격 증명을 조회하거나 제공자에 접속하지 않습니다. 공용 패키지 경로와 렌더링 래퍼 설정은 [Claude 환경 안내](ports/claude/paper-figure/references/claude-environment.md) 또는 [Antigravity 환경 안내](ports/antigravity/plugin/skills/paper-figure/references/antigravity-environment.md)를 참고하세요.

</details>

### 3. 만들 figure 설명

Codex에서는 `paper-figure`, Claude Code·Antigravity CLI에서는 `/paper-figure`를 호출하고, Antigravity App / IDE에서는 채팅으로 바로 요청하거나 Customizations 카드의 추천 프롬프트를 선택한 뒤 방법론, 필수 관계, 표기법, 논문 게재 폭을 알려주세요. claude.ai에서는 활성화된 Paper Figure 스킬로 작업하도록 요청합니다.

```text
폭 178mm의 편집 가능한 논문 방법론 figure를 만들어줘.

입력 → 인코더 → 잠재표현 → 디코더와 입력에서 디코더로 가는
스킵 연결을 포함해. 제공한 설명의 기호와 표기법을 유지해.

현재 앱의 기본 figure 제작 흐름을 따라줘. 글자·도형·연결선은
PowerPoint에서 편집 가능하게 만들고, 필요한 삽화는 별도 자산으로 넣어줘.
PPTX, 저장된 파일에서 렌더링한 미리보기와 검증 요약을 제공해줘.
이미지 초안을 사용하는 경우에는 선택한 초안도 포함해줘.
```

수정할 때는 최신 PPTX를 함께 전달합니다.

```text
이 최신 PPTX에서 “Decoder”만 “Reconstruction head”로 바꿔줘.
내가 수정한 위치와 색상, 나머지 내용은 유지하고 새 파일로 저장해줘.
```

## 제작 과정

Codex·Antigravity는 내장 도구가 제공되면 아래의 이미지 초안 과정을 사용합니다. Claude는 레퍼런스·배색 검토 후 직접 네이티브 제작을 기본으로 합니다. 사용자가 직접 제작을 선택한 경우에도 저장 결과 검증은 동일하게 수행합니다.

| 단계 | 수행 내용 |
|---|---|
| **1. 내용 정의** | 그리기 전에 필수 라벨, 구성 요소, 방향 관계, 수식 표기, 학습·추론 구분을 기록합니다. |
| **2. 시각 표현 검토** | 관련 논문 figure를 살펴보고, 게재 폭과 의미에 따른 색상 역할을 결정합니다. |
| **3. 전체 구도 초안** | 이미지 모델로 전체 figure를 생성·검토하고, 유지할 요소와 고칠 요소를 기록합니다. |
| **4. 편집형 재구성** | 설명 요소를 PowerPoint 객체로 만듭니다. 필요한 삽입용 이미지와 아이콘은 별도로 생성합니다. |
| **5. 저장 결과 검증** | 내용과 연결선을 검사하고 PPTX를 렌더링합니다. 수식·회색조 가독성을 확인하고 초안과 비교합니다. |

선택한 초안, 실제 프롬프트, 재구성 결정은 작업 기록으로 남깁니다. 전체 초안 이미지는 최종 PPTX에 넣지 않습니다. 기존 figure의 국소 수정은 최신 파일을 보존하며 새 구도 초안을 요구하지 않습니다. 사용자가 초안 생략이나 제공 이미지의 정확한 재현을 명시한 경우에는 그 경로를 별도로 기록합니다.

자세한 기준은 [전체 초안 제작 절차](skills/paper-figure/references/image-first.md)를 참고하세요.

## 제공 결과물

| 결과물 | 용도 |
|---|---|
| **편집형 `.pptx`** | PowerPoint에서 글자·도형·그룹·연결선을 계속 수정합니다. |
| **저장 파일의 미리보기** | 실제 PPTX에서 만든 PNG와, 렌더러가 지원하는 경우 PDF를 확인합니다. |
| **선택한 시각 초안** (이미지 생성 모드) | 재구성의 바탕이 된 구도를 확인합니다. |
| **검증 요약** | 실행한 내용·렌더링·수식 검사와 남아 있는 제약을 확인합니다. |
| **작업 자료** | 이후 수정을 위해 프롬프트, 재구성 결정, 생성 이미지, 검사 기록을 보관합니다. |

간단한 수식은 글자 크기와 첨자 위치 또는 서식을 조정한 편집형 텍스트로 만듭니다. 삽입 이미지는 독립적으로 이동·크기 조절·자르기·교체할 수 있으며, 내부 픽셀은 래스터로 유지됩니다.

## Color books

**16개 배색 조합**에 채움·외곽선·강조색, 중립색, 참고 논문의 관찰을 담았습니다. 색상은 공유 모듈, 조건 입력, 선택된 근거, 대기 상태처럼 연구 내용의 역할에 배정하고 실제 figure 안에서 검토합니다.

<details>
<summary>16개 color book 미리보기</summary>

![채움색·외곽선·강조색을 함께 제시하는 16개 color book.](skills/paper-figure/assets/color-books-index.svg)

</details>

HEX 값은 레퍼런스를 참고해 구성한 배색입니다. 원 논문에서 사용한 정확한 팔레트로 주장하지 않습니다.

[선택 지침](skills/paper-figure/references/color-books.md) · [색상 데이터](skills/paper-figure/assets/color-books.json) · [개별 카드](skills/paper-figure/assets/color-books) · [레퍼런스 분석](skills/paper-figure/references/reference-cards.md)

## 검증과 현재 지원 범위

구조 검사, 렌더링 검토, 실제 앱 편집, 독립 모델 평가는 구분하여 기록합니다.

| 검증 항목 | 기록된 결과 |
|---|---|
| 자동 회귀 검사 | 세 버전 전체 **239개 테스트**(v1.3.0 신규 32개, 패키지·XSD 39개, 수정 보존 54개 포함). 로컬 재검증에서 **235개 통과**했으며, `pdfplumber`가 필요한 PDF 추출 검사 4개는 v1.2.1(207개 통과) 검증 기록을 유지합니다. |
| 엔진·스킬 개선 (v1.3.0) | PptxGenJS 텍스트 여백 순서(`[left, right, bottom, top]`) 수정, `<a:noFill/>` 및 커넥터 잔여 채우기 제거, U자형 동일 면 엘보 경로, WebP→PNG 자동 변환, 반복 이미지 미디어 중복 제거, 논문 게재 폭 기준 타이포그래피 위계(`publicationWidthMm`/`f.pt()`, 굵은 모듈·패널 기본값, 공개 엔진 리치 텍스트·`subtitle`, `pptx.py inspect --pub-width-mm` 소형 글꼴·평탄 위계 경고), `pptx.py`의 `<a:ln>`·`<a:br/>`·`bool`·0-크기 그룹 가드 및 `images` 계약 검사, `.venv` 자동 탐지, UTF-8 출력, MIT `LICENSE` 패키지 포함, `SKILL.md` 조건부 참조 라우팅, Antigravity (CLI·App 2.0·IDE) 플러그인 메타데이터(`assets/logo.svg`, 플러그인 `README.md`, `image-generator` 서브에이전트 지원)를 반영했습니다. |
| PPTX 패키지 검증 (v1.2.1+) | 새 출력은 저장 전에 `ppt/presentation.xml` 요소 순서와 ZIP 배치를 정규화하고 포함된 오프라인 Transitional/OPC XSD 검사를 통과합니다. 기존 파일은 무손실 정규화(`pptx.py normalize`) 명령을 제공합니다. |
| 공개 제작 엔진 fixture 검사 | 새로 생성한 파일에서 연결 누락·역방향, 오래된 수정 요청, 이미지 자르기, 변경하지 않은 파일 내용 보존 등을 포함해 **33개 통과**. |
| Claude 엔진으로 복잡한 기존 figure 재구성 | 저장된 PPTX에서 **네이티브 도형 196개, 연결선 10개, 그룹 16개, 독립 이미지 1개** 유지. |
| 해당 재구성의 수식 렌더 검사 | Liberation Serif를 명시적으로 선택한 **14개 영역**에서 문자 누락·예상 밖 글꼴·작은 첨자 경고 없음. 최초 글꼴 대체 진단도 보존. |
| 세 버전 배포 패키지 | 각 ZIP을 별도로 풀어 시험 파일을 생성하고 내용·연결선·슬라이드 재정렬·보고서 경로 충돌 검사를 통과했으며 `agy plugin validate`를 통과했습니다. |

**LibreOffice 렌더링 성공은 데스크톱 PowerPoint에서 파일이 열린다는 증거가 아닙니다.** 제보된 열기 실패를 계기로 재현 가능한 `presentation.xml` 순서 결함과 v1.2.1 수정을 반영했으나, 제보자의 원본 파일과 PowerPoint 환경은 아직 재시험하지 않았으므로 해당 실패의 근본 원인은 미확정입니다. 자세한 내용은 [호환성 수정과 검증 기록](docs/pptx-compatibility-fix.md)과 [기존 파일 복구 안내](skills/paper-figure/references/pptx-compatibility.md)에 있습니다.

이 결과는 로컬 제작 엔진의 동작을 검증합니다. Claude Code·claude.ai·Antigravity 에이전트의 전체 figure 작업과 최신 이식 버전의 PowerPoint 수동 편집은 아직 검증하지 않았습니다. 기록된 렌더링 경로는 LibreOffice → PDF → Poppler입니다. 이전의 [Claude 검증 기록](docs/claude-port-validation.json), [요청 전용 연동 검사](docs/request-only-integration-validation.json), [독립 평가 후 보완 기록](docs/independent-review-fixes.md), [수정 보존 검증 기록](docs/preservation-fixes-validation.json), [내장 도구 경로 검증](docs/antigravity-native-image-validation.json)은 당시 범위와 날짜 그대로 보존했습니다.

복잡한 수식 조판, 연결선 경로 재설정, 연결된 그룹 이동에는 적절한 네이티브 편집 경로가 필요합니다. 글꼴과 렌더러에 따라 표시가 달라질 수 있습니다. 그림을 축소하면 글자와 첨자도 함께 작아지므로 실제 게재 폭에서 검토해야 합니다.

요청 시에는 출처 인식과 시각적 품질을 분리하는 [블라인드 평가 절차](skills/paper-figure/references/blind-review.md)를 사용합니다. 기존 정성 비교는 한계를 명시한 진단 기록이며, 출판된 figure에 대한 일반적인 품질 우위를 입증하지 않습니다.

## 문서

| 주제 | 안내 |
|---|---|
| CLI 설치 | [설치·업데이트·문제 해결](docs/installation.md) |
| 저장소 배지 | [집계 출처와 갱신 방식](docs/repository-badges.md) |
| 스킬 진입점 | [Codex](skills/paper-figure/SKILL.md) · [Claude](ports/claude/paper-figure/SKILL.md) · [Antigravity](ports/antigravity/plugin/skills/paper-figure/SKILL.md) |
| 제작 도구와 환경 | [Codex](skills/paper-figure/references/authoring.md) · [Claude](ports/claude/paper-figure/references/authoring.md) |
| Claude 설치 | [환경 설정](ports/claude/paper-figure/references/claude-environment.md) · [한국어 설치 안내](ports/claude/INSTALL.txt) |
| Antigravity 설치 | [플러그인 안내](ports/antigravity/plugin/README.md) · [환경 안내](ports/antigravity/plugin/skills/paper-figure/references/antigravity-environment.md) · [한국어 설치 안내](ports/antigravity/INSTALL.txt) |
| 이미지와 픽토그램 | [자료의 역할과 생성 기준](skills/paper-figure/references/visual-assets.md) |
| 수식 표기 | [편집형 조판과 렌더 검사](skills/paper-figure/references/math-typography.md) |
| 과학적 관계 | [연결 지점·집합·항목 대응](skills/paper-figure/references/relationship-review.md) |
| 기존 PPTX 수정 | [검토와 보존](skills/paper-figure/references/review-and-editing.md) |
| 평가 | [통제 비교 절차](skills/paper-figure/references/evaluation.md) · [블라인드 평가](skills/paper-figure/references/blind-review.md) |

## 저장소 구성

```text
skills/paper-figure/        Codex 스킬, 레퍼런스 분석, color book
ports/antigravity/plugin/  Antigravity 플러그인 (CLI·App·IDE, 로고·README·공개 제작 엔진 포함)
ports/claude/paper-figure/  Claude 스킬과 공개 제작 엔진
scripts/                   패키징·저장소 배지 도구
tests/                     엔진·수정 보존 검사
docs/                      설계 자료와 검증 기록
output/                    스킬 ZIP과 생성 예시
```

## 기여

재현 가능한 렌더링 결함, 과학적 관계 오류, 글꼴 문제, 레퍼런스 분석, 근거가 있는 스킬 개선을 환영합니다. 오류를 보고할 때는 실행 환경, 스킬 버전, 최소한의 설명 또는 공유 가능한 PPTX, 기대한 동작, 실제 저장 파일의 미리보기를 함께 제공해주세요.

공통 설계 지침의 변경은 모든 버전에 반영합니다. Claude 이식 폴더의 공통 엔진이나 지침을 바꾼 뒤에는 `python3 scripts/sync-antigravity-port.py`로 Antigravity 버전을 동기화합니다. 제작 엔진을 변경할 때는 관련 내용 검사와 렌더링 검토를 포함하고, 수정 기능을 시험할 때는 사용자의 수동 편집을 보존해야 합니다.

## 라이선스와 출처

Paper Figure는 별도의 제3자 고지가 적용되는 항목([ooxml-xsd NOTICE](skills/paper-figure/assets/ooxml-xsd/NOTICE.txt)의 OOXML 스키마 등)을 제외하고 [MIT 라이선스](LICENSE)로 배포됩니다. 포함된 샘플 이미지와 color book의 출처는 [자료 출처](skills/paper-figure/assets/SOURCES.md)에, 참고 논문은 [레퍼런스 분석](skills/paper-figure/references/reference-cards.md)과 색상 데이터에 기록했습니다.

---

<p align="center"><strong>연구의 다음 수정을 위해.</strong><br/>Paper Figure가 도움이 되었다면 별을 눌러 다른 연구자에게도 알려주세요.<br/><a href="#기여">기여 안내</a> · <a href="#빠른-시작">시작하기</a></p>

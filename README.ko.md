<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/paper-figure-dark.svg">
    <img src="docs/images/readme/paper-figure.svg" width="100%" alt="Paper Figure">
  </picture>
</h1>

<p align="center">
  <a href="README.md">English</a> · <strong>한국어</strong> &nbsp; | &nbsp;
  <a href="#빠른-시작">빠른 시작</a> · <a href="#예제">예제</a> · <a href="#학회-및-저널별-스타일">스타일</a> · <a href="output/style-showcase/samples.pdf">인쇄용 PDF</a>
</p>

**Paper Figure**는 Codex, Claude Code, Antigravity에서 원고와 수식, 데이터를 **편집 가능한 SVG와 PowerPoint 그림**으로 만드는 스킬입니다. 게재할 폭을 알려주면 에이전트가 코드로 그림을 그리고 저장한 파일을 그 크기에서 확인합니다.

버전 2에는 **학회·저널 18곳의 그림 138개**를 분석해 정리한 [설계 규칙 16가지](skills/paper-figure/references/design-patterns.md)가 들어 있습니다. 배색과 서체, 선 굵기를 한 번 정해 두면 본문부터 부록까지 같은 설정을 쓸 수 있습니다.

## 빠른 시작

아래 ZIP은 이 저장소의 현재 버전과 일치합니다. 설치 안내의 원격 명령은 `main`에 공개된 버전을 가져옵니다. 기존 수정본을 보관한 뒤 ZIP에서 꺼낸 `paper-figure/` 폴더를 아래 위치에 놓으세요.

| 에이전트 | 설치 파일 | 원고 프로젝트 안의 설치 위치 |
|---|---|---|
| Codex (GPT) | [스킬 ZIP](output/paper-figure-skill.zip) | `.agents/skills/paper-figure/` |
| Claude Code | [스킬 ZIP](output/paper-figure-claude-skill.zip) | `.claude/skills/paper-figure/` |
| Antigravity (Gemini) | [플러그인 ZIP](output/paper-figure-antigravity-plugin.zip) | 앱·IDE · `.agents/plugins/paper-figure/` |

Antigravity CLI에서는 `plugin.json`이 들어 있는 폴더를 지정해 `agy plugin install /path/to/paper-figure`를 실행합니다. 이 저장소 자체에는 개발용으로 Codex와 Claude Code 스킬이 이미 연결되어 있습니다. 여기서 `.agents/skills/paper-figure`는 Codex용을 가리키므로 Antigravity에서는 플러그인의 스킬을 불러왔는지 확인하세요.

[설치·실행 환경·업데이트](docs/installation.md) · [저장소에서 바로 SVG 그려보기](#예제-다시-그리기) · [검증 범위](#검증과-현재-지원-범위)

### 원고와 함께 이렇게 요청해 보세요

> paper-figure로 첨부한 원고의 카메라 모델을 177.8 mm 폭으로 그려 줘. CVPR의 `vggt-f2`를 참고해서 입력 영상부터 투영면까지 카메라별 번호와 색을 유지해 줘. 이 스타일을 `@cameras`로 저장해 줘. SVG와 PPTX 모두 편집 가능하게 만들고 흑백에서도 확인해 줘.

기존 그림을 수정할 때는 마지막으로 편집한 원본과 변경할 범위를 알려주세요. 검토만 요청하면 파일을 그대로 두고 확인한 내용을 보고합니다.

## 예제

세 그림 모두 논문의 디자인을 참고해 새로 그린 예제입니다. 장면과 수치는 원리를 설명하기 위해 만들었습니다. SVG와 PPTX에서 일러스트, 행렬, 그래프를 구성하는 도형과 글자를 각각 편집할 수 있습니다.

**[세 그림을 담은 PDF](output/style-showcase/samples.pdf)** · [갤러리·코드·데이터 ZIP](output/style-showcase.zip) · [파일별 검증 결과](output/style-showcase/checks.json)

갤러리 압축을 풀고 [`index.html`](output/style-showcase/index.html)을 열면 세 그림을 한꺼번에 흑백으로 바꾸거나 게재 폭으로 줄여 볼 수 있습니다. 실제 크기를 확인하려면 PDF를 100% 배율로 인쇄하세요.

### CVPR · 세 시점에서 등대 불빛의 위치 찾기

![서로 다른 세 방향에서 본 등대, 특징 맵과 점수 맵, 불빛에서 만나는 세 투영선](output/style-showcase/triangulation.png)

둘째 행의 연두색 카메라를 따라가면 오른쪽 아래 투영면에 닿습니다. 두 시점으로 불빛의 좌표를 구하고 세 번째 시점에서 결과를 확인했습니다. 특징 맵과 점수 맵은 원리를 설명하기 위해 그렸습니다.

[SVG](output/style-showcase/triangulation.svg) · [PPTX](output/style-showcase/triangulation.pptx) · [VGGT 그림 2 스타일](output/style-showcase/triangulation.style.json) · [카메라 좌표](output/style-showcase/triangulation.data.json) · [코드](output/style-showcase/source/triangulation.mjs)

### NeurIPS · 한 번의 학습으로 달라지는 저랭크 어댑터의 출력

![파란색으로 표시한 고정 행렬과 학습 가능한 연보라색 벡터 두 개, 갱신 행렬과 네 출력의 변화](output/style-showcase/adapter.png)

파란색은 고정한 행렬, 연보라색은 학습하는 두 벡터입니다. 이 예제에서 학습률을 0.5로 두면 네 출력이 각각 목표까지 거리의 절반만큼 이동합니다. 손실은 5에서 1.25로 줄어듭니다.

[SVG](output/style-showcase/adapter.svg) · [PPTX](output/style-showcase/adapter.pptx) · [Flamingo 그림 3 스타일](output/style-showcase/adapter.style.json) · [행렬과 기울기](output/style-showcase/adapter.data.json) · [코드](output/style-showcase/source/adapter.mjs)

### Nature · 곡선 궤적 16개의 예측 오차 비교

![한 궤적의 예측 경로, 시간별 오차 중앙값과 사분위 범위, 16개 궤적의 24시간 예측 오차 쌍](output/style-showcase/tracks.png)

**a**의 궤적에 해당하는 점 한 쌍을 **c**에서 강조했습니다. 16개 궤적 중 14개에서 회전 예측의 24시간 오차가 더 작습니다. 직진 예측이 더 정확했던 두 사례도 전체 경향과 함께 확인할 수 있습니다.

[SVG](output/style-showcase/tracks.svg) · [PPTX](output/style-showcase/tracks.pptx) · [Aurora 그림 4 스타일](output/style-showcase/tracks.style.json) · [궤적과 오차](output/style-showcase/tracks.data.json) · [코드](output/style-showcase/source/tracks.mjs)

<details>
<summary>예제 더 보기 · 그래프, 토큰 선택, 신호, 결측치</summary>

| 예제 | 살펴볼 점 | 편집 파일과 코드 |
|---|---|---|
| 그래프 축약 | 무방향 간선 11개를 양방향으로 세면 인접행렬 원소의 합은 22입니다. PPTX의 연결선은 노드에 붙어 있습니다. | [SVG](output/paper-examples/coarsening.svg) · [PPTX](output/paper-examples/coarsening.pptx) · [입력](skills/paper-figure/examples/coarsening.json) · [코드](skills/paper-figure/examples/coarsening.mjs) |
| 토큰 선택 | 2, 4, 5번 토큰이 인코더에 들어갑니다. 보조 경로는 훈련할 때만 씁니다. | [SVG](output/paper-examples/token-encoding.svg) · [PPTX](output/paper-examples/token-encoding.pptx) · [검증 기준](skills/paper-figure/examples/token-encoding.json) · [코드](skills/paper-figure/examples/token-encoding.mjs) |
| 주파수 변화 | 0.50초일 때 가장 강한 주파수는 18 Hz입니다. 그림 폭은 89 mm입니다. | [SVG](output/paper-examples/chirp.svg) · [코드](skills/paper-figure/examples/chirp.mjs) |
| 공간 이웃 | 같은 점 26개에서 반경을 고정할 때와 개수를 고정할 때를 비교합니다. | [SVG](output/design-examples/neighborhoods.svg) · [PPTX](output/design-examples/neighborhoods.pptx) · [코드](skills/paper-figure/examples/neighborhoods.mjs) |
| 추적 실험 | 오차 측정값이 빠진 위치에도 지연 시간은 남습니다. | [SVG](output/design-examples/tracking-ablation.svg) · [코드와 데이터](skills/paper-figure/examples/tracking) |

[초기 예제 검증](output/paper-examples/checks.json) · [응용 예제 검증](output/design-examples/checks.json) · 이미지 초안을 활용한 이전 버전의 [마스킹 복원](output/gallery-masked-reconstruction-14)과 [그래프 풀링](output/gallery-graph-pooling-15)

</details>

## 학회 및 저널별 스타일

[오프라인 스타일 카탈로그](skills/paper-figure/assets/style-books.html)를 내려받아 브라우저에서 여세요. [학회·저널별 ID 목록](skills/paper-figure/references/style-books.md#venue-lookup)에서도 원하는 사례를 찾을 수 있습니다.

![같은 데이터 네 개에 두 스타일을 적용한 모습. B의 점수는 5로 유지되고 두 번째 행에서 1위로 이동한다.](docs/images/readme/style-comparison.svg)

같은 정렬 과정을 두 가지 스타일로 그렸습니다. `vggt-f2`는 세리프 서체를 쓰고 연결선을 외곽선보다 두 배 굵게 그립니다. `flamingo-f3`는 고정폭 서체를 쓰고 외곽선을 더 굵게 그립니다. 양쪽 모두 **B**가 둘째 행에서 1위로 이동하는 과정을 따라갈 수 있습니다.

1. **어떤 관계를 보여줄지 고릅니다.** 학회·저널이나 논문명, 그림 유형으로 검색하세요. [분석 대상](docs/atlas-design-study.md)은 논문 75편이며 그중 그림 35개를 정밀 검토했습니다. 출판처 8곳은 각각 한 편에서 얻은 사례입니다. 게재 폭과 필수 서체는 실제 투고 지침을 따르세요.
2. **색과 글자, 선의 역할을 정합니다.** 직접 설계한 16개와 논문 속 벡터 도형의 채움색을 추출한 12개를 합친 **배색 28개**에 **서체 조합 11개**, 글자 크기 체계 3개, 선 스타일 3개를 조합합니다. 데이터에서 색이 뜻하는 값과 단위는 유지하세요. 글꼴 파일은 별도로 준비합니다.
3. **프로젝트에 저장합니다.** 브라우저의 ‘이름 붙여 저장’은 해당 브라우저에서만 유지됩니다. ‘JSON’으로 내보내거나 ‘호출문 복사’로 에이전트에 전달하세요. 스킬에서 `@cameras`로 저장한 파일은 작업 폴더의 `figure-styles/cameras.json`입니다.

위 그림의 왼쪽 미리보기는 저장소 루트에서 아래 명령으로 만들 수 있습니다. 이미 `@cameras`가 있다면 다른 이름을 사용하세요.

```sh
node skills/paper-figure/scripts/styles.mjs list CVPR --rule identity
node skills/paper-figure/scripts/styles.mjs save vggt-f2 @cameras \
  --note "Camera 1 = apricot, 2 = leaf, 3 = sky"
node skills/paper-figure/scripts/styles.mjs preview @cameras cameras.svg
```

> 부록 그림에도 `@cameras`를 적용해 줘. 기존 카메라 번호와 사진, 축 범위는 유지해 줘.

[스타일 데이터](skills/paper-figure/assets/style-books.json) · [저장과 적용](skills/paper-figure/references/style-books.md#save-and-apply) · [서체와 색 비교](skills/paper-figure/assets/type-color/index.html) · [새 참고 그림 분석법](skills/paper-figure/references/learn-from-figures.md)

<details>
<summary>직접 설계한 배색 16개 펼쳐보기</summary>

![채움색, 외곽선과 강조색을 함께 보여주는 16개 팔레트](skills/paper-figure/assets/color-books-index.svg)

[선택 지침](skills/paper-figure/references/color-books.md) · [색상 데이터](skills/paper-figure/assets/color-books.json) · [개별 카드](skills/paper-figure/assets/color-books) · [서체와 색 선택법](skills/paper-figure/references/type-and-color.md)

</details>

## 예제 다시 그리기

전체 저장소를 내려받고 루트 폴더에서 다음 명령을 실행하면 새 폴더에 등대 그림을 만듭니다. SVG를 그리는 데는 Node.js만 있으면 됩니다.

```sh
node output/style-showcase/source/triangulation.mjs figure-demo svg
```

`figure-demo/`에는 SVG, 카메라 좌표, 스타일 JSON과 레이블·그룹·채움색의 검증 기준이 저장됩니다. 두 형식을 함께 만들려면 새 폴더를 지정하고 마지막 인수를 `both`로 바꾸세요. PPTX 생성 시 Codex는 호스트의 Artifact Tool과 Presentations 환경을, Claude Code와 Antigravity는 PptxGenJS와 Python을 사용합니다.

저장한 SVG를 게재 폭으로 렌더링하고 파일 안의 요소를 검사하려면 [검증 도구](docs/installation.md#runtime-and-image-setup)를 준비한 뒤 저장소 루트에서 실행하세요.

```sh
python3 skills/paper-figure/scripts/render.py \
  figure-demo/triangulation.svg figure-demo/proof \
  --contract figure-demo/triangulation.contract.json
```

Codex에서 도구를 찾지 못하면 [실행 환경 설정](skills/paper-figure/references/codex-environment.md)을 확인하세요. 기존 예제 파일 8개는 [일괄 실행 스크립트](run-paper-examples.sh)로 다시 만들 수 있습니다.

## 검증과 현재 지원 범위

- **편집** — 새 벡터 그림의 기본 형식은 SVG입니다. SVG에서 노드를 옮기면 연결 경로도 조정해야 합니다. PowerPoint에서는 도형에 연결선을 붙일 수 있습니다. 내보낸 뒤 한 파일에서 편집한 내용은 다른 형식에 자동 반영되지 않습니다.
- **렌더링** — [세 예제](output/style-showcase/checks.json)의 SVG와 PPTX에서 텍스트 169개가 일치했고 삽입된 비트맵은 없었습니다. PDF는 LibreOffice로 PPTX를 렌더링해 만들었으며 Liberation 계열 대체 서체를 사용했습니다. 최종 글꼴은 사용 중인 편집기에서 확인하세요.
- **검증 범위** — [패키지 검사](docs/validation/atlas-packages.json)는 세 배포판을 로컬에서 실행한 결과입니다. 데스크톱 PowerPoint의 실제 편집 동작과 각 모델이 독립적으로 그림을 만드는 능력은 별도 검증이 필요합니다. [버전 2 검증 기록](docs/v2-validation.md)

## 문서

| 주제 | 안내 |
|---|---|
| 스킬 진입점 | [Codex](skills/paper-figure/SKILL.md) · [Claude Code](ports/claude/paper-figure/SKILL.md) · [Antigravity](ports/antigravity/plugin/skills/paper-figure/SKILL.md) |
| 실행 환경 | [Codex](skills/paper-figure/references/authoring.md) · [Claude Code](ports/claude/paper-figure/references/claude-environment.md) · [Antigravity](ports/antigravity/plugin/skills/paper-figure/references/antigravity-environment.md) |
| 그림 분석 | [Figure Atlas](scripts/figure_atlas/README.md) · [설계 분석](docs/atlas-design-study.md) · [한 단 폭 예제 16개 생성 코드](skills/paper-figure/examples/patterns.py) |
| 그림 제작 | [수식 표기](skills/paper-figure/references/math-typography.md) · [과학적 관계](skills/paper-figure/references/relationship-review.md) · [시각 자료](skills/paper-figure/references/visual-assets.md) · [이미지 초안](skills/paper-figure/references/image-first.md) |
| 수정과 평가 | [기존 편집 내용 보존](skills/paper-figure/references/review-and-editing.md) · [비교 절차](skills/paper-figure/references/evaluation.md) · [블라인드 평가](skills/paper-figure/references/blind-review.md) |

## 기여

오류를 보고할 때는 에이전트와 스킬 버전, 기대한 결과, 문제를 재현할 수 있는 최소 예제와 저장 파일의 미리보기를 첨부해 주세요. 공통 코드는 `skills/paper-figure/`에서, 이식용 PowerPoint 어댑터는 `ports/claude/paper-figure/`에서 관리합니다. `python3 scripts/sync-antigravity-port.py`로 두 배포판에 반영한 뒤 `--check`를 붙여 다시 확인합니다. 배너와 스타일 비교 그림은 Node.js가 설치된 환경에서 `python3 scripts/build-readme-assets.py`로 다시 만들 수 있습니다.

## 라이선스와 출처

[MIT 라이선스](LICENSE)를 적용하며, 외부 스키마에는 [별도 고지](skills/paper-figure/assets/ooxml-xsd/NOTICE.txt)가 있습니다. [자료 출처](skills/paper-figure/assets/SOURCES.md)와 [참고 논문](skills/paper-figure/references/reference-cards.md)을 확인하세요. 원문 PDF와 그림을 잘라낸 이미지는 배포 카탈로그에서 제외했습니다.

---

<p align="center">
  <a href="https://github.com/JYS1025/paper-figure/stargazers"><img src="docs/images/readme/badge-stars.svg" alt="GitHub stars" height="20"/></a>
  <a href="https://github.com/JYS1025/paper-figure/forks"><img src="docs/images/readme/badge-forks.svg" alt="GitHub forks" height="20"/></a>
  <a href="https://github.com/JYS1025/paper-figure/watchers"><img src="docs/images/readme/badge-watchers.svg" alt="GitHub watchers" height="20"/></a>
  <a href="docs/repository-badges.md"><img src="docs/images/readme/badge-views.svg" alt="GitHub page views in the 14 days preceding the date shown" height="20"/></a>
</p>

<p align="center"><a href="docs/repository-badges.md">저장소 배지 집계 방식</a> · <a href="#빠른-시작">빠른 시작</a></p>

# 논문 그림 138개를 새 도해에 적용하는 법

**같은 모양이 같은 비교를 뜻하지는 않는다.** 두 줄로 나열한 이미지가 같은 대상의 전후일 수도 있고, 서로 짝지을 수 없는 독립 시행일 수도 있다. 그 차이에 따라 간격, 표식, 축과 범례를 결정하도록 [paper-figure](../skills/paper-figure/SKILL.md)에 16가지 설계 규칙을 추가했다.

| 행과 열에 공통 조건이 있는가? | 선택한 한 사례가 전체 결과를 대표하는가? |
|---|---|
| ![각도와 길이를 교차한 경우와 독립적인 반복](../skills/paper-figure/assets/design-patterns/grid.svg) | ![4번에서 B의 오차가 더 작지만 전체 여섯 번에서는 세 번만 작다](../skills/paper-figure/assets/design-patterns/claim.svg) |
| 왼쪽 격자에는 빠진 조합이 있다. 오른쪽 묶음에는 짝을 정할 근거가 없다. | 한 시험의 시간 경과와 전체 시험의 최종 오차를 분리했다. 네 번째 시험을 오른쪽에서도 찾을 수 있다. |

두 그림 모두 독립적으로 만든 합성 예제다. 원문을 검토하려면 로컬 `output/figure-atlas/design/index.html`을 연다. **원문에서 확인하기**에서 사례 두 개를 고르고, 그림이나 번호를 누르면 구도와 관찰 지점을 확인할 수 있다. **규칙 가져가기**로 현재 조합의 지침을 재사용한다. 아래로 내려가면 한 단 폭 예제와 해설이 보인다. 오른쪽 위 **적용 예제**에는 더 큰 두 그림과 편집 파일이 있다.

## 학회·저널에서 출발해 팔레트로 보관하기

[18개 학회·저널의 스타일 팔레트](../skills/paper-figure/assets/style-books.html)는 75편의 그림 138개를 각각 하나의 선택 항목으로 제공한다. 같은 조합을 공유하는 사례도 있다. CVPR 19편·28개와 Nature 10편·24개처럼 논문 수와 그림 수를 따로 표시했다. 8개 출판처는 논문 한 편만 들어 있다. Nature, Nature Methods, Nature Neuroscience, Nature Ecology & Evolution은 독립적인 목록으로 관리한다.

1. 학회·저널과 그림 유형을 선택한다. **정밀 검토만**으로 추천 35개를 좁히거나 원문 분석 갤러리의 **팔레트로 저장**에서 해당 항목으로 이동한다.
2. 색의 역할과 선, 서체를 조정한다. **원문 관찰과 선택한 조합의 출처**에서 도해와 배색이 서로 다른 논문에서 왔는지 확인한다. 원문 벡터의 불투명 채움색 35개를 묶은 12개 배색과 직접 설계한 16개 배색을 구분했다. 직접 정한 외곽선과 글자색, 권장 서체 목록은 편집을 위한 선택이다. 미리보기는 같은 네 점수를 순위순으로 옮기는 합성 자료이며 색이 부족하면 중립색에 ID를 붙인다.
3. **이름 붙여 저장**으로 같은 브라우저에 보관한다. 다른 기기나 새 스킬에서도 쓰려면 **JSON**을 보관하거나 **호출문 복사**를 쓴다. 개별 조합 파일에는 적용 규칙, 점검 항목, 출처, 색의 역할 메모, 실제 값이 들어 있다. 브라우저 저장소에만 있는 이름은 스킬이 자동으로 읽을 수 없다.
4. 원고 폴더에서 `$paper-figure 방금 선택한 조합을 @실험도로 저장해 줘`처럼 요청하면 `figure-styles/실험도.json`을 남긴다. 이후 `@실험도`로 다시 지정한다. [ID와 명령어](../skills/paper-figure/references/style-books.md)에서 출판처별 사례와 사용법을 확인할 수 있다.

### 저장 파일 세 가지로 비교하기

세 예제 모두 A는 2, B는 5, C는 1, D는 4다. 오른쪽에서 점수순으로 정렬했을 때 ID가 바뀌지 않아야 한다. 원래 사례의 과학적 의미와 합성 예제의 비교 목적은 다르다. 배색에서 가져온 역할 메모는 새 도해에 적용할 때 참고한다.

| CVPR · MAE | NeurIPS · Flamingo | Nature · Aurora |
|---|---|---|
| ![관측과 마스크, 복원에 사용한 색](../output/design-examples/figure-styles/cvpr-mae.svg) | ![고정폭 글자와 파랑 강조](../output/design-examples/figure-styles/neurips-flamingo.svg) | ![작은 패널과 제한된 강조색](../output/design-examples/figure-styles/nature-aurora.svg) |
| [저장한 조합](../output/design-examples/figure-styles/cvpr-mae.json) · [편집용 PPTX](../output/design-examples/figure-styles/cvpr-mae.pptx) | [저장한 조합](../output/design-examples/figure-styles/neurips-flamingo.json) | [저장한 조합](../output/design-examples/figure-styles/nature-aurora.json) |

세 JSON은 브라우저의 **JSON 불러오기**로 연다. 처음 두 예제는 원문 도형의 색을 적용했다. Aurora는 기존 `ink-cobalt` 배색을 결합했다. 이 예제의 7 pt 글자는 기본 점검 기준인 7.5 pt보다 작아 경고가 표시된다. 원고의 크기 지침과 실제 출력에서의 가독성을 확인한다.

## 색감과 서체를 함께 선택하기

**[색감·서체 비교 열기](../skills/paper-figure/assets/type-color/index.html)**에서 **색만 비교**와 **서체만 비교**를 차례로 눌러 본다. **자유 조합**을 고르면 양쪽에서 독립적으로 바꿀 수 있다. **한 단 폭**은 88.9 mm를 CSS에서 환산한 값이다. 실제 종이 크기는 출력 배율에 의존한다.

| Mamba에서 온 옅은 면 | VGGT에서 온 세 프레임 색 | Flamingo에서 온 파랑 강조 |
|---|---|---|
| [![옅은 세 면](../skills/paper-figure/assets/type-color/mist-sans.svg)](../skills/paper-figure/assets/type-color/mist-sans.svg) | [![살구색 녹색 파란색](../skills/paper-figure/assets/type-color/apricot-sans.svg)](../skills/paper-figure/assets/type-color/apricot-sans.svg) | [![짙은 파랑과 두 옅은 색](../skills/paper-figure/assets/type-color/blue-sans.svg)](../skills/paper-figure/assets/type-color/blue-sans.svg) |
| 세 면의 밝기가 비슷해서 경계와 문자에 의존한다. | 색을 따라 지점이 어디로 이어지는지 확인한다. | 왼쪽의 짙은 파랑에 시선이 쏠린다. 세 지점을 동등하게 볼 때 적합한지 점검한다. |

합성 예제의 관측값은 A에서 6개, B에서 2개, C에서 1개다. 9개 전체를 평균하면 3.33이고 세 지점 평균에 같은 가중치를 주면 5.00이다. 흑백에서도 A·B·C와 구간의 폭만으로 이 차이를 읽을 수 있어야 한다. 세 그림은 글꼴이 같다. 같은 배색에 [세리프](../skills/paper-figure/assets/type-color/mist-serif.svg)와 [고정폭](../skills/paper-figure/assets/type-color/mist-mono.svg)을 써 보면 같은 8.5 pt라도 행 이름의 폭이 달라진다.

원문에서 **측정한 채움색**과 예제에 **새로 지정한 역할**은 [설정 파일](../skills/paper-figure/examples/type-color.json)에서 구분했다. 특히 Flamingo의 짙은 블록, 새로 학습하는 층과 배경을 여기서는 서로 다른 세 지점에 할당해 배색의 효과를 살폈다. 글꼴 파일은 포함하지 않는다. 예제의 글꼴 목록은 후보 순서이며 기기에 따라 실제 렌더링이 다를 수 있다.

### 어떤 글자를 측정했나

그림 138개를 모두 검사했다. 112개에서 수평 영문·숫자의 조판 크기를 확인했고 이 중 110개에서 서체명을 식별했다. 2개는 PDF 내부의 익명 식별자만 남았다. 나머지 26개는 신뢰할 수 있는 글자 표본이 없어 미확인으로 표시했다. 추천 35개에는 표본을 얻지 못한 경우도 포함하여 색과 글자의 역할에 대한 관찰을 각각 기록했다.

- **크기**　12자 이상 남은 그림 109개의 그림별 조판 크기 중앙값은 **6.50 pt**다. 가운데 50%는 5.59–7.24 pt다. 첨자와 눈금도 포함한다. 이를 기본값으로 쓰면 작은 원문 글자를 더 작은 단 폭에 넣을 위험이 있다. 새 도해는 원고에 맞춰 가장 작은 필수 레이블부터 정한다.
- **서체**　한 계열이 한 그림에서 여러 번 쓰여도 한 번만 셌다. Helvetica Neue 30개(16편), Times New Roman 12개(11편), Nimbus Roman No9 L 12개(10편), Arial 11개(11편), Helvetica 10개(7편)다. 한 그림에 여러 계열이 함께 쓰일 수 있다. Helvetica Neue가 쓰인 그림 중 24개가 Nature에 실렸다. 학술지 구성의 영향을 고려해야 한다.
- **위치 대조**　PDF의 문자 행렬을 적용한 크기와 글자 외곽의 높이를 구분했다. MAE 그림 1에서는 PDF 글꼴 크기 1에 세로 배율 6.332가 적용됐다. ViT 그림 1의 보이지 않는 Helvetica와 ALOHA 그림 4에서 텍스트층을 숨겨도 표시가 달라지지 않는 글자를 제외했다. PDFium의 글꼴·크기·색 조합마다 대표 위치를 골랐다. [별도 판독기](../scripts/figure_atlas/verify_fonts.py)로 587곳 모두에서 같은 글꼴 식별자와 크기를 확인했다. 같은 위치의 서체와 세로 크기를 검사한 결과이며 모든 글자의 가독성까지 증명하지는 않는다.
- **화면색**　127개에서 흰색에 가깝지 않은 단색 영역을 찾았다. 원문 카드의 **색감과 서체**를 펼쳐 위치를 확인한다. 예를 들어 수관 높이 지도에서 검출되는 짙은 보라는 관측량에 대응한다. 도식의 배경이나 모듈 색으로 바로 채택할 근거가 없다.

### 무엇을 새 그림에 옮길까

| 그림 | 관찰 | 적용할 조건 |
|---|---|---|
| Mamba 그림 3 | 범례는 Open Sans Regular 6.16 pt, 짧은 연산명은 Condensed Bold 8.22 pt, 블록명은 SemiBold 10.27 pt | 긴 설명과 짧은 연산의 폭이 다르다. 축소 후 내부 공간이 막히면 글자를 억지로 압축하지 않고 레이아웃을 바꾼다. |
| CLIP 그림 1 | 제목·모듈은 Helvetica, 행렬 기호는 Times New Roman, 프롬프트 예시는 Courier New | 글의 종류를 구별해야 할 때만 다른 서체를 도입한다. |
| Flamingo 그림 3 | Roboto Mono 일반 7.33 pt와 굵은 6.67 pt가 공존한다. | 표제를 키우기 전에 굵기와 여백만으로 위계가 읽히는지 본다. |
| Kilosort4 그림 5 | 6.5 pt 글자가 셀 바탕에 따라 검정·흰색으로 바뀐다. | 가장 어두운 칸과 가장 밝은 칸뿐 아니라 전환점 부근의 작은 부호를 먼저 확인한다. |
| ConvNeXt 그림 2 | 짧은 막대에서 흰 숫자 일부가 옅은 배경에 걸린다. | 숫자가 온전히 들어가지 않으면 막대 바깥으로 옮기고 잉크도 바꾼다. |

[스킬의 적용 지침](../skills/paper-figure/references/type-and-color.md) · [9개 조합 재생성 코드](../skills/paper-figure/examples/type_color.py) · [원문 출처와 판본](../skills/paper-figure/references/reference-cards.md#atlas-sources)

## 무엇을 추출했나

논문 75편의 1차 선별본 138개를 모두 열어 관찰과 적용법을 따로 기록했다. 이 중 추천 35개는 34편에서 왔다. 이들은 원문 캡션에 비추어 구도, 선과 색의 역할, 해석이 깨지는 조건을 다시 검토했다. 비교에 필요한 3개를 더해 38개 그림에 108개 위치를 표시했다. 각 그림을 주된 판단 하나로 분류하되 새 작업에서는 여러 규칙을 결합할 수 있다. 논문 수는 규칙별로 중복을 제거했다.

아래의 규칙 이름은 [스킬의 실행 지침](../skills/paper-figure/references/design-patterns.md)으로, 오른쪽 열은 **편집 가능한 SVG**로 이어진다. [원문 판본과 쪽수](../skills/paper-figure/references/reference-cards.md#atlas-sources)와 [그림별 분석 기록](../scripts/figure_atlas/study.json)을 함께 남겼다.

| 규칙 | 논문 / 그림 | 무엇을 유지하고 어떻게 검증하는가 | 한 단 폭 예제 |
|---|---:|---|---|
| [Identity](../skills/paper-figure/references/design-patterns.md#identity) | 8 / 9 | 위치가 바뀌어도 남은 항목과 새로 삽입한 기호를 구분한다. | [압축과 복원](../skills/paper-figure/assets/design-patterns/identity.svg) |
| [Expand](../skills/paper-figure/references/design-patterns.md#expand) | 10 / 11 | 전체 경로와 반복 단위의 입출력을 맞춘다. 확대를 연산으로 세지 않는다. | [반복 한 번의 내부](../skills/paper-figure/assets/design-patterns/expand.svg) |
| [Variant](../skills/paper-figure/references/design-patterns.md#variant) | 8 / 8 | 대안의 공통 포트를 맞춘 뒤 달라진 연산을 가려 본다. | [덧셈과 곱셈](../skills/paper-figure/assets/design-patterns/variant.svg) |
| [Scope](../skills/paper-figure/references/design-patterns.md#scope) | 11 / 11 | 신호가 흐르는 경로와 가중치를 갱신하는 범위를 따로 표시한다. | [학습과 추론](../skills/paper-figure/assets/design-patterns/scope.svg) |
| [Translate](../skills/paper-figure/references/design-patterns.md#translate) | 11 / 11 | 표현이 바뀔 때 하나의 표본이 어디에 얼마나 기여했는지 따라간다. | [사건에서 빈도로](../skills/paper-figure/assets/design-patterns/translate.svg) |
| [Geometry](../skills/paper-figure/references/design-patterns.md#geometry) | 5 / 6 | 좌표계를 한 번만 계산한다. 연산이 영향을 주는 범위만 바꾼다. | [이웃 격자](../skills/paper-figure/assets/design-patterns/geometry.svg) |
| [Planes](../skills/paper-figure/references/design-patterns.md#planes) | 5 / 6 | 같은 위치와 다른 단면을 투영한 뒤 층의 의미를 쓴다. | [높이가 다른 두 단면](../skills/paper-figure/assets/design-patterns/planes.svg) |
| [Detail](../skills/paper-figure/references/design-patterns.md#detail) | 12 / 13 | 확대 영역 하나로 위치, 크기, 축척 막대를 함께 변환한다. | [같은 위치의 2배 확대](../skills/paper-figure/assets/design-patterns/detail.svg) |
| [Grid](../skills/paper-figure/references/design-patterns.md#grid) | 9 / 9 | 두 조건의 교차 실험에만 공통 행과 열을 준다. | [조합과 반복](../skills/paper-figure/assets/design-patterns/grid.svg) |
| [Event](../skills/paper-figure/references/design-patterns.md#event) | 7 / 8 | 글자를 옮겨도 안내선 끝은 원래 시간에 둔다. | [접촉과 해제](../skills/paper-figure/assets/design-patterns/event.svg) |
| [Delta](../skills/paper-figure/references/design-patterns.md#delta) | 5 / 5 | 기준과 뺄셈 순서를 정하고 차이는 영점에서, 비용은 별도 축에서 읽는다. | [점수 변화와 시간](../skills/paper-figure/assets/design-patterns/delta.svg) |
| [Facets](../skills/paper-figure/references/design-patterns.md#facets) | 8 / 10 | 같은 화면 위치가 같은 수치인지 거꾸로 계산한다. | [전압과 전류](../skills/paper-figure/assets/design-patterns/facets.svg) |
| [Join](../skills/paper-figure/references/design-patterns.md#join) | 9 / 9 | 조건 ID로 이어 붙인다. 결과가 빠지거나 기준이 추가돼도 다음 항목이 밀리지 않아야 한다. | [결측과 추가 기준](../skills/paper-figure/assets/design-patterns/join.svg) |
| [Matrix](../skills/paper-figure/references/design-patterns.md#matrix) | 5 / 6 | 행과 열의 인덱스를 따로 둔다. 방향을 뒤집어 값과 주변 합계를 읽어 본다. | [방향 전이](../skills/paper-figure/assets/design-patterns/matrix.svg) |
| [Maps](../skills/paper-figure/references/design-patterns.md#maps) | 4 / 6 | 같은 지역이라도 서로 다른 물리량에는 독립적인 범례를 둔다. | [높이와 표준편차](../skills/paper-figure/assets/design-patterns/maps.svg) |
| [Claim](../skills/paper-figure/references/design-patterns.md#claim) | 10 / 10 | 단일 사례를 가려도 전체 결론이 성립하는지 확인한다. | [한 시험과 전체](../skills/paper-figure/assets/design-patterns/claim.svg) |

## 비슷해 보여도 다른 결정을 내린 사례

- **VGGT 그림 2와 MAE 그림 1**　VGGT에서는 프레임 소속과 카메라 토큰의 종류를 동시에 추적한다. MAE에서는 보이는 패치를 모으면서 간격이 사라지고 나중에 원래 자리를 다시 쓴다. 둘 다 토큰을 다루지만, 모든 단계의 열 길이를 같게 만들면 MAE가 생략한 계산이 가려진다.
- **TokenVerse 그림 7과 ControlNet 그림 7**　전자는 두 자세와 세 조명의 여섯 조합을 표현한다. 후자는 한 조건의 여러 결과를 나란히 보여 준다. 패널 간격과 머리글을 결정하기 전에 행끼리 같은 실험 단위인지 확인한다.
- **Kilosort4 그림 5와 ReVISit 2 그림 4**　조건을 행에 둔 뒤 결과를 열로 돌리거나 기준선을 추가하면 위치 대응이 깨진다. 대응하는 행을 유지할 수 있는 경우도 있다. 양쪽의 순서가 달라도 같은 실험 ID로 수치를 찾을 수 있도록 한다.
- **Aurora 그림 4와 수관 높이 그림 2**　Aurora에서는 같은 색 척도여도 열마다 비교 대상 예보가 다를 수 있다. 수관 지도는 같은 공간과 단위를 공유해도 높이와 불확실성의 의미와 범위가 다르다. 좌표, 물리량, 비교 표본을 별도로 확인한다.

## 선과 색을 어떻게 옮길 것인가

14개 그림에서 역할을 확인한 벡터 경로 67개를 측정했다. 선 28개, 채움 39개다. PDF 내부의 경로 색과 변환을 읽었으며, 겹침이나 투명도에 따라 최종 화면색은 달라질 수 있다. 아래 수치는 해당 경로의 실제 값이다. 새 도해에서는 [색과 선의 위계](../skills/paper-figure/references/visual-design.md#choose-a-visual-hierarchy)를 결정할 때 어느 속성을 바꿀지 참고한다.

| 원문 | 관찰 | 옮길 판단 |
|---|---|---|
| MAE 그림 1 | `#808285` 테두리 0.396 pt, 같은 색의 화살표 0.792 pt | 조밀한 모듈 사이에서 흐름이 약하면 선 굵기를 구분한다. |
| CLIP 그림 1 | 격자 `#999999`, 인코더 `#82B366`, 연결 `#4D4D4D`가 모두 0.449 pt | 작은 셀의 간격이 좁다면 명암으로 구분한다. |
| Mamba 그림 3 | 내부 윤곽 0.514 pt, 연결 0.770 pt, 바깥 틀 1.156 pt | 바깥 틀이 실제 연산의 범위를 나타낼 때만 위계를 준다. |
| FlashAttention 그림 1 | 두 도해의 HBM `#58A24E`, SRAM `#F38E27`, 별도 시간 막대 `#4E79A7` | 대상이 같으면 같은 색을 쓰고 측정값으로 넘어갈 때는 축과 색의 의미를 다시 정한다. |

### 같은 그림에서 선만 바꿨을 때

| [굵기 차이](../skills/paper-figure/assets/line-styles/weight.svg) | [명암 차이](../skills/paper-figure/assets/line-styles/tone.svg) | [외곽 범위 강조](../skills/paper-figure/assets/line-styles/frame.svg) |
|---|---|---|
| ![모듈보다 두꺼운 연결](../skills/paper-figure/assets/line-styles/weight.svg) | ![명암이 다른 격자와 연결](../skills/paper-figure/assets/line-styles/tone.svg) | ![바깥 틀이 굵은 연산 도해](../skills/paper-figure/assets/line-styles/frame.svg) |

같은 입력과 연산, 글자 위치와 크기, 셀 채움, 화살촉 크기를 그대로 두고 세 원문의 측정값을 새 도해에 적용했다. 예컨대 MAE에서 읽은 모듈 테두리의 값을 이 예제에서는 격자와 바깥 틀에도 썼다. 어떤 선에 어떤 역할을 줄지는 새로 정한 해석이다. 로컬 페이지의 **선 스타일 비교**에서 원문, 흑백 보기, [측정값과 적용 역할](../skills/paper-figure/examples/line-styles.json), [생성 코드](../skills/paper-figure/examples/line_styles.py)를 확인할 수 있다.

### 표본의 분포와 측정 한계

전체 138개 영역의 폭/높이 중앙값은 2.08이고 가운데 50%는 1.32–2.77이다. 모델 구조 23개는 2.48, 정량 그래프 18개는 1.51, 지도·공간 10개는 0.99다. 잘라낸 영역의 폭 중앙값은 158.57 mm다. 비전·머신러닝과 Nature 계열에 편중된 선별 표본이며, 같은 논문이 여러 그림을 제공한다. 이 수치로 최적 비율이나 학술지 규정을 추정하지 않는다.

- PDF를 144 dpi로 렌더링한 뒤 RGB 최솟값이 245 이상인 비율과 최댓값과 최솟값의 차이가 32 이상인 비율을 측정했다. 전자의 중앙값은 정량 그래프에서 78.9%, 결과 비교에서 20.35%다. 흰 물체와 배경, 사진을 포함하므로 여백을 할당할 때 쓸 목표치로 해석할 수 없다.
- 표시 검사를 통과한 영문 대문자와 숫자가 12개 이상인 90개에서 글자 외곽 높이의 그림별 중앙값을 구했다. 그 중앙값은 4.32 pt다. 글꼴 크기나 제목·본문 권장치와 다르다. 윤곽선으로 변환한 글자와 래스터 글자는 측정 대상에서 빠진다.

## 새 문제에서 확인한 결과

### 1. 이웃의 정의를 바꾼 경우

![반경 고정과 최근접 4개 비교](../output/design-examples/neighborhoods.png)

[SVG](../output/design-examples/neighborhoods.svg) · [PowerPoint](../output/design-examples/neighborhoods.pptx) · [좌표와 예상 집합](../skills/paper-figure/examples/neighborhoods.json) · [생성 코드](../skills/paper-figure/examples/neighborhoods.mjs)

같은 26개 표본에서 반경 5 m로 선택하면 A와 B에 각각 8개와 2개가 포함된다. 최근접 네 개를 선택하면 반경은 3 m와 7 m가 된다. 5 m 막대에서 단위 길이를 복원해 SVG와 PPTX 각각의 52개 표본 위치, 경계, 선택 상태를 원자료와 대조했다. PPTX에는 기본 도형과 글상자 79개, 그룹 9개가 있으며 삽입 이미지는 없다. 177.8 mm에 놓은 LibreOffice의 PDF 출력에서 글자 크기 범위는 7.99–12 pt였다. 이 환경에서는 Arial을 Liberation Sans로 대체했다.

### 2. 이전에 보지 않은 추적 실험을 그린 경우

![여섯 설정의 두 조건별 오차 변화와 지연 시간](../output/design-examples/tracking-ablation.png)

[SVG](../output/design-examples/tracking-ablation.svg) · [원자료와 Python 코드](../skills/paper-figure/examples/tracking) · [수치 대조 테스트](../tests/test_design_examples.py)

독립된 Astra 실행에서 새 스킬의 사본과 섞어 놓은 합성 CSV 두 개로 178 mm 도해를 제작했다. 오차는 각 조건의 S0 대비 차이를, 지연 시간은 별도 축의 절대값을 사용했다. S1의 Drift 오차는 결측이고 지연 시간 6.3 ms는 남아 있다. 두 CSV의 행 순서를 각각 뒤집어도 SVG 바이트가 같았다. 저장한 눈금에서 값을 역산해 점 12개와 0이 아닌 변화 막대 9개를 확인했다. 결과물은 편집 가능한 텍스트 101개와 그룹 27개로 구성했다.

이 사례는 한 번의 새 과제 적용 시험이다. 모델 간 성능이나 스킬 적용의 인과적 효과를 평가하지 않았다. 예제가 배포본에 포함된 뒤에는 회귀 검사에만 쓰고 새 과제 평가에서 제외한다.

## 실행과 한계

[스킬 사용법](../skills/paper-figure/SKILL.md) · [다른 참고 그림에서 추출](../skills/paper-figure/references/learn-from-figures.md) · [갤러리 재생성 및 부분집합 분석](../scripts/figure_atlas/README.md) · [파일별 렌더링 기록](../output/design-examples/checks.json) · [배포본별 확인 결과](validation/atlas-packages.json)

```sh
# 외부 의존성 없이 한 단 폭 SVG를 새 폴더에 생성한다.
python3 skills/paper-figure/examples/patterns.py .build/new-studies
python3 skills/paper-figure/examples/line_styles.py .build/line-styles
python3 skills/paper-figure/examples/type_color.py .build/type-color

# 해당 호스트의 내보내기 도구와 렌더러가 준비된 환경에서 실행한다.
./run-paper-examples.sh .build/design-masters .build/design-work neighborhoods tracking-ablation
python3 -m unittest discover -s tests
python3 -m unittest discover -s scripts/figure_atlas
python3 scripts/verify-paper-packages.py --full
```

Codex, Claude, Antigravity 압축 파일을 각각 새 폴더에 풀어 로컬 엔진으로 SVG 6개와 PPTX 4개를 생성하고 검사했다. 각 배포본의 [한 단 폭 SVG 16개](../skills/paper-figure/assets/design-patterns)는 [제공한 코드](../skills/paper-figure/examples/patterns.py)로 다시 그려 바이트 일치와 렌더링을 확인했다. 선 스타일 세 가지도 재생성하고 선의 색·굵기와 화살촉의 색 이외의 속성이 모두 같은지 검사했다. 색감·서체 예제 9개도 각 배포본에서 다시 그려 원본과 대조했다. [팔레트 검사](../tests/test_style_books.py)에서는 138개 사례와 2,772개 조합의 저장·복원 및 비교 페이지에서 받은 개별 설정 JSON 9종을 검사했다. 별도로 2,772개 조합을 336 × 144 px로 렌더링해 각 레이블 자리에 배경과 다른 픽셀이 남는지 확인했다. FlashAttention에서 가져온 녹색 `#58A24E` 위에 작은 세리프 숫자를 썼을 때 획이 흐려져 새 예제의 글자를 검정으로 조정했다. 픽셀 존재 검사는 모든 인쇄 환경의 가독성을 보장하지 않는다. 로컬 회귀 검사 280개와 그림 자료 분석 도구 검사 29개가 모두 통과했다. 데스크톱 PowerPoint에서 직접 편집하거나 종이에 인쇄한 결과는 포함하지 않는다. 외부 논문 도판, PDF와 개인 검토 기록은 스킬 ZIP에 넣지 않는다.

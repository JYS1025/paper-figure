# Figure Atlas · 논문 그림 수집과 검토

이 도구는 공개 PDF에서 참고할 그림을 찾고, 편집자가 확인한 도판만 한 파일에 모은다. 원문과 검토용 이미지는 프로젝트 로컬에 보관한다. SVG나 PPTX를 만드는 스킬 패키지에는 포함하지 않는다.

## 열어서 검토하기

저장소 루트의 `output/figure-atlas/index.html`을 브라우저로 연다. 서버와 인터넷 연결이 없어도 그림, 설명, 검색, 비교 기능을 쓸 수 있다. 원문 바로가기는 같은 폴더의 `pdf/`를 사용한다. 온라인 PDF와 게재처 링크는 클릭했을 때 외부 사이트를 연다.

- **추천**을 누르면 먼저 살펴볼 그림이 남는다. 그림 유형과 분야, 게재처, 연도, 검토 상태를 조합해 줄일 수 있다.
- **주제별 비교**에서 편집자가 짝지은 예시를 보고, 원하는 두 그림은 각각 **비교**를 누른 뒤 **나란히 보기**로 연다. 새 필터를 적용해도 비교 대상은 유지된다.
- 개별 그림에서 확대, 드래그, 원문 대조, 메모가 가능하다. `/`로 검색하고 상세 화면에서 방향키로 이동한다. `1`은 채택, `2`는 보류, `3`은 제외다. 한 번 더 누르면 판단이 해제된다.
- **검토 기록 → 기록 내보내기**로 JSON을 보관한다. 브라우저의 로컬 저장소는 파일 위치와 브라우저 설정에 따라 유지되지 않을 수 있다. 불러올 때 원본의 SHA-256, 페이지, 영역이 모두 일치하는 미기록 항목만 추가한다. 기존 판단이나 메모를 덮어쓰지 않는다.
- `index.html#vggt-f2`처럼 그림 ID를 붙이면 해당 도판을 바로 연다. `index.html#compare=maps`는 지도 비교를 연다.

그림을 선별한 다음에는 [설계 규칙 재현 방법](#그림별-해석과-설계-규칙-재현하기)에 따라 분석 페이지를 만든다.

## 첫 수집본

2017–2026년의 학회 및 저널 18곳에서 논문 75편, 그림 138개를 선별했다. 추천 35개와 주제별 비교 7쌍을 제공한다. 원문 76편을 조사했으며, 최초 12쪽까지의 캡션 탐색과 육안 대조를 병행했다. 본문 참조와 중복이 자동 후보 수에 섞인다. 정규식으로 놓친 그림은 페이지에서 직접 확인했다. 이 표본은 비전과 머신러닝 및 Nature 계열의 비중이 크다.

각 그림의 `focus`는 구성에 관한 관찰이다. 권리자, 학회, 저널이 매긴 품질 순위는 없다. 추천과 사용자의 채택 여부는 독립적이다. 실험 조건과 저작권, 데이터 출처를 유지하면서 향후 검토자가 고른 표현만 분석할 수 있도록 출처 및 경계 정보를 남겼다.

| 위치 | 내용 |
|---|---|
| `scripts/figure_atlas/catalog.json` | 첫 선별본의 출처, 글, 순서, 7개 비교 주제, 그림별 PDF 영역 |
| `output/figure-atlas/index.html` | 이미지가 내장된 검토 페이지 |
| `output/figure-atlas/catalog.json` | 렌더링 크기, 이미지 해시, 검출한 텍스트 길이가 추가된 목록 |
| `output/figure-atlas/pdf/` | 원문 전용 기본 경로. 별도의 시스템 다운로드 폴더를 사용하지 않는다. |
| `output/figure-atlas/screening.json` | 최초 76개 원문 파일 검증값, 탐색량, 선별 여부를 기록한 로컬 조사표 |
| `.build/atlas-intake/candidates/` | `scan`으로 생성하는 미확정 후보와 페이지별 미리보기 |

첫 조사표는 최초 작업 당시의 기록이다. 기본 `fetch`와 `build`는 선별한 75편으로 갤러리를 재현한다. 로컬 조사표가 있으면 `fetch --catalog output/figure-atlas/screening.json`으로 보관한 76편 전부를 확인할 수 있다.

## 로컬 실행

명령은 모두 저장소 루트 기준이다. 만들어진 HTML을 볼 때는 Python이 필요 없다. 재생성 시에는 Python 3.12와 WebP 지원 Pillow로 확인한 버전을 사용한다.

```sh
python3 -m venv .build/atlas-env
.build/atlas-env/bin/python -m pip install -r scripts/figure_atlas/requirements.txt
source .build/atlas-env/bin/activate
python3 scripts/figure_atlas/atlas.py verify --check-pdfs
python3 -m unittest discover -s scripts/figure_atlas -p 'test_*.py'
```

PDF가 없어도 갤러리와 내장 이미지, 목록의 일치 여부는 `verify`만으로 확인할 수 있다.

```sh
python3 scripts/figure_atlas/atlas.py fetch
python3 scripts/figure_atlas/atlas.py build --jobs 3
python3 scripts/figure_atlas/atlas.py verify --check-pdfs
```

- `fetch`는 이미 존재하는 정상 파일을 다시 받지 않는다. 공개 HTTPS 원문을 순차적으로 읽고 임시 파일을 같은 폴더 안에서 검증한 뒤 최종 이름으로 보관한다. HTML 응답, 동일한 원문, 판본의 해시 불일치, 유효하지 않은 PDF는 중단 또는 실패 기록 대상으로 처리한다. 접근이 제한된 사이트에서는 공개본을 합법적으로 확보해 지정된 파일명으로 프로젝트에 넣을 수 있다.
- 원본이 수정돼 SHA-256이 달라지면 새 항목으로 검토한다. 기존 검토를 새 판본에 자동 적용하지 않는다. 같은 논문이라도 arXiv와 게재본에서 그림 번호나 페이지가 바뀔 수 있다.
- `build`는 작업별 독립 프로세스로 원문 영역을 렌더링한다. 이미지 해시, 크기, 중복, 빈 영역과 원문 목록 일치를 검사한다. 결과물을 여러 묶음으로 나누려면 서로 다른 `--catalog`와 `--out output/figure-atlas/<batch>`를 지정한다. 모든 묶음은 기본 PDF 폴더를 공유할 수 있다.
- 관리 대상은 `output/figure-atlas`, `.build/atlas-intake`, 이 도구 폴더와 현재 지정된 추가 경로다. 상한은 **3,000,000,000바이트**이며 `--budget-mb 1000`처럼 낮출 수 있다. 파일 하나는 96 MB까지 받는다. 교체 전 기존 파일과 새 임시 파일을 함께 센다. 위 기본 트리 안에 묶음을 두고 수집 명령을 순차 실행한다. `--jobs`는 내부 렌더링 병렬도만 조절한다. 이미 받은 원문은 자동 삭제하지 않는다.

## 새 논문을 선별본에 추가하기

1. `output/figure-atlas/incoming/queue.json`에 새 공개 원문을 나열한다. `version`과 개별 논문의 `id`, `file`, `source`가 필요한 최소 입력이다. `id`에는 영문 소문자, 숫자, 하이픈을 쓴다. 제목과 저자, 게재처, 연도 등은 스캔 전이나 선별 화면에서 보완한다. 공개본의 `source`는 PDF 자체의 URL이다. 게재 페이지나 DOI 링크는 `publication`으로 구분한다.

```json
{
  "version": 1,
  "papers": [
    {
      "id": "sample-2026",
      "file": "sample-2026.pdf",
      "source": "https://example.org/sample-2026.pdf"
    }
  ]
}
```

위 주소는 형식을 보여 주기 위한 예시다. 실제 원문 주소로 바꾼다.

2. 이번 묶음만 가져와 확인한다. 기본 범위는 처음 12쪽, 그림 번호 1–12다. `--pages`와 `--max-figure`로 조절할 수 있다. 모든 페이지를 대량으로 캐시하지 않도록 논문을 작은 묶음으로 처리한다.

```sh
python3 scripts/figure_atlas/atlas.py fetch --catalog output/figure-atlas/incoming/queue.json
python3 scripts/figure_atlas/atlas.py scan --catalog output/figure-atlas/incoming/queue.json \
  --out output/figure-atlas/incoming/pages --pages 12
```

3. `output/figure-atlas/incoming/pages/index.html`을 열어 캡션과 실제 그림을 대조한다. 열을 넘는 도판, 본문에 언급된 그림, 캡션이 위에 있는 그림, 텍스트가 없는 PDF는 페이지에서 영역을 다시 그린다. 축·범례·패널 문자를 살리고 본문을 제외한다. 확인한 그림마다 유형, 짧은 제목과 재사용할 만한 표현을 기록한다. 서지 정보를 확인하고 논문별 JSON을 `output/figure-atlas/incoming/`에 저장한다. 중복된 번호는 목록에서 해당 그림을 열어 수정한다.

4. 원본 목록을 유지하면서 새 목록을 별도 파일로 합친다. 아래 `sample-2026-figures.json`은 실제로 내보낸 파일명으로 바꾼다. `--add` 뒤에 여러 파일을 나열할 수 있다. 여러 차례 추가할 때는 직전에 합친 목록을 `--catalog`로 넘긴다.

```sh
python3 scripts/figure_atlas/atlas.py merge \
  --add output/figure-atlas/incoming/sample-2026-figures.json \
  --out output/figure-atlas/combined.json
python3 scripts/figure_atlas/atlas.py build --catalog output/figure-atlas/combined.json \
  --out output/figure-atlas/combined
python3 scripts/figure_atlas/atlas.py verify --catalog output/figure-atlas/combined.json \
  --out output/figure-atlas/combined --check-pdfs
```

## 채택한 자료를 다음 단계로 넘기기

내보낸 검토 파일을 `output/figure-atlas/reviews.json`으로 보관했다면 아래 명령으로 채택한 그림만 뽑는다. 다른 묶음은 해당 원본 목록을 `--catalog`로 지정한다. `--out`은 새 파일명을 사용한다.

```sh
python3 scripts/figure_atlas/atlas.py selected \
  --review output/figure-atlas/reviews.json \
  --out output/figure-atlas/accepted.json
```

출력의 `paper`에는 원문 URL, 게재처, 판본, SHA-256과 파일명이 담긴다. `figure`에는 ID, 번호, 원문 쪽수, 영역, 유형과 관찰이 들어가며 `note`에 검토자 메모가 남는다. PDF 쪽수는 1부터 세고 영역은 페이지 왼쪽 위를 원점으로 한 `[왼쪽, 위, 오른쪽, 아래]` 포인트 단위다. `text_chars`는 영역에서 검출한 공백 제외 글자 수다. 글자가 검출돼도 전체 그림의 객체별 편집 가능성은 별도로 확인한다.

## 그림별 해석과 설계 규칙 재현하기

로컬 분석 페이지 `output/figure-atlas/design/index.html`에서 규칙마다 두 원문을 대조한다. 사례 선택 메뉴와 아래의 작은 그림으로 비교 대상을 바꾼다. **추천 그림 정밀 검토**에서 원하는 그림으로 이동한 뒤 상세 내용을 펼치거나 그림을 누른다. 번호는 관찰 지점, 색과 선 표본은 실제로 측정한 PDF 경로의 외접 범위를 표시한다. **선 스타일 비교**는 세 가지 선 위계를 같은 도해에 적용한다. 표본 중 필요한 측정값이 없는 경우 버튼이 숨겨진다. **규칙 가져가기**는 현재 두 사례에 맞춰 문장을 만든다. **적용 예제**는 새 데이터로 만든 편집 파일을 연다. 각 규칙의 한 단 폭 예제는 흑백 보기를 지원한다.

카드의 **색감과 서체**에서 단색과 글자 표본을 누르면 해당 위치를 표시한다. 검색창에서 `Open Sans`, `ArialMT`, `#E2F0D9`처럼 글꼴명과 색을 찾을 수 있다. **색감·서체 비교**는 Mamba 그림 3, VGGT 그림 2, Flamingo 그림 3이 함께 있고 측정 근거가 일치할 때 [아홉 가지 조합](../../skills/paper-figure/assets/type-color/index.html)을 연다. 브라우저로 HTML을 직접 열 수 있다.

설계 노트 완성 후 `python3 scripts/figure_atlas/atlas.py build`로 원래 갤러리를 다시 만들면, 원문 판본과 그림 영역이 전부 일치할 때 상단 요약과 개별 상세 창에 **설계 노트** 링크가 추가된다. 저장된 판단과 메모는 HTML에 쓰지 않는다.

예를 들어 `design/index.html#grid`는 비교 구조를, `design/index.html#mae-f1/vggt-f2`는 지정한 순서의 두 사례를 연다. 두 그림을 지정할 때는 같은 규칙에 속하는 ID를 쓴다. 그림이 하나만 남은 규칙에는 그 하나만 표시한다.

```sh
# 1차 선별본 전체의 관찰과 추천 35개 정밀 검토가 한 페이지에 들어간다.
python3 scripts/figure_atlas/distill.py --scope curated
python3 scripts/figure_atlas/distill.py --scope curated --verify

# 필요할 때 별도 범위 하나를 선택한다.
python3 scripts/figure_atlas/distill.py --scope priority
python3 scripts/figure_atlas/distill.py --review output/figure-atlas/reviews.json
python3 scripts/figure_atlas/distill.py --accepted output/figure-atlas/accepted.json
```

- `--scope curated`는 선별 목록 전체, `--scope priority`는 추천 목록이다. `--review`와 `--accepted`에는 앞서 저장한 실제 파일 경로를 넣는다. 개인 기록에서는 **채택**만 남긴다. 판본 또는 영역이 바뀌거나 선택이 비어 있으면 중단한다. 범위 지정은 필수다.
- 기본 출력은 순서대로 `design`, `design-priority`, `design-review`, `design-accepted`다. 같은 범위로 다시 실행하면 그 경로의 보고서 세 파일을 갱신한다. 이전 결과를 보존하려면 `--out output/figure-atlas/새이름`으로 분리한다. PDF 폴더에는 쓸 수 없다. 검토자 메모를 보고서로 옮기지 않는다.
- `index.html`에는 비교에 필요한 이미지가 포함된다. `design.md`는 한국어 설계 노트다. `evidence.json`에는 근거 ID, 원문 정보, 영역, 관찰 및 측정값이 들어간다. `--verify`는 원본을 다시 렌더링하고 세 파일의 내용 및 페이지 안의 상대 경로도 확인한다.
- 빈도와 요약 수치는 선택 범위에서 다시 계산한다. 범위를 줄여도 기본 규칙의 기원은 1차 선별본이다. 개인 취향에 맞춘 새 규칙이 필요하면 `--study`로 별도 분석본을 지정한다. 원문과 개인 판단은 로컬에 둔다.

### 색과 글자 표본의 의미

[측정 코드](appearance.py)는 압축 전 144 dpi 렌더링에서 주변 3 × 3픽셀이 모두 같은 RGB인 중심점만 센다. 세 채널이 모두 245 이상이면 뺀다. 전체의 0.025% 이상이면서 중심점 16개 이상인 색 중 최대 여섯 가지를 표시한다. `flat_colors`의 `pct`는 해당 색 중심점 수를 전체 픽셀 수로 나눈 백분율이다. 얇은 선은 이 방법으로 잡히지 않을 수 있다. 측정 이미지나 사진에서도 단색이 나오므로 의미가 확인된 경로의 `marks`와 분리한다.

`type_samples`는 같은 그림의 글꼴 식별자, 세로 배율을 적용한 조판 크기, 원래 채움색이 같은 영문자와 숫자를 묶는다. 6자 대문자 부분집합 접두사만 떼고 실제 식별자를 보존한다. 계열 집계는 알려진 접두사를 묶고, 익명 이름은 빼며, 같은 그림에서 한 번만 센다. 좌표는 대표 문자열 하나의 외접 범위다. 문자 내용을 따로 저장하지 않는다.

- 회전·기울임, 비표시, 기호 전용 서체, 이름을 읽지 못한 경우와 불투명 채움을 확인할 수 없는 표본은 제외한다. 비표시 모드와 가려진 글자는 구분한다. 후보 글자를 메모리에서만 숨기고 똑같이 렌더링한 후 원상 복구한다. 문자 외곽 안에서 한 채널이라도 5 이상 변한 픽셀이 있어야 남긴다. 여러 층이 겹치거나 문자 매핑이 잘못된 경우 완전히 분리되지 않을 수 있다.
- `type_pt`는 수평 영문자·숫자 12개 이상에서 계산한 크기의 중앙값이다. `glyph_height_pt`는 표시 검사를 거친 대문자·숫자 12개 이상에서 측정한 외곽 높이의 중앙값이다. 기준이 다른 두 표본이다. 점 단위는 PDF 기본 사용자 단위를 가정하며 특수 배율이 설정된 문서는 별도 확인한다.
- `distill.py --scope curated --verify` 후 선택적으로 `python3 scripts/figure_atlas/verify_fonts.py`를 실행하면 다른 엔진으로 대표 위치를 대조한다. 이 추가 검사에는 `pdfplumber`가 필요하며 0.11.9에서 확인했다. 다른 분석본은 `--report`로 `evidence.json`을 지정한다. 대표 영역의 수평 중심선을 지나는 문자 중 가로 오차 0.12 pt 내에 겹치고 글꼴 식별자가 같으며 조판 크기 차이가 0.011 pt 미만인 표본을 찾는다. 색과 가시성은 이 추가 검사에서 판정하지 않는다.

### 판본과 관찰을 함께 관리하기

[study.json](study.json)에는 직접 판독한 그림별 관찰과 설계 규칙이 들어간다. 새 그림을 위한 빈 항목은 다음처럼 만든다.

```sh
python3 scripts/figure_atlas/distill.py --scope curated \
  --catalog output/figure-atlas/combined.json \
  --worksheet output/figure-atlas/incoming/study-next.json
```

1. 원문과 캡션을 대조한다. `lock`은 원본 PDF의 SHA-256, 그림 ID, 페이지와 영역에 의존한다. 기존 항목의 판본이나 영역이 바뀌었으면 분석본을 복사하고 해당 행을 복사본에서 빼고 `--study 복사본`으로 새 작업지를 만든다. 변경된 영역은 다시 판독한다.
2. `seen`에 실제로 보이는 사실, `reuse`에 새 문제에서 시험할 수 있는 적용법을 쓴다. `rule`로 주된 설계 결정 하나를 연결한다. 기존 결정으로 설명할 수 없으면 `rules`에 독자의 질문, 고정할 것과 바꿀 것, 그리는 법, 오독 검사, 다른 방식을 쓸 조건을 추가한다. 다른 규칙 `related`와 합성 예제 `exercise`는 선택 사항이다. `exercise`를 넣을 때는 `skills/paper-figure/assets/design-patterns/규칙ID.svg`도 추가한다.
3. 정밀 검토한 그림에는 `detail.layout`, `detail.contrast`, `detail.stress`를 적는다. 색과 글자의 상호작용을 확인하면 `detail.style`을 더한다. `regions`와 `probes`의 `xywh`는 잘라낸 그림의 왼쪽 위가 원점인 **백분율 [x, y, 폭, 높이]**다. 원문 쪽 전체를 기준으로 한 `box`와 다르다. `probes`는 PDF 벡터 객체의 외접 범위와 `fill` 또는 `stroke`를 지정한다. 위치 오차가 각 값에서 0.08%p 미만인 경로를 찾고 서로 다른 색이나 굵기가 겹치면 중단한다.
4. 작업지를 저장한 뒤 같은 `--catalog`에 `--study output/figure-atlas/incoming/study-next.json --out output/figure-atlas/design-next`를 더해 실행한다. 완성된 원문 갤러리의 위치가 다르면 `--gallery`도 지정한다. `--verify`로 다시 검사한다. 기본 작업지와 달리 개인 분석본은 출력 폴더에 둔다.

[측정 해석과 검증 결과](../../docs/atlas-design-study.md) 및 [스킬의 추출 지침](../../skills/paper-figure/references/learn-from-figures.md)을 함께 참고한다. 독립 테스트는 `python3 -m unittest discover -s scripts/figure_atlas`로 실행한다. 네트워크나 실제 논문 파일을 사용하지 않는다.

## 학회별 팔레트 갱신

[style-map.txt](style-map.txt) 한 행은 배색, 서체, 선, 적용할 그림 ID 순서다. [style_books.py](style_books.py)는 전체 분석본의 공개 가능한 항목만 골라 `assets/style-books.json`과 단일 HTML을 만든다. [브라우저 화면](style-books.html)과 스킬 CLI는 같은 `style-core.mjs`를 실행한다. 새 도판은 원문과 맞춰 읽고 ID를 한 번만 배정한다. 배색의 원문 위치는 `VECTOR`에서 도형 순서와 함께 선택한다. 새 학술지는 `FOCUS`에 실제 사례와 읽을 지점을 기록하고 스킬의 [선택 지침](../../skills/paper-figure/references/style-books.md)을 갱신한다. 투고 요건은 이 표본으로 추정하지 않는다.

```sh
python3 scripts/figure_atlas/distill.py --scope curated
python3 scripts/figure_atlas/style_books.py
python3 scripts/figure_atlas/style_books.py --check
python3 scripts/figure_atlas/distill.py --scope curated --verify
```

## 출처와 이용 범위

그림별 원문과 판본은 목록에서 확인할 수 있다. PMC 원문의 제공처는 [NIH NLM NCBI PubMed Central (PMC) Article Datasets](https://registry.opendata.aws/ncbi-pmc/)이며 첫 수집일은 2026-12-25다. 논문에 명시된 공개 라이선스와 개별 도판·사진의 사용 조건을 따로 확인한다. 외부 원문과 그림은 이 프로젝트의 코드 라이선스 적용 대상에 포함하지 않는다. 로컬 연구 자료와 개인 검토 기록이 Git에 자동으로 추가되지 않도록 출력 경로를 제외했다.

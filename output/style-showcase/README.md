# Paper Figure 샘플

`index.html`을 열면 세 그림을 컬러와 흑백으로 볼 수 있습니다. `samples.pdf`는 각 그림을 한 페이지에 배치했습니다. PDF 뷰어에서 실제 크기(100%)로 인쇄하면 그림 폭이 각각 177.8 mm, 177.8 mm, 183 mm입니다.

| 파일명 | 스타일 참고 사례 | 예제의 내용 |
| --- | --- | --- |
| `triangulation` | CVPR · VGGT Fig. 2 | 합성한 세 시점에 번호와 색을 부여했습니다. 처음 두 투영선으로 불빛의 3차원 좌표를 구한 뒤 세 번째 영상에 재투영해 오차를 확인했습니다. |
| `adapter` | NeurIPS · Flamingo Fig. 3 | 고정한 단위행렬과 학습 가능한 두 벡터로 만든 잔차 경로를 함께 그렸습니다. 손실은 출력과 목표 간 차이의 제곱합에 0.5를 곱한 값입니다. |
| `tracks` | Nature · Aurora Fig. 4 | 회전각이 다른 16개의 모의 궤적에 직진 예측과 회전각 추정치를 사용한 예측을 적용했습니다. 각도 추정치는 예시로 정한 값입니다. |

참고 논문에서 추출한 디자인 규칙을 새로운 예제에 적용했습니다. 수치는 모두 합성 사례 안에서 계산한 값입니다. 원 논문의 연구 결과나 학회별 공식 규격으로 인용하지 마세요.

## 편집

- SVG와 PPTX에서 글자와 도형을 직접 편집할 수 있습니다. 숫자나 계열을 바꿀 때는 `source` 안의 예제 코드를 수정하면 그림과 데이터가 함께 갱신됩니다.
- `*.style.json`에 스킬의 스타일 설정과 참고 논문 링크가 있습니다. 그림에 맞춰 조정한 서체와 색상은 해당 소스에 명시했습니다. 특히 두 번째 그림은 고정폭 글자에 Courier New, 수식에 Times New Roman, 일부 레이블에 Arial을 씁니다.
- `*.data.json`은 계산 결과이고 `*.contract.json`은 출력 검증에 쓰는 조건입니다. `checks.json`은 원본 두 형식의 비교 결과입니다. PPTX는 LibreOffice로 렌더링했습니다. PDF는 Liberation 계열 대체 서체를 사용하며 환경에 따라 글자 폭이 달라질 수 있습니다.

## 다시 그리기

저장소 루트에서 실행합니다. ZIP만 따로 풀었다면 `PAPER_FIGURE_DIR`은 현재 버전의 스킬 폴더로, `examples`는 압축을 푼 샘플 폴더로 지정합니다. Node.js 24 환경에서 검증했습니다.

```sh
export PAPER_FIGURE_DIR="$PWD/skills/paper-figure"
examples="$PWD/output/style-showcase"
node "$PAPER_FIGURE_DIR/scripts/styles.mjs" show "$examples/triangulation.style.json"
dest=$(mktemp -d "$PWD/figure-examples.XXXXXX")
for name in triangulation adapter tracks
do
  node "$examples/source/$name.mjs" "$dest" svg
done
```

두 형식을 함께 생성하려면 새 출력 폴더를 사용하고 마지막 인수를 `both`로 바꿉니다. PPTX 생성에는 스킬에 연결된 `@oai/artifact-tool`과 Python 실행 환경이 필요합니다. 설정은 스킬 폴더의 `references/codex-environment.md`에 있습니다.

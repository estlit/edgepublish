# EdgePublish 사용 안내

## 화면에서 쓰기 (Streamlit)

1. 트랙을 고릅니다: L 강의 PPT · K Amazon KDP 책 · P 논문.
2. 원고(PPTX·DOCX·PDF)를 올리고, 그림 위치 확대와 인쇄 검사를 보려면 같은 원고의 PDF도 올립니다.
3. Run review를 누르면 글 규칙, 그림 기하(PPTX), PDF 인쇄 검사(K 트랙 PDF) 결과와 지적 위치 확대 이미지가 나옵니다.
4. 지적은 모두 후보입니다. 고침 · 의도된 표현 · 오탐을 사람이 판정합니다.
5. Review packages 탭의 Run all self-tests로 검수 패키지 네 개의 자체 시험을 한 번에 돌립니다.

로컬 실행(Jupyter 셀): `!streamlit run app.py`

## 변경 내역 보고서 (engine/change_report.py)

원본과 수정본을 비교해 Word 보고서를 만든다. 보고서에는 페이지별 변경 내역과 전체 변경 요약이 들어간다.

- PPTX: 슬라이드 하나를 한 페이지로 본다. 슬라이드를 내용 기준으로 맞추어 비교하므로, 중간에 넣거나 뺀 슬라이드는 "추가·삭제"로 나온다. 비교 대상은 제목, 본문, 표, 스피커노트, 도형 추가·삭제·이동·크기 변경, 그림 교체이다.
- DOCX: Word 파일에는 고정된 페이지가 없으므로 기본은 장 > 절(Heading 1~3) 단위로 묶는다. 두 판의 PDF를 함께 주면 페이지 번호가 붙는다.
- 표에서 삭제된 단어는 Before 열에 취소선으로, 추가된 단어는 After 열에 굵게 표시한다.
- 변경 이유는 `--reasons reasons.json`으로 넣는다. 형식은 `{"overall": "전체 설명", "pages": {"12": "12페이지 이유"}}`이다.
- 화면에서는 "Change report" 탭을 쓴다.

```
python engine/change_report.py diff OLD.docx NEW.docx --old-pdf OLD.pdf --new-pdf NEW.pdf --out NEW_changes.docx
```

## 그림 기하 검사기

## 구성

| 경로 | 내용 |
| --- | --- |
| `engine/pptx_figure_check.py` | PPTX로 만든 책(T2)의 그림 기하 검사기 |
| `engine/rules/figure_geometry.json` | 규칙별 허용 오차와 켜기·끄기 (Spec 03장 DRAWING-SPEC의 Rule ID) |
| `engine/audit/` | 인쇄·표지·PDF·이미지 검수 패키지(edgepublish_audit): 빌더 원장 기반 그림 검수, 책등·안전영역·바코드, PDF 색공간·선폭·글꼴, PNG 규격 |
| `tools/figure_review_toolkit.py` | 페이지 렌더링·확대·참조·코드·전후 비교·검수 기록 도구 |
| `reference/figure_style_blockdiagram/` | 기준 도면 양식 20장 (STYLE-SPEC) |
| `spec/EdgePublish_Master_Specification_v1.1.md` | 규격서 |

필요한 것: Python 3, python-pptx, pillow, poppler(pdftoppm). 글꼴은 Liberation·DejaVu를 사용합니다.

## 사용 순서

1. 자체 시험
   `python pptx_figure_check.py selftest`
   깨끗한 그림은 지적 0건, 고의로 넣은 결함 10종은 각각 잡혀야 통과합니다.

2. 책 전체 검사
   `python pptx_figure_check.py check BOOK.pptx --out results.json`
   특정 페이지만 보려면 `--pages 80-84`를 붙입니다.

3. 지적 위치 확대 이미지
   `python pptx_figure_check.py crops BOOK.pdf results.json --out crops --dpi 200`
   PowerPoint에서 만든 PDF를 넣습니다. 지적 하나마다 해당 영역을 파란 테두리로 표시한 이미지가 생깁니다.

4. 확대 이미지를 보고 지적마다 판정합니다(고침 / 의도된 표현 / 오탐). 판정 결과는 검수 기록(QA-07)에 남깁니다.

## 판정 원칙

- 검사기는 기하만 봅니다. 선이 맞는 블록에 연결됐는지는 사람이 판정합니다.
- 입력 파일이 없거나 읽을 수 없으면 실패(종료 코드 1)로 끝납니다. 건너뛰지 않습니다.
- 허용 오차를 바꾸려면 `figure_geometry.json`만 고칩니다. 코드는 고치지 않습니다.

## 인쇄·표지·PDF·이미지 검수 (engine/audit)

아래 명령은 `engine/audit` 폴더에서 실행합니다.

코드로 그린 표지·그림·인쇄 PDF를 검수하는 모듈 모음입니다. 렌더된 이미지를 되읽어 재는 방식이 아니라, **그리는 함수가 그릴 때마다 자기 좌표를 원장(ledger)에 적립**하고 검사기가 그 원장을 봅니다. 그래서 결함이 나오면 빌더가 쓴 요소 이름과 좌표로 보고됩니다.

### 설치

Python 3.9 이상.

```
pip install pypdf pillow numpy reportlab
```

- 폰트 임베딩 검사에는 `pdffonts`(poppler-utils)가 필요합니다.
- 색 검사에는 FOGRA39 ICC 프로파일이 필요합니다. 표준 위치에 없으면 환경변수 `EDGEPUBLISH_CMYK_ICC`로 경로를 지정하십시오.
- 둘 중 하나가 없으면 **"건너뜀"이 아니라 실패**로 보고합니다. 검사하지 않은 것을 통과로 집계하지 않는다는 기준을 코드에 넣어 둔 부분입니다.

### 가장 빠른 사용법

제출 직전 산출물 점검입니다.

```
python -m edgepublish_audit.cli --pdf cover.pdf --trim 17.612x8.750
python -m edgepublish_audit.cli --image cover.png --size 1200x781 --max-mb 2.5 --minimal-chunks
```

전자책 PDF처럼 RGB가 정상인 산출물은 `--rgb`를 붙이고 선폭 기준도 낮춥니다.

```
python -m edgepublish_audit.cli --pdf ebook.pdf --rgb --min-stroke 0.1
```

모든 검사를 통과했을 때만 종료 코드가 0입니다. 자동 빌드에 그대로 걸 수 있습니다.

### 빌더에 원장을 연결하는 방법

핵심은 한 가지입니다 — **그리는 함수가 그리면서 적립한다.** 그리는 코드와 적립하는 코드를 따로 두면 반드시 어긋납니다.

```python
def text(self, label, x, y, s, font, size_pt, rgb, cs=0.0, align="left"):
    w_pt = pdfmetrics.stringWidth(s, font, size_pt) + cs * (len(s) - 1)
    w_in = w_pt / 72.0
    ...                                   # 실제 그리기
    self.L.text_box(label, x_in, y, w_in, size_pt / 72.0)
```

`cs * (len(s) - 1)`가 자간 보정입니다. 이 항을 빼면 트래킹을 준 제목의 폭이 실제보다 작게 잡혀 안전영역 검사가 거짓 통과합니다.

`examples/instrumented_builder.py`가 표지 하나를 실제로 만들고 세 검사기를 모두 돌리는 실행 가능한 예제입니다.

### 단위에 주의할 것

원장은 단위를 모릅니다. 빌더가 쓰는 단위를 그대로 담습니다.

- 인프런 커버처럼 픽셀 좌표계면 폰트 크기도 픽셀로 넣습니다.
- 표지처럼 인치 좌표계면 **폰트 크기도 인치로** 넣어야 합니다. 36pt는 0.5in입니다.

인치 원장에 포인트를 넣으면 모든 텍스트 상자가 72배로 부풀어 전부 FAIL이 됩니다. 같은 이유로 `figure_audit`의 여유값 기본치(`clear_pad=3.0` 등)는 픽셀 기준이므로, 인치 원장에는 인치 값을 넘기십시오.

```python
figure_audit.audit(ledger, canvas=(geom.width, geom.height),
                   clear_pad=0.04, label_pad=0.02, head_tol=0.02)
```

여유값이 캔버스 짧은 변의 2%를 넘으면 단위 착오로 보고 **설정 오류로 실패 처리**합니다. 거짓 FAIL이 쏟아지는 대신 원인을 한 줄로 알려 줍니다.

### 화살표 검수에서 가장 위험한 자리

`path()`의 `owner` 목록입니다. 그 선이 **닿아도 되는** 상자를 적는 자리입니다.

```python
# 분기는 레지스터 앞에서 이뤄지므로 a_reg·b_reg는 owner가 아니다.
# 자기 레지스터에 닿는 분기선은 등록된 값을 쓰는 것이므로 잘못된 신호다.
L.path("tap_b", [(bxv, 390), (tap_b, 390), (tap_b, my + 14), (640, my + 14)],
       owner=("PE", "mul", "tap_b_lbl"))
```

여기를 느슨하게 쓰면 검사가 조용히 무력화됩니다. 실제로 회귀 시험을 처음 돌렸을 때 결함이 있는 쪽이 통과했는데, `owner`에 `b_reg`를 넣어 두었기 때문이었습니다. 그래서 `owner`에 원장에 없는 이름이 들어오면 오타로 보고 실패 처리합니다.

### 곡선도 검사 대상에 넣는 방법

꺾은선만 적립하면 되먹임 호·self-loop를 라벨이 가로질러도 잡히지 않습니다. 베지어는 `cubic()`, 원호는 `arc()`로 꺾은선으로 샘플링해 같은 검사에 넣습니다.

```python
from edgepublish_audit import cubic
L.path("w_fb", cubic((878, 523), (878, 474), (768, 474), (768, 525), n=24),
       owner=("PE", "acc_reg", "add"))
```

### 연결점 규칙

연결점(junction dot)은 **서로 다른 선 둘 이상이 만나는 자리**에만 찍습니다. 한 선이 꺾이는 부분은 연결점이 아니며, 검사기도 그렇게 판정합니다.

### 책등 두께

페이지 수와 용지 두께로 계산합니다.

```python
from edgepublish_audit import spine_width
spine_width(160, "white")        # 0.3603 in
```

KDP 템플릿에서 재실 때는 **안내선의 중심**을 재십시오. 처음 작업에서 안내선 바깥 테두리를 재어 160페이지 책등을 0.375in으로 잡았는데, 중심선과 공식은 모두 0.360in입니다.

### 인프런 등 업로드 반려 대응

1200×781을 정확히 맞췄는데도 규격 오류로 반려된 적이 있습니다. 픽셀 크기는 맞았고, C2PA 콘텐츠 자격증명 청크(`caBX`)가 원인이었습니다. IHDR / IDAT / IEND만 남긴 최소 PNG로 다시 올려 통과했습니다.

```python
from edgepublish_audit.image_spec_audit import strip_png
strip_png("cover.png", "cover-min.png")      # 제거한 청크 목록을 돌려준다
```

`--minimal-chunks`를 붙이면 최소 구성인지까지 검사합니다. 미리보기용 축소 파일(420px 등)을 실수로 올리면 같은 반려 문구가 나오므로 파일명도 함께 확인하십시오.

### 자체 시험

```
python tests/run_tests.py
```

5개 모듈이 모두 통과해야 합니다. 시험 항목은 모두 **실제로 산출물까지 흘러간 결함**에서 뽑았습니다.

| 시험 | 재현하는 결함 |
| --- | --- |
| `test_geometry` | 선분·상자 교차 판정의 부호가 뒤집혀 교차하는 선을 통과로 보고 |
| `test_figure_audit` | 분기선이 레지스터 상자를 관통, 떠 있는 화살촉, 한 선의 꺾임에 찍힌 연결점, `owner` 오타, 단위 착오 |
| `test_print_layout` | 안내선 바깥 테두리로 재어 틀린 책등 두께, 안전영역·바코드 침범 |
| `test_pdf_fonts` | `Type 1`처럼 두 토큰인 type 열 때문에 임베딩된 폰트를 미임베딩으로 보고 |
| `test_report` | 검사하지 않은 것을 통과로 집계 |

`figure_audit`의 판정식을 고치면 `test_geometry`를 반드시 다시 돌리십시오. 부호가 뒤집힌 판정식은 **아무 결함도 찾지 못하므로 전체 검사가 PASS로 나옵니다.** 전체 PASS가 판정식이 옳다는 근거가 되지 못합니다.

### 코드로 판정할 수 없는 것

- 시각적 균형, 여백의 적정성
- 아이콘이 의도한 주제로 읽히는지
- 제목 크기가 레이아웃에 맞는지

이 세 가지는 2배 확대 렌더를 눈으로 보는 검수가 계속 필요합니다. 자동 검사 PASS만으로 완료로 보지 않는다는 기준이 그대로 적용되는 부분입니다.

---

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab

# EdgePublish Master Specification v1.1
2026-12-05 | 개인용 출판 제작 및 검수 공통 규격 (v1.0 개정, 변경 이력은 문서 끝)

## 00  출판 트랙
Publishing tracks

EdgePublish는 세 가지 출판물을 다룬다. 같은 원고·그림 원본에서 여러 트랙의 산출물을 만들 수 있으며, 그림 규칙(03장)은 모든 트랙에 공통으로 적용한다.

| 트랙 | 산출물 | 기준 형식(Template) | 언어 | 주 규칙 |
| --- | --- | --- | --- | --- |
| L 강의 PPT | PPTX 강의 자료(스피커노트 포함), 필요 시 PDF | L1 RISC-V_Fundamentals_Book1_19p (16:9, 13.333 × 7.5 in, 19장) · L2 RV32I_Datapath_46Slides (16:9, 13.333 × 7.5 in, 46장) | 한국어 본문 + 업계 통용 영어 기술 용어 | 03장, LECTURE-SPEC |
| K Amazon KDP | Interior PDF·Cover PDF(Paperback, Hardcover, Kindle Print Replica) | T1_Flow_7x10 (Word DOCX) · T2_Page_8.5x8.5 (PPTX) | US English | 02·02A·03·04·04A·05·06장 |
| P 논문 | 학술지 투고 원고(Word DOCX) | P1_IJIBC (Quadcore_Quadcycle_NPUv2 · EdgeSCOPE_v1_rev) | US English | 02·02A·03·04·04A장, PAPER-SPEC |

L1·L2 공통 형식(기준 파일에서 읽은 값): 슬라이드 16:9, 모든 장에 스피커노트, 본문 글꼴 Malgun Gothic, 코드·식별자 글꼴 Consolas, 제목 아래 한 줄 설명. 그림은 PPTX 도형(Vector)으로 그린다.

### PAPER-SPEC — 논문 규칙 (트랙 P)

P1_IJIBC 형식(기준 파일 두 편에서 읽은 값): 용지 8.27 × 11.03 in, 여백 좌·우 0.79 in, 위 1.18 in, 아래 0.79 in, 1단. Normal 글꼴 Times New Roman. 본문 Style `본문스타일1` 11 pt, 첫 줄 들여쓰기 14.2 pt, 줄 간격 1.15. 장 제목 `번호1` 13 pt Bold("1. INTRODUCTION" 대문자), 절 제목 `번호1.1` 11 pt Bold("1.1 Title"). Caption은 `캡션그림`·`캡션테이블`(Helvetica 11 pt Bold, 가운데). 표 Caption은 표 위, 그림 Caption은 그림 아래. 참고문헌은 `[n]` 번호의 IEEE 형식. 제목 · 저자(교신저자 *) · 소속 · e-mail · Abstract · Keywords 순서.

- PAP-01 [자동]: 위 Template 값(용지·여백·Style·글꼴·크기)과 원고를 대조한다.
- PAP-02 [자동]: 장·절 번호는 빠짐없이 이어지고 형식이 하나로 통일된다("1.1 Title", 마침표 없음). 사례: Quadcore NPUv2 2.1 다음 2.3(2.2 없음), EdgeSCOPE 4.4·5.1·5.2에만 마침표.
- PAP-03 [자동]: 모든 Figure·Table은 본문에서 먼저 인용한다. 사례: Quadcore NPUv2 Table 1, EdgeSCOPE Table 3 본문 인용 없음.
- PAP-04 [자동→확인]: 과장·단정 표현(100% reliability, guarantee 등)은 측정 근거와 범위를 함께 쓴다(CLM-01). 사례: Quadcore NPUv2 Abstract "100% reliability", 본문 "guarantee".
- PAP-05 [자동]: 참고문헌은 `[n]` 번호가 본문 인용 순서와 같고, 본문에서 인용되지 않은 문헌이 없다. 저자·제목·학술지·권·호·쪽·연도·DOI를 REF-03으로 대조한다.
- PAP-06 [검토]: Abstract에는 목적·방법·결과(수치)·의의를 담고, Keywords를 둔다.

### LECTURE-SPEC — 강의 PPT 규칙 (트랙 L)

- LEC-01 [자동→확인]: 제목은 기술 개념의 명사형으로 쓴다. 질문형·서술형·구어체 제목, 개수 중심 제목(세 가지·네 가지 경우 등)을 쓰지 않는다. 적용 범위는 제목·상단 분류명·표 머리글·본문 소제목·하단 핵심 문구 전수.
- LEC-02 [자동→확인]: 슬라이드 본문은 명사형 종결과 핵심어 중심으로 쓴다. 제목 아래 설명은 `·`로 이어 붙이지 않고 `•` 글머리표로 항목마다 줄을 바꾼다.
- LEC-03 [자동]: 기술 용어는 업계 통용 영어 표기를 쓰고 설명 문장은 한국어로 쓴다. 자연스러운 한국어가 있으면 한국어를 쓴다. 영문 뒤 조사는 앞말에 붙인다. RTL 신호명은 바꾸지 않는다. 같은 용어를 제목·그림 라벨·본문·스피커노트에 똑같이 쓴다(용어표로 검사).
- LEC-04 [자동]: 모든 슬라이드에 스피커노트가 있다. 노트는 "왜 이 기술이 필요한가"를 풀어 가는 발표 대본으로 쓰고, 말할 내용과 주의 사항은 [발표 참고] · [Q&A 참고]로 나눈다. 지시·명령조를 쓰지 않는다.
- LEC-05 [자동→확인]: 단정적 표현을 쓰지 않는다. 추정·해석은 "~로 보임 · ~로 파악 · ~가능성"으로 쓴다.
- LEC-06 [자동]: 지면은 `쪽`이 아니라 `페이지`로 적는다. `사건`, `시험대`, 신호를 `세운다` 같은 번역투 조어를 쓰지 않는다.
- LEC-07 [자동]: RTL을 고쳐야 한다는 뜻으로 읽히는 서술을 넣지 않는다. 검증 결과는 수강생에게 배포한 테스트벤치 결과인지, 교재 개발을 위해 만든 검증 환경의 결과인지 구분해 적는다.
- LEC-08 [자동]: 녹화 대본(Vrew)에서 Beat는 "데이터 전송 단위"로 풀어 읽고, `비트`는 이진수 한 자리에만 쓴다.
- LEC-09 [검토]: 빈 공간은 그 내용을 읽는 데 직접 도움이 되는 시각화(Block Diagram·FSM·Timing Diagram)로만 채운다. 사용자가 넣은 그림은 빼지 않는다.
- LEC-10 [자동]: 글자는 Book Profile의 최소 크기(투영 기준) 이상이며, 글상자 밖으로 넘치지 않는다(PPT-01·PPT-02).

## 01  기본 정책 및 Book Profile
Purpose & scope

EdgePublish는 개인용 영문 공학 전문서적 제작·검수 도구이다. 이미 작성된 원고와 실제 검증 자료를 출판 품질로 정리하는 것을 목적으로 하며, 원고의 기술적 의미를 자동으로 바꾸거나 출판 승인을 대신하지 않는다.

### 고정 운영 원칙

- CORE-01: 개인 PC에서 사용한다. 회원, 서버, 동시접속, 결제, 공동편집은 개발하지 않는다.
- CORE-02: 원본 DOCX, 그림, 표, 코드, 데이터는 읽기 전용으로 보존한다. 수정본은 별도 Revision으로 생성한다.
- CORE-03: Master Spec은 모든 책에 적용한다. 책별 설정은 Book Profile에 저장하고, 기준 변경은 저자의 명시적 승인과 변경 이력을 남긴다.
- CORE-04: 기술적 정확성과 가독성을 최우선으로 한다. 페이지 수를 맞추기 위해 내용을 삭제하거나 글자를 과도하게 축소하지 않는다.
- CORE-05: 자동검사, AI 검토, 육안검수, 기술검증, 저자 승인을 분리한다. 미실시 검사는 PASS로 간주하지 않는다.
- CORE-06: 기본 작업은 Local에서 수행한다. 외부 AI/API 사용과 유료 실행은 사전 승인 후에만 허용한다.

### Book Profile — 책마다 확정할 값

| 항목 | v1.0 기본 정책 |
| --- | --- |
| Book type / language | KDP 영문 Paperback 우선; US English. 기존 승인 도서의 Template을 우선 사용. |
| Trim / bleed / paper / ink | 책마다 선택. Trim과 여백을 임의 추정하지 않으며 KDP 규격과 실제 페이지 수로 검증. |
| Typography | 본문 11 pt, 하한 10 pt; Caption·표·코드·그림 글자 10 pt 권장, 9 pt 하한. 기존 승인 Template 우선, 가독성 기준은 유지. |
| Layout | 본문 줄간격 1.15 권장, 문단 뒤 6 pt; Chapter는 새 페이지. 좌우 대칭 여백 및 홀짝 페이지 규칙 적용. |
| Assets / baseline | 원고·Template·그림·코드·데이터·검증 로그의 버전과 SHA-256 기록. 사용 글꼴 및 Renderer 버전 고정. |
| Template type | T1 Flow(Word DOCX, 본문이 이어서 흐르는 조판) 또는 T2 Page(PowerPoint PPTX, 슬라이드 1장 = 1페이지). |
| PDF 생성 | 저자가 Word(T1) 또는 PowerPoint(T2)에서 직접 생성. EdgePublish는 PDF를 자동 변환하지 않고, 불러온 PDF를 검사한다. |
| 그림 원본 | 그림마다 원본 형식(Vector: SVG·PPTX 도형 / Raster: PNG)과 원본 파일 위치를 등록. |
| 배포 패키지 Manifest | 독자에게 배포하는 파일 목록. INT·OBS 규칙의 허용 목록으로 사용. |

위 수치들은 EdgePublish의 신규 기본값이다. 특정 기존 책의 실제 규격을 확정한 것이 아니다. 책별 Trim, 글꼴, 판형 및 용지 정보는 프로젝트 생성 시 지정한다.

### 등록 Template (v1.1)

| ID | 기준 도서 | 형식 | 판형 | 비고 |
| --- | --- | --- | --- | --- |
| T1_Flow_7x10 | RISC-V RV32I: From Fundamentals to FPGA Implementation (RV32I_Book_1108.docx) | Word DOCX | 7 × 10 in | Normal Garamond, Heading 1/2/3 = 20/15/13 pt, Caption = Heading 7(10 pt, 직접 입력 번호), Code = Consolas 개별 서식, 홀짝 대칭 여백, 그림 PNG |
| T2_Page_8.5x8.5 | RISC-V RV32I: From ISA to CPU Architecture (rev24 PPTX) | PowerPoint PPTX | 8.5 × 8.5 in | 212페이지, 목차 페이지 번호 직접 입력, 그림은 PPTX 도형(Vector) |

기준 도서 원본은 읽기 전용으로 보존한다. Template 값은 추출기가 원본에서 읽어 Book Profile에 기록하며, 사람이 옮겨 적지 않는다.

## 02  영문 및 본문 검수
English & text

영문 검수는 단순 철자 검사에 머물지 않는다. 독자가 자연스럽게 이해할 수 있는 기술 영어를 사용하되, 원래의 설계 의도와 수치, 조건, 식 및 Source Code를 유지한다.

### ENGLISH-SPEC

- ENG-01: 출판 본문, 제목, 표, Caption, 그림 속 설명을 영어로 작성한다. 저자명·고유명·인용 등은 승인된 원문 예외만 허용한다.
- ENG-02: US English 기준으로 문법, 철자, 관사, 단복수, 시제, 전치사, 문장부호를 확인한다.
- ENG-03: 짧고 명확한 기술 문장과 능동태를 우선한다. 과장, 불필요한 수식어, AI 특유의 상투적 표현을 제거한다.
- ENG-04: Glossary를 책 전체에 적용한다. 예: Edge, Falling Edge, Stimulus, Reference Waveform, Actual Simulation Results.
- ENG-05: 약어는 첫 등장 시 Full Name과 함께 정의한다. 예: Central Processing Unit (CPU). 이후 정의된 표기를 유지한다.
- ENG-06: 같은 개념·수치·설명 반복을 확인한다. 교육상 의도한 반복은 유지하고 삭제는 저자가 승인한다.
- ENG-07: Chapter·Section 제목은 일관된 형식으로 작성한다. 교육 절차는 Understanding / Implementing / Verifying를 기본 패턴으로 사용한다.
- ENG-08: 그림, 표, 코드의 이름과 본문에서 사용한 기술용어를 맞춘다. 대소문자와 단위 표기도 통일한다.
- ENG-09: 영문 교정 전후의 숫자, 조건, 수식, Signal Name, 의미 및 결론을 대조한다. 기술 변경은 별도 제안한다.
- ENG-10: 자동 교정은 제안과 Diff를 생성한다. AI가 문장을 자연스럽다고 평가했어도 기술적 의미까지 검증된 것은 아니다.

### TEXT-SPEC

- TXT-01: Heading, Normal, Caption, Table, Code 등 이름 있는 Style을 사용한다. 불필요한 개별 서식을 제거한다.
- TXT-02: Heading과 다음 문단을 같은 페이지에 배치한다. 고립된 첫 줄·마지막 줄을 방지한다.
- TXT-03: 본문 단락은 가독성을 유지한다. 과도한 Bold, 강제 줄바꿈, 불필요한 공백, 중복 번호를 금지한다.
- TXT-04: 수식·첨자·그리스 문자·특수 기호를 실제 PDF에서 확인한다. 변환 중 누락이나 대체 문자가 없어야 한다.
- TXT-05: 영문 본문에 한글 글꼴(맑은 고딕 등)이 지정된 Run을 검출한다. 글자가 영문이어도 PDF에 불필요한 글꼴이 임베딩된다.

검사 방법: 철자·금지어·Glossary는 Local 자동검사, 문맥·문체는 AI 또는 사람 검토, 의미 보존은 원문 대조. 변경된 문장은 재검토한다.

## 02A  출판 언어 규칙
Publication language rules

이 장의 규칙은 지금까지 출판한 책에서 실제로 문제가 된 사례에서 만들었다. 자동 검사는 수정하지 않고 위치 목록(페이지·문장·Rule ID·권장 표기)만 보고한다. 모든 변경 위치를 보고한 뒤 저자 승인을 받아 수정한다. 금지어·대조표·허용 목록은 코드가 아닌 별도 규칙 파일(rules/)로 관리한다.

검사 방법 표기: [자동] 규칙 기반 검사로 판정 · [자동→확인] 자동으로 후보를 찾고 사람이 판정 · [검토] 사람 또는 승인된 AI 검토

### US-ENGLISH-SPEC — 북미식 영어

- US-01 [자동]: US 철자를 사용한다. -or(behavior, color), -er(center), -ize(memorize), 자음을 겹치지 않는 형태(labeled, traveled, traveling, canceled, signaling, modeled), toward, gray. 2026-12-05 시험 검사에서 두 기준 도서 모두 위반이 발견됨(T1: centre·signalling·behaviour·memorising·travelled / T2: towards·travelling·labelled·cancelled·travelled).
- US-02 [자동→확인]: 북미식 기술 용어를 사용한다. 예: ground(earth 아님), program(programme 아님), parentheses(brackets는 [ ]에만), math(maths 아님), aluminum, disk, period(full stop 아님). 대조표는 rules/us_terms에 둔다.
- US-03 [자동→확인]: US 문장부호. 큰따옴표 우선, 닫는 따옴표 안의 마침표·쉼표, Serial comma. 코드·식별자·파일명·명령어 안은 검사 대상에서 제외한다.
- US-04 [자동]: 같은 단어의 철자를 책 전체에서 하나로 통일한다(예: flip-flop / flipflop, write-back / writeback). 표준 표기는 Glossary(ENG-04)가 정한다.

### READABILITY-SPEC — 영어가 모국어가 아닌 독자

- RD-01 [검토]: 관용구·비유·문화 의존 표현을 쓰지 않는다. 사례: Semiconductor Career Landscape 평이한 영어 검수.
- RD-02 [검토]: 수·명사 일치를 확인한다. 사례: 표지 `7 WORLDS` → `7 ENGINEERING WORLDS`.
- RD-03 [자동]: 한 문장 40단어 이상은 후보로 보고한다. 분할 여부는 저자가 판단한다.

### INTERNAL-SPEC — 내부 용어·내부 관찰 표현 금지

- INT-01 [자동]: 제작 관리용 내부 용어를 본문·그림·표·Caption·각주·부록에 넣지 않는다. 판 번호(rev24, v1.2), Phase·Gate 번호, 검사 ID와 집계(278 PASS, 121 figures, 16 claims), Hash, 검수 스크립트 이름(audit2.py 등), audit, regression, Producer/Independent, fixlog, TODO·TBD·FIXME, 제작용 폴더 경로. 사례: Book 3 원칙("내부 검증 체계와 교재 내용은 분리").
- INT-02 [자동]: 검증 상태 표기를 책에 넣지 않는다. `NOT VERIFIED`, `unverified`, `verified`, `PASS 14/14` 같은 판정·집계 표기는 본문·그림·표·Caption·부록 어디에도 쓰지 않는다. 예외 없음. 검증되지 않은 기능은 검증된 것처럼 쓰지 않고, 책에서 다루지 않거나 범위 밖이라고만 적는다(TEC-08, CNT-07).
- INT-03 [자동]: 허용 목록은 책별 배포 패키지 Manifest에서 자동 생성한다. 독자가 받는 파일 이름(예: T1의 tb_alu, README)은 허용하고, 받지 않는 파일 이름은 금지한다. 같은 이름이 T1에서는 허용, T2에서는 금지될 수 있다.
- OBS-01 [자동→확인]: 내부 관찰 표현을 쓰지 않는다. we observed, in our run, the log shows, our testbench, on our board, our simulation, debug probe, `dbg_*` 신호, ILA 캡처 등. 독자가 받을 수 없는 로그나 파일을 열라는 서술도 금지한다. 사례: T2 판권 페이지 원칙("nothing in these pages asks the reader to open a file or a log of their own").
- OBS-02 [자동→확인]: 가정한 수치는 `ILLUSTRATIVE`로 표시하고, 실제 실행에서 얻은 값과 구분한다(T2 판권 페이지 규약). 독자에게 배포한 테스트벤치의 결과인지, 교재 제작용 내부 검증 결과인지 구분해 적는다.
- OBS-03 [자동]: `trace`, `pass`, `internal`처럼 일반 용법이 많은 단어는 단어 단위로 금지하지 않는다. 문구 단위 패턴으로만 검사한다(2026-12-05 시험 검사에서 단어 단위 검사의 오탐 확인).

### CLAIM-SPEC — 주장 수위

- CLM-01 [자동→확인]: correct, proves, guaranteed, always, never, fully verified, bug-free 같은 단정 표현은 근거(TEC-01)가 있을 때만 쓴다. 사례: T1 Chapter 21의 "correct" 삭제(1107판).
- CLM-02 [자동]: 설계(RTL)를 고쳐야 한다는 뜻으로 읽히는 서술, 실행하지 않은 FPGA·보드 결과의 주장, 출처 없는 Tool 동작 단정을 넣지 않는다.
- CLM-03 [검토]: 기술 서술의 세 층을 구분한다. Architectural Behavior(ISA가 요구하는 동작) · Illustrative Datapath(그림이 보여 주는 논리 구조) · RTL Implementation(실제 신호 경로). 실제 구현과 다른 내용을 구현 사실처럼 쓰지 않는다. 그림 라벨이 실제 값과 어긋나면 설명문으로 덮지 말고 라벨을 고친다.

### IDENTIFIER-SPEC — 이름 일치

- IDN-01 [자동]: 신호·모듈·레지스터 이름은 원본과 대소문자까지 같게 쓴다. 원본 식별자 목록을 소스에서 추출해 대조한다. 사례: T1의 `ex_memread` / `ex_mem_read` 혼용(1022판).
- IDN-02 [자동]: 부분 그림·확대 그림의 라벨은 전체 도면의 이름과 같게 쓴다. 사례: T2 Figure 14.1~14.3, 16.1 Edge Label(rev23).
- IDN-03 [자동→확인]: 같은 개념을 책 안에서 하나의 이름으로 부른다. 동반 도서가 다른 추상화 수준을 쓰면(예: T1의 zero flag ↔ T2의 Compare 블록) 대응표를 Book Profile에 두고 일관되게 쓴다.

### SCOPE-SPEC — 책별 수록 범위

- SCP-01 [자동]: Book Profile에 책별 금지 범위를 둔다. 예: T2에는 Verilog 코드, RTL 파일 이름, 모듈 이름을 넣지 않는다(CPU 신호명·Assembly·명령어 인코딩·Datapath 도면은 허용).
- SCP-02 [자동]: 영문 Template에 한글 글꼴이 지정된 Run을 검출한다(TXT-05와 같음). 사례: 1108판 문단 338 `→`.

## 03  그림·표·코드 제작 규격
Figures, tables & code

그림과 표는 설명을 보조하는 장식물이 아니라 기술 내용을 전달하는 독립적인 학습 자료이다. 그림 내부의 가독성뿐 아니라 본문과의 일치 여부까지 검사한다.

### FIGURE-SPEC

- FIG-01: 그림의 모든 설명·라벨은 영어만 사용한다. 한글 또는 깨진 문자는 허용하지 않는다.
- FIG-02: Block Diagram과 회로 연결선·화살표는 수평/수직 직선 또는 직각 경로를 사용한다. 실제 파형·물리 형상·표준 회로 Symbol의 기울기는 보존한다.
- FIG-03: 최종 인쇄 크기 기준 글자는 10 pt 권장, 9 pt 이상. 작아지면 그림을 확대하거나 분할한다.
- FIG-04: 글자끼리, 글자와 도형·배선·화살표 간 겹침을 금지한다. 의도된 접속점·표준 Symbol은 예외로 구분한다.
- FIG-05: 그림 테두리, 화살촉, 모든 Pin, 축, 단위, 범례를 보존한다. 잘림 및 설명 없는 표시는 금지한다.
- FIG-06: Vector 원본 우선. Raster는 배치 크기에서 유효 해상도 300 dpi 이상. 보간 확대만으로 품질을 인정하지 않는다.
- FIG-07: Schematic Connectivity, Data Flow, Signal Direction, Device Structure를 근거 자료와 대조한다.
- FIG-08: Figure 번호·Caption·본문 인용을 일치시킨다. Reference Waveform은 사전 Spec, Actual Simulation Results는 실제 검증 결과로 구분한다.
- FIG-09: 컬러와 흑백 인쇄 모두 의미가 구분되도록 선종류·라벨을 사용한다. 채택한 도서 Template의 색상 정책을 따른다.
- FIG-10: 모든 그림을 최종 PDF 페이지와 확대 화면에서 실제로 검사한다. 생성 AI 그림도 동일 기준을 적용한다.
- FIG-11 [자동→확인]: 같은 그림의 재사용을 검출한다(그림 Hash·지각 Hash 중복). 재사용이 의도된 것이면 Book Profile에 등록하고, 등록되지 않은 재사용은 오류 후보로 보고한다. 사례: T1 Figure 2-4~2-6이 2-7 그림을 재사용(오류). 1108판 시험 검사에서 같은 Top Wrapper 그림이 Figure 1-6·21-3·22-2·23-4·24-2로 5번, 부록 Board I/O Map이 4번, Forwarding Unit 그림이 2번 쓰인 것을 확인(판정 대기).
- FIG-12 [자동→확인]: 본문의 수치(주소·16진수·Cycle 번호·레지스터 값)와 그림 속 수치를 대조한다. 사례: T1 `0x001C` / `0x0018` 오류.
- FIG-13 [자동]: Caption·본문의 페이지 참조(예: "Full drawing: pages 80–81")를 최종 PDF의 실제 페이지와 대조한다.
- FIG-14 [자동→확인]: 인쇄 색상과 맞지 않는 서술을 금지한다. 흑백판의 "shown in red", 컬러판의 "shown in gray" 등. Book Profile의 잉크 설정과 대조한다.
- FIG-15 [자동]: 그림의 가로세로 비율을 원본과 같게 유지한다(허용 오차 ±1%). 사례: 높이만 줄여 가로가 9.4%·10.8% 늘어난 그림(원이 타원으로 보임).
- FIG-16 [검토]: 그림 하나는 한 가지 관점만 보여 준다. 시간 축 관점과 레지스터 내용 관점을 한 그림에 섞지 않는다. 섞어야 하면 영역과 라벨로 분명히 나눈다. 사례: 독자 지적 T1 Figure 11-5(1106·1108판 수정).
- FIG-17 [검토]: Caption은 그림 내용과 맞아야 한다. 같은 그림에 서로 다른 Caption을 붙였으면 각 Caption이 그림이 실제로 보여 주는 것과 맞는지 확인한다. 사례: Top Wrapper 블록도에 "The board …" Caption(1108판, 판정 대기).
- FIG-18 [자동]: 본문 그림은 모두 번호와 Caption을 가진다. Caption 없는 그림은 장식·사진으로 Book Profile에 등록된 경우만 허용한다. 사례: 1108판 "Scope" 절의 Caption 없는 그림 5개.
- FIG-19 [자동→확인]: 그림 안의 글자도 02A장 규칙(US·INT·OBS·CLM)을 적용한다. Vector 원본은 글자를 직접 읽고, PNG는 Local OCR(Tesseract)로 읽는다. 사례: 1108판 Board I/O Map 그림의 `synchronised`, Top Wrapper 그림 하단의 제작용 문구 `FROM THE SOURCE FIGURE`.
- FIG-20 [자동]: 사진(저자 사진·보드 사진)도 FIG-06·FIG-15를 적용한다. 사례: 1108판 저자 사진 198 dpi, 가로 4.1% 눌림.
- FIG-21 [자동→확인]: 그림 글자 크기는 최종 인쇄 크기로 환산해 판정한다(FIG-03). Vector는 글꼴 크기 × 배치 배율, PNG는 OCR 글자 높이 × 배치 배율로 계산한다.

### STYLE-SPEC — 기준 도면 양식 (Block Diagram·회로도)

저자가 가장 좋다고 판정한 도면 양식을 기준으로 삼는다. 기준 자료: 1권그림MNIST.xlsx "그림2 block" 시트의 블록도 20장(Conv1 Top, Conv1 Core, Single PE, Line Buffer, Conv2 Top, Flatten·FC Input Buffer, FCL, Argmax10, FPGA Wrapper, FPGA Top, ISA Controller, Instruction ROM, FC Core, NPU Core Integration, Flow Chart, Last Pixel Helper, ROM Image Memory, Weight·Bias Loader, Conv2 RAM Write Controller, Conv2 RAM Buffer). 사본은 reference/figure_style_blockdiagram/에 보관한다. 새 도면은 이 양식으로 그린다. 적용 여부는 Book Profile의 figure_style 값으로 정한다(blockdiagram_mono). 이미 출판한 T2의 컬러 도면처럼 승인된 다른 색상 정책이 있는 책에는 STY-01을 적용하지 않고, 나머지 STY 규칙만 비교 기준으로 쓴다.

- STY-01 [자동]: 흑백 선화. 흰 바탕, 검은 선과 검은 글자. 블록 안은 흰색으로 두고 색 채움을 쓰지 않는다(기준 20장 모두 색 화소 0%).
- STY-02 [검토]: 바깥 모듈 테두리 하나 안에 내부 블록을 배치한다. 모듈 이름은 테두리 안 위쪽 가운데에 "기능 이름 (모듈 이름)" 형식으로 쓴다. 예: Conv1 Platform Top Block (conv1_top).
- STY-03 [검토]: 내부 블록 라벨은 세 줄 구성이다. 기능 이름 / (instance: module) / [역할 설명]. 예: Image ROM / (u_rom: rom_image_mem) / [Stores Input Image].
- STY-04 [자동]: 입력은 왼쪽에서 들어오고 출력은 오른쪽으로 나간다. 신호 이름은 테두리 밖 끝에 둔다. 블록 쪽 Port 이름은 블록 안쪽 변 옆에 쓴다.
- STY-05 [자동]: 버스는 굵은 선과 큰 화살촉으로 그리고, 1비트 신호는 가는 선으로 그린다. 버스 폭은 이름 옆이나 아래 줄에 [3:0], [8-bit], [4ch][3x3] 형식으로 적는다.
- STY-06 [자동]: 신호 이름은 선 위쪽에 선과 떨어져 쓴다. 선이 글자를 지나가지 않는다(LBL-02).
- STY-07 [자동]: 수평·수직 직각 경로만 쓴다. 되먹임 선은 블록 바깥으로 돌아가고, 필요하면 경로 위에 이름을 쓴다(예: Reset (Done)).
- STY-08 [자동]: 화살촉은 채운 삼각형이고 대상 블록의 변에 정확히 닿는다. 연결점은 분기점에만 찍는다(WIR-05).
- STY-09 [검토]: 논리 단계의 그림은 표준 기호를 쓴다. 비교기, MUX 사다리꼴, AND 게이트, 메모리 배열 표가 해당한다. 연결되지 않은 출력은 X 표시와 "Unused / Not Connected"로 밝힌다.
- STY-10 [자동]: 한 그림 안에서 글자 계열을 하나로 쓴다(Sans-serif). 신호 이름과 블록 라벨의 크기 위계를 그림 전체에서 일정하게 유지한다.
- STY-11 [자동]: Caption은 그림마다 한 번만 쓴다(FIG-08). 기준 자료 중 Conv1 Top 그림은 같은 Caption이 그림 위와 아래에 두 번 들어가 있으므로 그대로 따르지 않는다.
- STY-12 [자동]: 기준 자료 PNG는 1024×559 화소이다. 본문 폭 6 in에 배치하면 약 170 dpi로 FIG-06(300 dpi)에 미달한다. 따라서 이 양식은 Vector(SVG·PPTX 도형)로 다시 그려 출판하며, PNG 원본을 그대로 확대해 싣지 않는다.

### DRAWING-SPEC — 도면 기하 규칙

반복해서 발생한 도면 결함을 규칙으로 고정한다. 규칙 이름은 기존 도면 검사기(14종)의 이름을 이어 쓴다.

검사 가능 범위: Vector 원본(SVG, PPTX 도형)은 좌표를 읽어 [자동] 판정한다. 책에 실린 그림이 Raster(PNG)이면 기하 판정 결과는 원본과 책의 그림이 같은 판일 때만 인정한다. (T1의 그림 151개는 모두 PNG, T2의 그림은 PPTX 도형이다.)

| 원본 상태 | 조건 | 기하 규칙 판정 |
| --- | --- | --- |
| 원본 없음 | PNG만 있음 | REVIEW REQUIRED(육안 검수로 판정) |
| 원본 있음, 판 미확인 | SVG 판정은 끝났으나 책의 PNG와 같은 판인지 확인되지 않음 | REVIEW REQUIRED (PASS로 올리지 않음) |
| 원본 있음, 판 일치 | 원본 SVG를 렌더해 책의 PNG와 화소 비교 통과 | [자동] 판정 결과를 그대로 인정 |

책의 PNG와 원본의 대응은 파일 이름이 아니라 그림 내용으로 정한다(SVG 렌더 이미지와 책 PNG의 지각 Hash 비교, SVG 글자와 Caption 대조). Word는 그림 파일 이름을 image1.png 같은 일련번호로 바꾸기 때문이다.

연결선(Wire)
- WIR-01 DIAGONAL [자동]: Block Diagram·회로 연결선은 수평·수직 직각 경로만 쓴다(FIG-02). 표준 Symbol·실제 파형·물리 형상은 예외.
- WIR-02 FLOAT [자동]: 선의 양 끝은 박스 변·Pin·다른 선·연결점 중 하나에 닿아야 한다. 허공에서 시작하거나 끝나는 선, 도형 몇 픽셀 앞에서 멈춘 선을 금지한다. 사례: stall·select 화살표가 MUX 사면 9px 아래에서 끝남, Mealy 분기 화살표가 출력 논리 상자 아래에서 멈춤.
- WIR-03 SLANT-EDGE [자동]: MUX 사다리꼴 등 기울어진 변에 닿는 선은 그 변 위의 실제 좌표로 계산한다. 외접 사각형 기준 좌표를 쓰지 않는다.
- WIR-04 SHAPE-EDGE [자동]: 선은 점선 그룹 테두리가 아니라 실제 도형의 변에 연결한다. 사례: ALU 입출력이 그룹 테두리에 붙음.
- WIR-05 BENDDOT [자동]: 연결점(Junction Dot)은 세 갈래 이상 선이 실제로 접속하는 분기에만 찍는다. 한 선이 꺾이는 곳, 박스에서 나오는 선의 시작점에는 찍지 않는다.
- WIR-06 CROSS [자동]: 접속하지 않고 교차하는 선에는 점을 찍지 않는다. 점이 있는 교차는 접속을 뜻한다(T2 도면 규약). 불필요한 교차는 경로를 바꿔 줄인다.
- WIR-07 PIERCE [자동]: 선이 관계없는 박스 내부를 관통하지 않는다. 사례: hold 되먹임선이 SELECT PRIORITY 박스 관통, port-B 주소선이 port-A 박스 관통.
- WIR-08 HUG [자동]: 선이 박스 변이나 다른 선에 붙어 평행하게 달리지 않는다(최소 간격은 Book Profile 값).
- WIR-09 WIRE-OVERLAP [자동]: 서로 다른 신호의 선이 같은 좌표에서 겹쳐 하나로 보이지 않는다.
- WIR-10 DETOUR [자동→확인]: 불필요한 우회 경로, 같은 연결을 두 번 그린 중복 화살표를 금지한다. 긴 귀환선은 Labeled Break(양 끝에 같은 이름 라벨)로 끊을 수 있다.
- WIR-11 FANOUT [검토]: 한 신호가 여러 곳으로 가면 모든 목적지에 연결한다. 사례: ImmGen 입력이 다섯 포맷 중 한 곳에만 연결됨.
- WIR-12 BUS-NO-TICK [자동]: 버스 신호에는 폭 표기(사선 + 비트 수)를 붙인다.

화살표(Arrow)
- ARR-01 ARROW-MIN [자동]: 화살표 축 길이는 최종 인쇄 크기 기준 Book Profile 최솟값(기본 0.14 in) 이상, 화살촉 길이의 1.5배 이상으로 한다. 사례: 0.052~0.10 in 화살표에서 축보다 머리가 길어 삼각형만 떠 보임.
- ARR-02 ARROW-TIP [자동]: 화살촉 끝은 대상 도형의 변에 정확히 닿는다. 도형 안으로 파고들거나 떨어지지 않는다. 원·이중 원에 닿는 선은 원의 실제 표면 좌표로 계산한다.
- ARR-03 ARROW-DOT [자동]: 화살촉과 연결점(원)이 겹치지 않는다.
- ARR-04 ARROW-WIRE [자동]: 화살촉이 다른 선 위나 선 중간에 놓이지 않는다.
- ARR-05 ARROW-GATE [자동]: 게이트 입력처럼 기호 자체가 방향을 나타내는 곳에는 화살촉을 생략한다. Clock 삼각형 표시 여부는 Book Profile에서 정한다.
- ARR-06 BIDIR [자동]: 양방향 화살표는 두 화살촉 사이에 축이 보일 만큼 길게 그린다(마름모처럼 뭉개짐 금지).
- ARR-07 DIRECTION [검토]: 화살표 방향은 실제 데이터·제어 흐름과 일치한다(TEC-03). 사례: Prefetch 방향(SSD → DRAM).

박스(Box)
- BOX-01 BOX-OVERLAP [자동]: 박스끼리 겹치지 않는다(의도된 그룹 테두리 제외). 최소 간격은 Book Profile 값(사례: 0.02 in로 붙어 보인 Compare·ALU Ctrl을 0.08 in로 조정).
- BOX-02 REGION [자동]: 박스가 소속 영역(Stage·Panel)의 경계를 넘지 않는다. 사례: Branch Target 박스가 EX 영역을 넘어 EX/MEM 레지스터 막대와 겹침.
- BOX-03 ORPHAN [자동]: 어떤 선과도 연결되지 않은 블록을 금지한다(범례·설명 상자 제외). 사례: Control Unit·Imm Gen이 선 없이 떠 있음.
- BOX-04 ALIGN [자동]: 같은 행·열의 박스는 기준선(상단·중심)을 맞춘다. 같은 그림 안에서 중심 정렬과 상단 정렬을 섞지 않는다.
- BOX-05 MISSING-INPUT [검토]: 순차 회로 블록에 Clock 등 필수 입력이 빠지지 않았는지 확인한다(그림 규약상 생략은 Caption에 명시).

글자(Label)
- LBL-01 TEXT-TEXT [자동]: 글자끼리 겹치지 않는다.
- LBL-02 TEXT-WIRE [자동]: 선·화살표가 글자를 관통하지 않는다.
- LBL-03 TEXT-BOX [자동]: 글자가 박스 밖으로 넘치거나 박스 변에 닿지 않는다(최소 내부 여백).
- LBL-04 WORD-BREAK [자동]: 단어 중간에서 줄이 바뀌지 않는다. 사례: `Instructi / on / Memory`.
- LBL-05 WRAP-COLLISION [자동]: 라벨 줄바꿈으로 인접 라벨과 충돌하지 않는다. 사례: `rs1 · rs2 · rd` 줄바꿈이 `RD1 · RD2`와 겹침.
- LBL-06 ARROW-LABEL [자동]: 라벨을 화살표 안에 겹쳐 넣지 않는다. 화살표 밖에 두고 해당 구간 중앙에 맞춘다.
- LBL-07 ON-RULE [자동]: 글자가 괘선·구분선 위에 걸치지 않는다.
- LBL-08 OFFPAGE [자동]: 그림 요소가 캔버스·안전 여백 밖으로 나가지 않는다.
- LBL-09 GLYPH [자동]: 원문자(①②)를 쓰지 않고 일반 숫자를 쓴다. 그림 안의 글꼴을 하나의 계열로 통일한다.

도면 공통
- DRW-01 [자동]: 좌표는 계산해서 정한다. 눈대중 좌표를 쓰지 않는다. 그림 생성 코드는 수평·수직이 아닌 연결을 만나면 오류로 멈추게 한다.
- DRW-02 [자동]: 도면 검사기는 고의 결함 삽입(Fault Injection)으로 각 규칙의 검출 능력을 확인한다. 검사 대상이 없거나 원본을 읽지 못하면 건너뛰지 않고 FAIL로 보고한다.
- DRW-03 [검토]: 자동 검사는 기하만 판정한다. 연결이 설계와 맞는지(Connectivity)는 TEC-03으로 사람이 판정한다.

### TABLE-SPEC / CODE-SPEC

- TAB-01: 표 제목은 위, Figure Caption은 아래. 표 제목·열 Header는 Bold, Header와 수치는 중앙, 설명은 좌측 정렬을 기본으로 한다.
- TAB-02: 단위·소수점 자릿수·비교 조건을 통일한다. 행 잘림, 열 폭 초과, 읽기 어려운 축소를 금지한다. 다음 페이지에 Header를 반복한다.
- TAB-03 [자동]: 16진수·주소·숫자 값은 셀 안에서 줄이 바뀌지 않는다. 줄바꿈되면 열 폭을 넓히거나 구분자 없는 표기로 바꾼다(값은 그대로). 사례: Book 3 W13-13 `0x4000_0000`이 `0x4000_000 / 0`으로 줄바꿈되어 다른 값으로 읽힐 위험.
- COD-01: Verilog, Python, C, Assembly 등은 고정폭 글꼴로 표시한다. 공백·들여쓰기·기호·대소문자를 원본 그대로 보존한다.
- COD-02: 줄바꿈은 의미가 변하지 않는 방식만 사용한다. 긴 코드의 경우 페이지 분할 또는 별도 파일 참조로 처리한다.
- COD-03: 출판 코드와 배포 코드의 버전·Hash·파일명을 연결한다. 설명용 축약 코드는 명시하고 실행 가능한 전체 코드와 구분한다.
- COD-04 [자동→확인]: 책에 실린 코드(그림으로 실린 코드 포함)는 배포 파일과 행 번호·코드·주석까지 일치한다. 그림 코드는 OCR로 읽어 줄마다 비교하고, 차이가 큰 줄은 확대해 눈으로 판정한다(OCR 결과 자체는 판정이 아님). 사례: Book 3 W04의 TODO 안내 주석이 배포 Skeleton과 달랐던 6페이지(배포 파일을 교재에 맞춰 재생성).

### PPTX-SPEC — T2 Page Template 전용

- PPT-01 [자동]: 글상자가 페이지 안전 여백 밖으로 나가거나 글자가 글상자 밖으로 넘치지 않는다. 사례: 과거 덱의 카드 경계 넘침.
- PPT-02 [자동]: 자동 맞춤(Shrink on overflow)으로 줄어든 글자도 최종 크기로 판정한다. 9 pt 미만은 FAIL(FIG-03).
- PPT-03 [자동]: 글자 Run 안에 줄바꿈 문자를 직접 넣지 않는다. 문단 또는 줄바꿈 요소를 쓴다. 사례: 과거 덱에서 Run 안 줄바꿈 333곳이 프로그램마다 다르게 표시됨.
- PPT-04 [자동]: 슬라이드 크기 선언과 실제 판형이 일치한다. 사례: 16:9 슬라이드에 4:3 형식 선언.
- PPT-05 [자동]: 글꼴은 Book Profile에 등록한 것만 쓴다. 등록되지 않은 글꼴, 대체 글꼴로 렌더된 글자를 보고한다. 사례: rev24 PDF가 Liberation Sans로 임베딩됨(Arial 대체), 영문 글꼴에 없는 글자의 대체.
- PPT-06 [자동]: 본문 글자가 그림(이미지) 안에 묻혀 검색·검사가 되지 않는 경우를 보고한다. 사례: 과거 덱에서 글자가 이미지로 들어가 편집 불가.
- PPT-07 [자동]: 같은 페이지의 도형 ID 중복을 금지한다.

### FRONT-MATTER-SPEC — 앞부분·뒷부분과 도서 정보

- FM-01 [자동]: 저자 소개·다른 저서 목록·시리즈명·권 번호·동반 도서 제목·출판사 표기는 하나의 Author Profile 파일과 대조한다. 책 제목은 정확한 공식 제목으로 쓴다. 사례: 시리즈 번호 혼동(KDP 시리즈 순서 정정), 동반 도서 제목 표기.
- FM-02 [자동]: 판권 페이지의 페이지 수·판형·연도는 최종 PDF·Book Profile과 일치한다. 사례: T2 판권 페이지 "212 pages, 8.5 x 8.5 in".
- FM-03 [자동]: 목차의 제목과 페이지 번호를 최종 PDF와 대조한다(REF-02). T2처럼 목차 페이지 번호를 직접 입력한 책은 반드시 검사한다.
- FM-04 [검토]: 뒤표지 인용·추천사는 출처와 사용 허락을 기록한다(REF-04). 사례: 뒤표지 인용 문구가 독자 리뷰에서 온 것.

## 04  기술적 정확성 및 참조 검수
Technical & reference integrity

공학 전문서적의 가장 중요한 품질은 기술적 정확성이다. 실제 실행·계산 근거와 원고를 대조하며, 단순 문장 교정이나 그림 생성 결과만으로 기술검증을 완료하지 않는다.

### TECHNICAL-SPEC

- TEC-01: 모든 주요 기술 주장에 근거를 연결한다. 공식 규격, Frozen RTL, 공식 PDK, 실제 Simulation, 저자 승인 계산식 등 사용 가능한 근거를 지정한다.
- TEC-02: 수식의 정의, 부호, 단위, 차원, 계산값, 유효 조건 및 경계값을 확인한다. 예제는 직접 재계산한다.
- TEC-03: 회로도·Block Diagram·Timing Diagram의 연결, 방향, Signal Name, Bit Width, Edge 및 동작 순서를 소스와 대조한다.
- TEC-04: Reference Waveform을 기대 동작으로, Actual Simulation Results를 실행 결과로 관리한다. 예측값을 실제 측정값으로 표시하지 않는다.
- TEC-05: Simulation 또는 FPGA 검증을 주장할 때 실행 조건, Testbench, Tool 버전, 결과 및 판정 근거를 보존한다.
- TEC-06: Source Code는 해당 버전에서 실행하거나 기존 검증 증거와 동일 Hash임을 확인한다. 책과 GitHub 배포 코드는 Freeze한다.
- TEC-07: 비교표는 동일 조건인지 확인한다. 공정, 전압, 온도, 모델, 시험 범위가 다르면 그 차이를 분명히 설명한다.
- TEC-08: 검증되지 않은 모델·결과를 검증 완료라고 표시하지 않는다. 출판된 기술 내용의 오류는 공개 전 해결하며, 기술적 의문은 저자 확인으로 넘긴다.
- TEC-09: Source에서 뒷받침되지 않는 정보, 존재하지 않는 참고문헌, 추측한 실험값을 새로 삽입하지 않는다.

### REFERENCE-SPEC

- REF-01: Chapter, Section, Figure, Table, Equation, Listing ID는 고유해야 한다. 자동 번호 갱신 후 중복·누락·잘못된 참조를 검사한다.
- REF-02: 목차의 제목·페이지 번호를 최종 PDF와 대조한다. 본문 인용에서 실제 대상이 존재해야 한다.
- REF-03: 참고문헌의 저자, 제목, 발행년도, DOI·URL 등을 실제 자료와 대조한다. URL 확인은 필요할 때만 수행한다.
- REF-04: 외부 그림·표·코드·Model은 저작권 및 출판 허가를 확인한다. 자체 제작과 인용·재구성을 구분한다.

검수 증거는 실제 파일·페이지·그림·Source 위치와 함께 저장한다. 외부 확인이 필요한데 자료가 없으면 REVIEW REQUIRED로 남긴다.

## 04A  내용 정확성 규칙 — 독자 지적 사례
Content integrity from reader feedback

오타는 아니지만 독자가 내용의 오류로 받아들인 사례를 규칙으로 만든다. 출처는 독자의 지적(2026-10~11)과 그에 따른 T1(1022~1108판)·T2(rev21~rev24) 수정이다. 대부분 [검토] 규칙이며, 자동 검사는 후보 문장을 찾는 데만 쓴다. 각 Chapter 검수 때 아래 목록을 체크리스트로 쓴다.

- CNT-01 단계 이름의 뜻 [자동→확인]: "MEM forwarding", "WB forwarding"처럼 단계 이름으로 경로·값을 부를 때, 그 이름이 값이 계산된 단계가 아니라 값을 꺼내는 파이프라인 레지스터의 위치임을 처음 등장할 때 밝힌다. 사례: T1 Chapter 1·3·10 수정(1022·1108판).
- CNT-02 Cycle별 위치 서술 [검토]: "이 Cycle에 명령어 X는 S 단계에 있다"는 서술은 파이프라인 표나 실행 결과와 대조한다. 사례: T1 Chapter 11의 MEM/WB 서술 오류 세 곳(1106판).
- CNT-03 비슷한 메커니즘의 구분 [검토]: Forwarding과 Register File Write-through처럼 결과가 같아 보이는 메커니즘은 각각 언제, 어디서, 어떤 값을 공급하는지 구분해 쓴다. 사례: T1 write-through 설명 오류와 Chapter 10 문단 추가(1022·1108판).
- CNT-04 Reset · Flush · Stall · Bubble [자동→확인]: 네 동작을 섞어 쓰지 않는다. Flush 때 레지스터에 쓰는 값(예: PC = 0)은 그 값을 쓰는 이유와 영향이 없는 이유를 밝힌다. 같은 문장에 reset과 flush가 함께 나오면 후보로 보고한다. 사례: T1 Chapter 8 PC 복사 문단(1106판). 이 지적은 Interrupt 복귀 주소(mepc) 동작 확인으로 이어졌다.
- CNT-05 선행 지식 [검토]: 아직 설명하지 않은 개념(Hazard, Stall, 명령어 형식 등)을 쓰면 짧은 정의나 설명 위치를 함께 적는다. 사례: T1 Chapter 2 Stall 문단 추가(1022판).
- CNT-06 설계 선택의 이유 [검토]: 독자에게 낯선 설계 선택(예: Branch 판정에 Zero Flag 사용)은 이유나 관례(MIPS 계열 교재와의 호환 등)를 밝힌다. 사례: 독자의 Zero Flag 질문(설계는 유지, 설명 보강 과제).
- CNT-07 범위 선언 [검토]: 부분 구현이나 단순화는 처음 등장하는 곳에서 밝힌다. 사례: T2 Part II가 Single-cycle 부분 구현이라는 범위 안내(46페이지, rev23).
- CNT-08 그림의 생략 [자동→확인]: 그림에서 경로·유닛을 생략했으면 그 그림의 Caption이나 바로 옆 본문에 생략 사실과 전체가 나오는 위치를 적는다. 사례: T2 80~81페이지 전체 도면에 Branch Hazard 경로와 Flush 배선이 없다는 지적, 81페이지 주석 추가.
- CNT-09 본문에 나온 제어 흐름의 그림 [검토]: 본문이 설명하는 제어 흐름(예: ALU 비교 결과 → Branch Taken → IF/ID·ID/EX Flush)은 책의 어느 그림에서든 끝까지 보여야 한다. 보이지 않으면 CNT-08로 밝힌다.
- CNT-10 확대 그림의 끊긴 선 [자동]: 전체 도면에서 잘라 낸 그림은 영역 밖으로 나가는 선마다 Edge Label을 붙이고, 이름은 전체 도면과 같게 쓴다(IDN-02). 사례: 독자의 "Some pictures don't include all the lines" 지적.
- CNT-11 동반 도서 대응 [검토]: 같은 CPU를 다른 추상화 수준으로 설명하는 두 책은 대응 관계(T1의 zero flag·Hazard_Branch_Unit·branch_taken·pipe_flush ↔ T2의 Compare·Branch Target·PCSrc)를 Book Profile에 두고, 서로 모순되지 않게 쓴다.
- CNT-12 독자 지적 기록 [검토]: 독자 지적은 Rule ID와 연결해 기록한다(지적 내용 · 해당 페이지 · 판정: 오류 / 설명 부족 / 의도된 설계 · 조치 · 반영 판). 의도된 설계로 판정해도 설명 보강 여부를 따로 결정한다. 새로운 유형이면 새 Rule ID를 만든다.

## 05  전 페이지 검수 규격
Page-by-page visual quality

출판용 PDF를 생성한 뒤 모든 페이지를 개별적으로 검사한다. 문서 텍스트 추출, 페이지 수 검사, 축소 Contact Sheet, 일부 페이지 샘플링만으로 육안검수를 대신할 수 없다.

### PAGE-SPEC

- PAGE-01: 최종 PDF의 전 페이지를 200 dpi 이상으로 Rendering한다. 원본 PDF와 동일한 페이지 수 및 순서를 확인한다.
- PAGE-02: 각 페이지를 100% 이상 확대하여 상·하·좌·우 영역을 실제 확인한다. 그림·수식·코드는 필요 시 더 확대한다.
- PAGE-03: 본문, Header/Footer, 페이지 번호, 도형, 표, Caption의 잘림 및 겹침을 확인한다.
- PAGE-04: 실제 인쇄 크기에서 글자 가독성을 확인한다. 지나친 축소, 좁은 열, 깨진 기호, 대비 부족을 수정한다.
- PAGE-05: 의도하지 않은 빈 페이지나 큰 공백을 제거한다. Chapter 구분을 위한 의도적 공백은 예외 기록한다.
- PAGE-06: Heading만 페이지 끝에 남지 않게 한다. 본문 고아줄·과부줄 및 문단 흐름을 검토한다.
- PAGE-07: Figure와 Caption, Table 제목과 첫 행을 가능한 같은 페이지에 둔다. 분할된 표·코드의 연속성을 확인한다.
- PAGE-08: 표·코드가 여백을 넘어가지 않아야 한다. 가로 페이지가 필요한 경우 Book Profile에서 명시한다.
- PAGE-09: 왼쪽/오른쪽 페이지의 Gutter 및 바깥쪽 여백을 확인한다. Header/Footer 위치가 일관되어야 한다.
- PAGE-10: 페이지 번호는 의도한 시작점부터 순서대로 이어져야 한다. PDF Index와 인쇄 페이지 번호를 함께 기록한다.
- PAGE-11: 목차, Figure·Table 참조와 실제 페이지를 대조한다. Front Matter의 Roman 번호는 Profile에 따를 수 있다.
- PAGE-12: 전체 디자인 일관성, 장 시작 방식, 용어와 단위, 인쇄용 흑백 대비를 확인한다.
- PAGE-13: 검수 대상 PDF Hash, 페이지 번호, 검수자, 일시, 확대 확인 여부, 결과와 지적 사항을 기록한다.
- PAGE-14: 수정 후 PDF를 다시 생성하고 변경 페이지 및 연쇄 조판 영향을 받은 페이지를 재검수한다.
- PAGE-15: 최종 PDF의 모든 페이지에 유효한 검수 기록이 있어야 한다. 자동검사 PASS만으로 육안검수 상태를 PASS로 바꾸지 않는다.
- PAGE-16 [자동]: 개정 후에는 이전 PDF와 페이지별 화소 비교를 해서, 의도한 페이지만 바뀌었는지 확인한다. 예상하지 않은 페이지가 바뀌었거나, 바뀌어야 할 페이지가 그대로면 FAIL이다. 페이지 수가 다르면 FAIL이다.
- PAGE-17 [자동]: 본문·노트의 페이지 참조(예: W03-22, "page 81", "Figure 11-5")는 실제 범위 안에 있어야 하고, 페이지마다 자기 번호 표기가 있어야 한다. 참조 형식은 Book Profile에서 정한다.
- PAGE-18 [자동]: 개정 전후 비교 자료는 같은 페이지끼리 나란히 놓고, 두 페이지의 제목이 다르면 FAIL이다(잘못된 쌍 비교 방지).

비용 절감: 동일 렌더링 환경에서 페이지 이미지와 내용·참조·관련 근거가 변경되지 않았음을 확인한 경우에만 기존 검수 결과를 재사용한다. Spec이나 Template 변경 시 영향 범위를 다시 판정한다.

## 06  KDP 인쇄용 출판 규격
KDP print preparation

KDP 규격은 EdgePublish 내부 디자인 목표와 별도로 관리한다. 책마다 판형·용지·인쇄 방식·페이지 수에 맞는 최신 공식 요구사항을 선택하고, 출판 전 Print Previewer에서 최종 확인한다.

### KDP-SPEC — Paperback 기준

- KDP-01: 판형, 용지, 잉크, 읽기 방향, Bleed 및 페이지 수 조합의 허용 여부를 공식 표와 대조한다. 판형을 하드코딩하지 않는다.
- KDP-02: No bleed 본문 PDF 크기는 Trim과 동일. Full bleed는 Trim보다 폭 0.125 in, 높이 0.25 in 크게 설정한다. [1]
- KDP-03: 최종 페이지 수에 맞는 Gutter 및 외부 여백을 공식 표에서 선택한다. 조판 후 페이지 수가 바뀌면 다시 확인한다. [2]
- KDP-04: 본문은 펼침면이 아닌 단일 페이지 PDF. 모든 글꼴은 임베딩되어야 한다. KDP의 최소 글자 7 pt와 별개로 내부 가독성 기준을 적용한다. [1]
- KDP-05: 배치 크기 기준 Raster 이미지 300 dpi 이상을 확인한다. PDF의 잘못된 투명도, 주석, 재단선, 빈 자리표시자 및 암호화를 점검한다. [1]
- KDP-06: 표지는 최종 본문 페이지 수·용지·제본 정보를 사용해 공식 Cover Calculator에서 규격을 정한다. 책등, Bleed, Barcode 공간을 확인한다. [3]
- KDP-09 [자동]: 본문 페이지 수가 바뀌면 책등 폭을 다시 계산하고, 표지를 다시 만들지 여부와 그 근거를 기록한다. 사례: T1 1108판 221페이지(표지 재작업 없이 승인).
- KDP-10 [자동]: 본문 PDF에 재단선·회색 괘선·Barcode 자리표시 같은 제작용 흔적이 남지 않는다. 사례: T1 출판 준비 때 회색 괘선과 Barcode 흔적 제거.
- KDP-11 [자동]: 표지의 글자·그림이 안전 영역 안에 있는지 화소 검사로 확인한다. 사례: 과거 표지의 Trim 안전 여백 침범과 글자·그림 겹침.
- KDP-12 [자동→확인]: 같은 책의 Paperback·Hardcover·Kindle(Print Replica)은 같은 승인 본문에서 만든다. 판형이 다르면 페이지 참조와 목차를 다시 검사한다.
- KDP-13 [자동]: 출판 PDF의 인쇄 품질을 검사한다. 색 공간(Book Profile: 표지 CMYK, 컬러 본문·eBook RGB 허용 여부), 최소 선 굵기(Book Profile 값), 굵기 0인 선(Hairline) 금지, 글꼴 임베딩, 페이지 크기. 도구: engine/audit pdf_ops_audit.
- KDP-14 [자동]: 표지는 책등 폭(용지·페이지 수 기준), 안전 영역, Barcode 금지 영역, 총 잉크량(TAC)을 검사한다. 책등 폭은 안내선 바깥 테두리가 아니라 Cover Calculator 값으로 잰다. 도구: engine/audit print_layout_audit, colorman(sRGB → FOGRA39 CMYK, TAC 240%).
- KDP-15 [자동]: 업로드용 이미지(표지·썸네일)는 화소 크기·색 모드·파일 크기·파일 이름·PNG Chunk를 검사한다. Content Credentials(caBX) 같은 불필요한 Chunk는 업로드 전에 제거한다. 사례: 인프런 업로드 반려(caBX). 도구: engine/audit image_spec_audit.
- KDP-07: 표지의 책 제목·저자명·판 정보가 본문 및 KDP 등록 정보와 일치해야 한다. 출판권과 이미지 사용권을 확인한다.
- KDP-08: 최종 Interior PDF 및 Cover PDF를 KDP에 직접 올려 Print Previewer를 확인하고, 필요한 경우 Proof Copy로 인쇄 품질을 확인한다. 자동 업로드·자동 출판은 하지 않는다.

### 공식 규격 출처

[1] Amazon KDP — Paperback Submission Guidelines
https://kdp.amazon.com/en_US/help/topic/G201857950

[2] Amazon KDP — Set Trim Size, Bleed, and Margins
https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6

[3] Amazon KDP — Print Cover Calculator and Templates
https://kdp.amazon.com/cover-calculator

2026-12-05 확인. 위 수치는 Paperback용이며 다른 제본 형식에 그대로 적용하지 않는다. 공식 요구사항은 출판 시점에 다시 확인한다. v1.0은 규격 검사 및 파일 생성에 집중하며 표지의 자동 디자인은 필수가 아니다.

## 07  최소 기능 및 비용 관리
Local implementation & workflow

EdgePublish는 기능이 많을수록 좋은 프로그램이 아니다. 매번 반복하는 작업을 정확히 줄이는 것이 목적이다. 기존 Word 원고와 출판 Template을 최대한 재사용하며, 자체 조판 엔진이나 유료 AI 플랫폼은 개발하지 않는다.

### v1.0 메뉴 및 구현 범위

| 메뉴 | 기능 |
| --- | --- |
| Book Project | 원고(DOCX·PPTX)·그림 원본·표·코드·근거 자료·배포 패키지 Manifest 등록, 원본 보존, Revision 및 Backup. |
| Book Settings | 판형·여백·글꼴·Template(T1/T2) 선택, Book Profile과 Master Spec 규칙·규칙 파일 관리. |
| Manuscript | Chapter·Section 구성, Template Style 적용, 작업 DOCX 생성, 번호·참조 대조. |
| Figures & Tables | 그림·표 목록, 그림 원본 형식, 번호·Caption·본문 인용 대조, 도면 기하 검사 결과. |
| Page Preview | 저자가 만든 PDF 불러오기, 전 페이지 렌더링, 페이지별 확대 육안검수와 기록. |
| Quality Check | 02A·03·04·04A·05·06장 규칙 검사 결과, 지적 사항·수정·재검수 및 승인. |
| Cover | 최종 페이지 수·용지 기준 책등 폭 계산, 앞·뒤표지 이미지 배치로 Cover PDF 조립(디자인은 저자). |
| Export | 승인된 DOCX·Interior PDF·Cover PDF·검수보고서·Change Log·Manifest. |

GUI는 Streamlit으로 만들고 검사 엔진과 분리한다. 화면은 엔진을 호출해 결과만 보여 준다. 색상은 푸른색 계열 공통 Theme를 쓰고 붉은색 계열은 쓰지 않는다. 첫 구현 화면은 Book Project와 Page Preview이다.

### BUILD / COST-SPEC

- BLD-01: Python과 기존 라이브러리를 사용한다. DOCX 편집은 python-docx, PPTX 분석은 python-pptx, PDF 분석은 PyMuPDF 등으로 구현한다. PDF는 저자가 Word(T1)·PowerPoint(T2)에서 직접 만든다. Word 목차는 PDF 저장 전에 저자가 갱신한다.
- BLD-02: 복잡한 Word 수식, 그림, 표, 필드가 변환 과정에서 바뀌는지 Reference Book으로 확인한다. Renderer를 바꾸면 재검증한다.
- BLD-03: Local 폴더에 source, template, assets, build, review를 분리한다. Save/Restore·Backup 및 이전 Revision 복구를 지원한다.
- BLD-04: 문서·그림·페이지별 Hash 및 검수 근거를 보관한다. 변경이 없는 항목은 반복 검사하지 않는다.
- BLD-05: 정규식·수치·번호·파일·해상도 등 규칙 기반 검사를 우선한다. AI는 문맥 또는 기술 설명 검토에만 필요한 범위로 사용한다.
- BLD-06: 자동 외부 전송, 신규 유료 API, 반복 Agent 실행, 불필요한 전체 재검수는 금지한다. Local 검수 결과를 수동으로 가져올 수 있게 한다.
- BLD-07: 불러온 PDF가 어느 작업 DOCX·PPTX에서 나왔는지 확인한다. 작업 파일 Hash를 기록하고, 그 파일의 Heading·Caption 목록을 PDF 텍스트와 대조한다. 판형이 Book Profile과 다르거나, 임베딩되지 않은 글꼴이 있거나, 목차 페이지 번호가 실제 Heading 위치와 다르면(목차 갱신 누락) FAIL로 보고한다.
- BLD-08: Word PDF 저장 권장 설정을 사용자 안내서(USER_GUIDE_KR.md)에 적는다. 파일 → 옵션 → 고급 → 이미지 크기 및 품질: "파일의 이미지 압축 안 함", 기본 해상도 "High fidelity". PDF 저장 시 최적화 "표준(온라인 게시 및 인쇄)". 그림 해상도는 KDP-05로 다시 확인한다.
- BLD-09: 규칙 파일(rules/)의 각 항목은 Rule ID·패턴·권장 표기·적용 Template·예외 사유를 가진다. 규칙 추가는 코드 수정 없이 규칙 파일만 바꿔 반영한다.
- BLD-10: 페이지 검수 엔진은 기존 도구 figure_review_toolkit.py(render · zoom · refcheck · codecheck · pixdiff · compare · record · selftest)를 기반으로 한다. Page Preview·Quality Check 화면은 이 엔진을 호출한다. 일반화할 부분: refcheck의 참조 형식(Wnn-p)을 Book Profile 설정으로, PPTX 전용 입력을 DOCX·PDF까지, record의 최종 판정을 QA-08 상태로 확장한다.
- BLD-11: 모든 검사 기능은 selftest에 "통과해야 할 경우"와 "실패해야 할 경우"를 함께 가진다. 현재 figure_review_toolkit.py selftest는 pixdiff·record·render만 다루므로 refcheck·codecheck·compare의 고의 결함 시험을 추가한다.
- BLD-12: 검사 도구 구성 — (1) pptx_figure_check.py: 이미 만든 PPTX(T2, L1, L2)의 도형 좌표를 읽어 DRAWING-SPEC 검사. (2) engine/audit/figure_audit: EdgePublish 빌더가 그림을 그리며 원장(Ledger)에 기록한 좌표로 검사(새로 그리는 그림). (3) engine/audit print_layout·pdf_ops·image_spec: KDP-13~15. (4) figure_review_toolkit.py: 페이지 렌더링·전후 비교·검수 기록. 모든 도구는 입력이 없으면 실패로 끝나고, 결과는 공통 구조(Rule ID·위치·판정)로 모은다.

개발 범위 제외: 회원 관리, Cloud, 자동 집필, 자동 출판, 자체 대형 언어모델, 별도 조판 엔진, EPUB, 자동 표지 디자인. 기존 Template으로 가능한 기능은 새로 개발하지 않는다.

## 08  검수 승인 Gate 및 인수 기준
Review, release & acceptance

검수는 원고 제작과 분리해 수행한다. 오류를 발견하면 수정·재검수하고, 최종적으로 저자가 출판을 승인한다. 개발용 결과보고와 사용자에게 전달할 최종 원고는 구분한다.

### REVIEW-SPEC

- QA-01: 검수 항목마다 Rule ID, 대상 파일·페이지·객체, 검사 방법, 증거, 결과, 수정 Revision 및 검수자를 기록한다.
- QA-02: 상태는 PASS / FAIL / REVIEW REQUIRED / NOT RUN / N/A로 구분한다. N/A는 사유를 기록하며 미실시를 PASS로 처리하지 않는다.
- QA-03: Critical: 기술 오류, 원본 손실, 코드·결과 불일치, 저작권·출판 규격 위반. Major: 읽기 어려운 페이지, 참조 오류, 실습 흐름 훼손. Minor: 의미에 영향 없는 편집 문제.
- QA-04: Critical·Major는 0건이어야 한다. Minor도 수정 우선이며, 저자가 승인한 예외만 남긴다. 필수 검수에 NOT RUN·REVIEW REQUIRED가 남으면 출판 승인 불가.
- QA-05: 최초 실패·수정 전후 Diff를 보존한다. 판정 기준을 낮추어 PASS로 바꾸지 않는다. 필요한 경우 제작 과정과 분리된 검수 또는 저자 직접 확인을 실시한다.
- QA-06: 수정 후 해당 규칙과 조판 영향을 다시 확인한다. 최종 승인 PDF의 Hash를 기록하여 승인 후 다른 파일이 출판되지 않도록 한다.
- QA-07 [자동]: 페이지 검수 기록은 페이지마다 하나씩 둔다. 기록 형식(JSON)은 Book 3 W03~W14 536페이지 검수 기록을 기준으로 한다: 단위(Week·Chapter) → page_count → 페이지별 figure(OK/N/A) · waveform(OK/N/A) · readability(OK/Minor/Fixed) · finding(내용 필수) · modified(No/Textbook/Distributed file). 보고서는 9열 표(단위, Page, 제목, Figure·RTL 일치, Waveform 정확성, 가독성, 발견 사항, 수정 대상, 최종 판정)로 만든다. 기록이 없거나 finding이 빈 페이지가 하나라도 있으면 FAIL이다.
- QA-08: 최종 판정 열은 QA-02의 상태(PASS / FAIL / REVIEW REQUIRED / NOT RUN / N/A)와 "PASS (after fix)"를 쓴다. 수정한 페이지는 수정 대상(교재 / 배포 파일)을 구분해 기록한다.
- QA-09: 도구와 판정자의 역할을 나눈다. 도구는 빠지는 페이지가 없도록 볼 자료(페이지 이미지·확대 이미지·비교 자료)를 만들고, 자동으로 할 수 있는 검사를 하고, 결과를 기록한다. 배선, 화살표 방향, MUX 데이터·select 입력, Junction Dot, Waveform 값의 맞고 틀림은 사람이나 승인된 모델이 이미지를 보고 판정한다.

### 개발 인수검사 — 기존 출판 도서 1권

| Gate | 합격 조건 |
| --- | --- |
| G1 Import / Build | 원본 보존, 기존 Template 적용, DOCX·PDF 생성. 수식·그림·표·코드 누락 0건. |
| G2 검출 성능 | 고의로 삽입한 한글, 오타, 영국식 철자, 내부 용어, 내부 관찰 표현, 단정 표현, 식별자 불일치, 그림 재사용, 본문·그림 수치 불일치, 겹침, 부유 화살표, 박스 관통, 저해상도, 틀린 참조, 코드 변경 등을 규칙/육안 검사에서 검출. 정상 대조(오탐 없음)도 확인. |
| G3 Revision / Restore | 수정 후 이전 Revision 복원, 동일 페이지 재사용 및 변경 페이지 재검수 가능. |
| G4 Final Package | 모든 필수 Gate 충족, 전 페이지 육안검수, KDP 규격 확인, 저자 승인 및 Hash 일치. |

### 최종 산출물 및 확정 정책

작업 DOCX, 최종 Interior PDF, 해당 시 Cover PDF, QA Report, Change Log, Source/Asset Manifest를 저장한다. Master Spec v1.0은 공통 기준으로 동결하고 책별 Profile만 변경한다. 새로운 출판 오류가 발견되면 고유 Rule ID를 추가하여 차기 Spec Revision으로 관리한다.

## 부록 A  기준 도서 시험 검사 결과

기준 도서 검사 결과는 저장소 밖에 보관한다(공개 저장소에 싣지 않음).

## 변경 이력

| 판 | 일자 | 변경 내용 | 승인 |
| --- | --- | --- | --- |
| v1.0 | 2026-12-05 | 최초 작성 | 저자 |
| v1.1 | 2026-12-05 | 01장 Book Profile에 Template type·PDF 생성·그림 원본·배포 패키지 Manifest 추가, 등록 Template T1·T2 추가. 02장 TXT-05 추가. 02A장 신설(US·RD·INT·OBS·CLM·IDN·SCP). 03장 FIG-11~16과 DRAWING-SPEC(WIR·ARR·BOX·LBL·DRW) 추가. 04A장 신설(CNT-01~12, 독자 지적 사례). 07장 메뉴 8개로 변경, BLD-01 PDF 생성 주체를 저자로 변경, BLD-07~09 추가. 08장 G2 검출 대상 확대. | 저자 검수 대기 |
| v1.1 (보완) | 2026-12-05 | 03장 DRAWING-SPEC 검사 가능 범위를 원본 상태 3단계 판정으로 변경(원본 없음 / 판 미확인 / 판 일치), 원본과 책 그림의 대응 방법 명시. | 저자 검수 대기 |
| v1.1 (보완 2) | 2026-12-05 | FIG-11 강화, FIG-17~21 추가(Caption 일치, Caption 없는 그림, 그림 속 글자 OCR 검사, 사진 해상도, 인쇄 크기 글자 판정). PPTX-SPEC(PPT-01~07), FRONT-MATTER-SPEC(FM-01~04) 신설. KDP-09~12 추가. 부록 A 기준 도서 시험 검사 결과 추가. | 저자 검수 대기 |
| v1.1 (보완 3) | 2026-12-05 | INT-02를 예외 없는 금지로 강화(검증 상태 표기 일체 금지). 그림 원본 판 미확인 상태를 REVIEW REQUIRED로 통일. TAB-03, COD-04, PAGE-16~18, QA-07~09, BLD-10~11 추가(Book 3 W03~W14 536페이지 검수 기록과 figure_review_toolkit.py 반영). | 저자 검수 대기 |
| v1.1 (보완 4) | 2026-12-05 | 03장 STYLE-SPEC(STY-01~12) 신설: 저자 지정 기준 도면 양식(1권그림MNIST.xlsx "그림2 block" 20장). | 저자 검수 대기 |
| v1.1 (보완 5) | 2026-12-05 | 00장 출판 트랙 신설(L 강의 PPT: L1·L2 / K Amazon KDP: T1·T2), LECTURE-SPEC(LEC-01~10). KDP-13~15(PDF 인쇄 품질, 표지 책등·안전영역·TAC, 업로드 이미지 Chunk) 추가. BLD-12 검사 도구 구성. edgepublish_audit 1.0.0 통합. 부록 A에 rev24 그림·PDF 검사 결과 추가. | 저자 검수 대기 |
| v1.1 (보완 6) | 2026-12-05 | 트랙 P(논문, P1_IJIBC) 추가, PAPER-SPEC(PAP-01~06). 부록 A에 논문 2편 검사 결과 추가. Streamlit 화면(app.py)과 text_check.py 추가. | 저자 검수 대기 |

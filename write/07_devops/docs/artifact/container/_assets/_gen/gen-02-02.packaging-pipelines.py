# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 02-02.packaging-pipelines — Jib · CNB · BuildKit Golden Dockerfile 3갈래 패키징 파이프라인 데이터 흐름
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 이상(kr-ratio >= 1.3%) 보장을 위한 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 44


W, H = 992, 540
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "CONTAINER · 02-02 DATA FLOW",
    "JVM 컨테이너 패키징 3갈래 파이프라인 비교",
    "같은 Spring Boot 소스와 의존성이 Jib, Cloud Native Buildpacks, BuildKit Golden Dockerfile 세 경로를 거치며 실행하는 단계와 생성 레이어 비교",
    lead="같은 Spring Boot 애플리케이션이 세 파이프라인에서 컨테이너 실행 여부와 최종 레이어 구성을 가르는 지점",
)

LANE_X, LANE_W = 16, 104
COL_X0, SLOT, CARD_W, CARD_H = 136, 172, 140, 72
STEP_Y = 96
LANE_Y0, LANE_STRIDE = 144, 108

STEPS = [
    ("1", "입력", False),
    ("2", "빌드 준비", False),
    ("3", "컨테이너 실행", False),
    ("4", "내보내기", False),
    ("5", "이미지 산출", False),
]

LANES = [
    ("Jib", "Gradle JVM"),
    ("CNB", "Builder 실행"),
    ("Golden DF", "BuildKit"),
]


def col_x(c):
    return COL_X0 + SLOT * c


def col_cx(c):
    return col_x(c) + CARD_W // 2


def lane_y(r):
    return LANE_Y0 + LANE_STRIDE * r + 18


# 1. Background lane tints and dividers
for r in range(len(LANES)):
    y = LANE_Y0 + LANE_STRIDE * r
    if r % 2 == 0:
        d.o.append(f'<rect x="{LANE_X + LANE_W}" y="{y}" width="{W - LANE_X - LANE_W - 16}" height="{LANE_STRIDE}" fill="#F5F5F306"/>')
    d.line(LANE_X, y, W - 16, y, RULE, 0.8)
d.line(LANE_X, LANE_Y0 + len(LANES) * LANE_STRIDE, W - 16, LANE_Y0 + len(LANES) * LANE_STRIDE, RULE, 0.8)

# 2. Step header pills (uniform neutral headers; focal is single node at Lane 2 Col 2)
for idx, (num, label, is_focal) in enumerate(STEPS):
    cx = col_cx(idx)
    pw = 136
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - pw // 2, STEP_Y, pw, 28, fill, stroke, 1.4 if is_focal else 0.9, 14)
    d.t(cx, STEP_Y + 19, f"{num} · {label}", 13, ACC if is_focal else INK, KR, "middle", 600)

# 3. Lane labels
for r, (nm, sub) in enumerate(LANES):
    y = LANE_Y0 + LANE_STRIDE * r + 6
    d.box(LANE_X, y, LANE_W, LANE_STRIDE - 12, PAPER2, RULE, 0.9, 6)
    nm_kr = any("가" <= c <= "힣" for c in nm)
    sub_kr = any("가" <= c <= "힣" for c in sub)
    d.t(LANE_X + LANE_W // 2, y + 40, nm, 13, INK, KR if nm_kr else MONO, "middle", 600)
    d.t(LANE_X + LANE_W // 2, y + 64, sub, 13 if sub_kr else 12, MUTED, KR if sub_kr else MONO, "middle")

# 4. Arrows (drawn before nodes; orthogonal only; numbered per path)
y0 = lane_y(0) + CARD_H // 2
y1 = lane_y(1) + CARD_H // 2
y2 = lane_y(2) + CARD_H // 2

# Lane 0 (Jib): skips col 2 (no container execution)
d.arrow([(col_x(0) + CARD_W, y0), (col_x(1) - 2, y0)], OK, "ok", 1.4)
d.t((col_x(0) + CARD_W + col_x(1)) // 2, y0 - 12, "A1", 12, OK, MONO, "middle", 600)

d.arrow([(col_x(1) + CARD_W, y0), (col_x(3) - 2, y0)], OK, "ok", 1.5, dash="5 3")
d.t(col_cx(2), y0 - 14, "A2 · 컨테이너 미실행", 13, OK, KR, "middle", 600)

d.arrow([(col_x(3) + CARD_W, y0), (col_x(4) - 2, y0)], OK, "ok", 1.4)
d.t((col_x(3) + CARD_W + col_x(4)) // 2, y0 - 12, "A3", 12, OK, MONO, "middle", 600)

# Lane 1 (CNB): all 5 steps
for c, tag in [(0, "B1"), (1, "B2"), (2, "B3"), (3, "B4")]:
    d.arrow([(col_x(c) + CARD_W, y1), (col_x(c + 1) - 2, y1)], INFO, "info", 1.4)
    d.t((col_x(c) + CARD_W + col_x(c + 1)) // 2, y1 - 12, tag, 12, INFO, MONO, "middle", 600)

# Lane 2 (Golden DF): focal at col 2 (CDS/AOT training run)
for c, tag in [(0, "C1"), (1, "C2"), (2, "C3"), (3, "C4")]:
    is_f = c == 1
    col = ACC if is_f else WARN
    mk = "acc" if is_f else "warn"
    d.arrow([(col_x(c) + CARD_W, y2), (col_x(c + 1) - 2, y2)], col, mk, 1.5 if is_f else 1.4)
    d.t((col_x(c) + CARD_W + col_x(c + 1)) // 2, y2 - 12, tag, 12, col, MONO, "middle", 600)

# 5. Nodes (Lane 0 col 2 intentionally empty to show zero container execution)
NODES = [
    # Lane 0 — Jib
    (0, 0, "시작: 클래스·의존성", "build.gradle", OK, False),
    (0, 1, "JVM tar 조립", "고정 시각(+1초)", OK, False),
    (0, 3, "HTTP API 직송", "바뀐 레이어만", OK, False),
    (0, 4, "Docker V2.2/OCI", "무데몬 5계층", OK, False),
    # Lane 1 — CNB
    (1, 0, "시작: bootJar", "Builder 진입", INFO, False),
    (1, 1, "analyze·detect", "restore 캐시", INFO, False),
    (1, 2, "Lifecycle build", "JRE · SBOM 메타", INFO, False),
    (1, 3, "export 결합", "Run Image 합침", INFO, False),
    (1, 4, "OCI 계층 분리", "rebase 가능", INFO, False),
    # Lane 2 — Golden Dockerfile
    (2, 0, "시작: bootJar", "Dockerfile", WARN, False),
    (2, 1, "jarmode=tools", "extract 4계층", WARN, False),
    (2, 2, "COPY 뒤 트레이닝", "jsa · aot 생성", ACC, True),
    (2, 3, "이미지 push", "BuildKit 캐시", WARN, False),
    (2, 4, "표준 OCI 이미지", "USER 10001 · 캐시", WARN, False),
]

for r, c, title, sub, tone, is_focal in NODES:
    x = col_x(c)
    y = lane_y(r)
    d.tone(x, y, CARD_W, CARD_H, tone, 6, "18" if is_focal else "12", 1.6 if is_focal else 1.1)
    t_kr = any("가" <= ch <= "힣" for ch in title)
    s_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(x + CARD_W // 2, y + 28, title, 13 if t_kr else 12, tone, KR if t_kr else MONO, "middle", 600)
    d.t(x + CARD_W // 2, y + 52, sub, 13 if s_kr else 12, INK if is_focal else MUTED, KR if s_kr else MONO, "middle")

LEG_Y = 488
d.legend(
    LEG_Y,
    [
        ("Jib (무컨테이너)", OK),
        ("CNB (Builder 분리)", INFO),
        ("Golden DF (BuildKit)", WARN),
        ("트레이닝 런 핵심", ACC),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "02-02.packaging-pipelines.svg")
d.save(out_path)
print("ok gen-02-02.packaging-pipelines")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 01-01 §5 Puma→Redis 큐 적재(1)→즉시 응답(2)→Sidekiq 워커 소비(3)→PostgreSQL/Gitaly/외부 송신 및 재시도·Dead 큐·UI webhook 경로 비교
"""01-01 Sidekiq 비동기 잡 흐름과 webhook 방화벽 경계 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-01-01.sidekiq-async-flow.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


# 파라미터 격자 (4의 배수 정렬)
W = 952
LABEL_W = 120
HDR_Y, HDR_H = 92, 36
LANE_Y0 = 140
LANE_H = 140
NODE_TOP = 40
NODE_H = 76
N_LANES = 3

LANES_BOT = LANE_Y0 + N_LANES * LANE_H  # 560
LEG_Y = LANES_BOT + 20  # 580
H = LEG_Y + 52  # 632
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 4열 균일 배치 (폭 172, 간격 36)
COLS = [
    (136, 172, "01 요청 · 적재", False),
    (344, 172, "02 큐 · 응답", False),
    (552, 172, "03 소비 · 실행", True),  # focal step
    (760, 172, "04 외부 · 재시도", False),
]
COL_CXS = [x + w // 2 for x, w, _, _ in COLS]
LANE_YS = [LANE_Y0 + k * LANE_H for k in range(N_LANES)]
NODE_YS = [y + NODE_TOP for y in LANE_YS]
MID_YS = [y + NODE_H // 2 for y in NODE_YS]

d = D13(
    W,
    H,
    "DATA-FLOW · 01-01 §5 SIDEKIQ",
    "Sidekiq 비동기 잡 적재·소비·재시도와 webhook 송신 경로",
    "Puma(Rails)가 Redis 큐에 잡을 먼저 적재(1)한 뒤 웹 클라이언트나 Gitaly 훅 호출에 즉시 응답(2)하면 Sidekiq 워커가 소비(3)해 PostgreSQL·Gitaly 반영(4a)과 외부 메일·webhook 송신(4b), 예외 실패 시 워커별 재시도·Dead 큐 이동(5)을 처리하며, UI 수동 테스트·재전송 webhook 은 Puma 에서 동기 송신(4c)되는 흐름도.",
    lead="시작: 웹·API 쓰기, Gitaly post_receive 훅, UI 테스트 — 큐에 먼저 적재하고 본 요청·훅에 바로 응답합니다",
)

# 1. 배경 레인 띠와 구분선 (sw=0.9 로 범례 0.8 과 분리)
for k in range(N_LANES):
    if k % 2 == 0:
        d.o.append(
            f'<rect x="12" y="{LANE_YS[k]}" width="{W - 28}" height="{LANE_H}" '
            f'fill="{INK}" fill-opacity="0.02"/>'
        )
    d.line(12, LANE_YS[k], W - 16, LANE_YS[k], RULE, 0.9)
d.line(12, LANES_BOT, W - 16, LANES_BOT, RULE, 0.9)
d.line(LABEL_W, HDR_Y, LABEL_W, LANES_BOT, RULE, 0.9)

# 2. 상단 단계 헤더
for x, w, label, is_focal in COLS:
    cx = x + w // 2
    if is_focal:
        d.tone(x + 6, HDR_Y + 2, w - 12, HDR_H - 4, ACC, r=6, op="18", sw=1.2)
        d.t(cx, HDR_Y + 23, label, 13, ACC, KR, "middle", 700)
    else:
        d.box(x + 6, HDR_Y + 2, w - 12, HDR_H - 4, PAPER2, RULE, 0.9, r=6)
        d.t(cx, HDR_Y + 23, label, 13, INK, KR, "middle", 600)

# 3. 좌측 레인 라벨
LANE_LABELS = [
    ("동기 · 외부", "Puma·HTTP", INFO),
    ("비동기 큐", "Redis·Sidekiq", ACC),
    ("내부 저장소", "PG·Gitaly", OK),
]
for k, (top_txt, sub_txt, col) in enumerate(LANE_LABELS):
    cx = (12 + LABEL_W) // 2
    my = MID_YS[k]
    d.t(cx, my - 4, top_txt, 13, col, KR, "middle", 700)
    d.t(cx, my + 16, sub_txt, 11.5, MUTED, MONO, "middle", 400)

# 4. 직각 화살표 (노드보다 먼저 그려 z-order 유지, 교차 0건)
# 1: Puma -> Redis 큐 적재 (INFO, 적재가 먼저)
d.arrow([(COL_CXS[0], NODE_YS[0] + NODE_H), (COL_CXS[0], MID_YS[1]), (COLS[1][0] - 2, MID_YS[1])], INFO, "info", 1.5)
d.t(COL_CXS[0] + 12, MID_YS[1] - 12, "1 잡 적재", 13, INFO, KR, "start", 600)

# 2: Puma -> 즉시 응답 (OK, 적재 뒤 본 요청·훅 호출에 응답)
d.arrow([(COLS[0][0] + COLS[0][1], MID_YS[0]), (COLS[1][0] - 2, MID_YS[0])], OK, "ok", 1.5)
d.t(326, MID_YS[0] - 12, "2", 12, OK, MONO, "middle", 700)

# 3: Redis 큐 -> Sidekiq 워커 (focal ACC)
d.arrow([(COLS[1][0] + COLS[1][1], MID_YS[1]), (COLS[2][0] - 2, MID_YS[1])], ACC, "acc", 1.6)
d.t(534, MID_YS[1] - 12, "3", 12, ACC, MONO, "middle", 700)

# 4a: Sidekiq 워커 -> PostgreSQL · Gitaly (OK)
d.arrow([(COL_CXS[2], NODE_YS[1] + NODE_H), (COL_CXS[2], NODE_YS[2] - 2)], OK, "ok", 1.5)
d.t(COL_CXS[2] + 12, LANE_YS[2] + 22, "4a 내부 반영", 13, OK, KR, "start", 600)

# 4b: Sidekiq 워커 -> 외부 메일 · Webhook (OK, 일반 이벤트 비동기 송신)
d.arrow([(COL_CXS[2], NODE_YS[1]), (COL_CXS[2], MID_YS[0]), (COLS[3][0] - 2, MID_YS[0])], OK, "ok", 1.5)
d.t(COL_CXS[2] + 12, MID_YS[0] - 12, "4b 이벤트 송신", 13, OK, KR, "start", 600)

# 4c: Puma -> 외부 메일 · Webhook (WARN 점선, UI 수동 테스트·재전송 동기 송신)
y_top_bus = LANE_YS[0] + 24
d.arrow(
    [(COL_CXS[0], NODE_YS[0]), (COL_CXS[0], y_top_bus), (COL_CXS[3], y_top_bus), (COL_CXS[3], NODE_YS[0] - 2)],
    WARN,
    "warn",
    1.4,
    dash="4 3",
)
d.t(534, y_top_bus - 8, "4c UI 수동 테스트 · 재전송 (Puma)", 13, WARN, KR, "middle", 600)

# 5: Sidekiq 워커 -> Retry · Dead 큐 (BAD 점선)
d.arrow([(COLS[2][0] + COLS[2][1], MID_YS[1]), (COLS[3][0] - 2, MID_YS[1])], BAD, "bad", 1.5, dash="4 3")
d.t(742, MID_YS[1] - 12, "5", 12, BAD, MONO, "middle", 700)


# 5. 노드 카드 (빈 셀 미렌더)
def draw_card(col_idx, row_idx, title, lines, col, tinted=False, focal=False):
    x, w, _, _ = COLS[col_idx]
    y = NODE_YS[row_idx]
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, NODE_H, ACC, r=6, op="18", sw=1.6)
    elif tinted:
        d.tone(x, y, w, NODE_H, col, r=6, op="12", sw=1.2)
    else:
        d.box(x, y, w, NODE_H, PAPER2, col, 1.0, r=6)
    is_ko_t = any("가" <= ch <= "힣" for ch in title)
    title_col = ACC if focal else (col if tinted else INK)
    d.t(cx, y + 22, title, 13, title_col, KR if is_ko_t else MONO, "middle", 700)
    s0, c0, m0 = lines[0]
    s1, c1, m1 = lines[1]
    d.t(cx, y + 44, s0, 11.5 if m0 else 13, c0, MONO if m0 else KR, "middle", 500)
    d.t(cx, y + 64, s1, 11.5 if m1 else 13, c1, MONO if m1 else KR, "middle", 400)


# Lane 0 (동기 · 외부)
draw_card(0, 0, "Puma (Rails)", [("웹 · /post_receive", INFO, False), ("적재 후 즉시 응답", MUTED, False)], INFO)
draw_card(1, 0, "즉시 응답 반환", [("HTTP 200 · 훅 응답", OK, False), ("외부 대기 없음", MUTED, False)], OK, tinted=True)
draw_card(3, 0, "외부 메일 · Webhook", [("SMTP · 외부 URL", OK, False), ("양쪽 노드 송신 허용", MUTED, False)], OK, tinted=True)

# Lane 1 (비동기 큐)
draw_card(1, 1, "Redis 큐", [("mailers · default", INFO, True), ("비동기 잡 대기", MUTED, False)], INFO, tinted=True)
draw_card(2, 1, "Sidekiq 워커", [("단일 기본 1프로세스", ACC, False), ("큐 소비 · 실행", MUTED, False)], ACC, focal=True)
draw_card(3, 1, "Retry · Dead 큐", [("기본 25 · 워커별 상이", BAD, False), ("허용 시 Dead 이동", MUTED, False)], BAD, tinted=True)

# Lane 2 (내부 저장소)
draw_card(2, 2, "PostgreSQL · Gitaly", [("MR · 브랜치 · CI 준비", OK, False), ("내부 상태 반영", MUTED, False)], OK, tinted=True)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("적재 · 큐", INFO),
        ("Sidekiq 소비 (핵심)", ACC),
        ("응답 · 반영 · 비동기 송신", OK),
        ("UI 동기 송신", WARN),
        ("재시도 · Dead", BAD),
    ],
)

out_path = ASSETS / "01-01.sidekiq-async-flow.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

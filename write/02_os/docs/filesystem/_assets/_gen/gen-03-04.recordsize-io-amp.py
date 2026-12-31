#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 2개 레인(recordsize=128K 불일치 경로 · recordsize=32K 일치 경로)과 4개 단계(01 쓰기 요청 · 02 읽기·병합 [focal] · 03 CoW 기록 · 04 사례 근삿값)를 파라메트릭 격자로 배치해 큰 파일 내 32 KiB 무작위 수정(혼합 읽기 75%, 4볼륨 그래프 근삿값)이 128 KiB 읽기-수정-쓰기(최악 4배 증폭, 쓰기 ~11·읽기 ~34 MB/s)로 번지는 경로와 오프셋 경계 정렬 시 32 KiB 단일 블록 기록(쓰기 ~23·읽기 ~70 MB/s)을 대조하는 데이터 흐름 도식.
"""OpenZFS recordsize 불일치의 쓰기 증폭(RMW) 대조 데이터 흐름 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class ZfsDataFlow13(D):
    """한글 13px 가독성과 파라메트릭 레인·단계 격자를 지키는 Data Flow 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def step_hdr(self, cx, y, num, label, focal=False):
        c = ACC if focal else INFO
        op = "24" if focal else "16"
        self.o.append(
            f'<rect x="{cx - 20}" y="{y}" width="40" height="20" rx="10" '
            f'fill="{c}{op}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(cx, y + 14, num, 11, c, MONO, "middle", 700)
        self.t(cx, y + 38, label, 13, ACC if focal else INK, KR, "middle", 700)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK if c == INFO else c
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라메트릭 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
LABEL_COL_W = 156
STEP_SLOT_W = 196
RIGHT_PAD = 28
N_STEPS = 4
N_LANES = 2

HEADER_Y = 96
HEADER_H = 52
LANE_H = 112
LEG_GAP = 24
LEG_H = 52

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 156 + 784 + 28 = 968
LANE_TOP_0 = HEADER_Y + HEADER_H                     # 148
LEG_Y = LANE_TOP_0 + N_LANES * LANE_H + LEG_GAP      # 148 + 224 + 24 = 396
H = LEG_Y + LEG_H                                    # 448
assert W <= 1000 and W % 4 == 0 and H % 4 == 0
assert H - (LEG_Y + 24) >= 16

NODE_W = 128  # 인접 화살표 66px, 1칸 건너뛰기 262px (66*4=264 > 262)
NODE_H = 68


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2


def node_x(j):
    return step_cx(j) - NODE_W // 2


def lane_y_top(k):
    return LANE_TOP_0 + k * LANE_H


def lane_y_mid(k):
    return lane_y_top(k) + LANE_H // 2


def node_y(k):
    return lane_y_top(k) + (LANE_H - NODE_H) // 2


d = ZfsDataFlow13(
    W,
    H,
    "DATA FLOW · 03-04 §1",
    "recordsize 불일치의 쓰기 증폭",
    "큰 파일 내부에 32 KiB 무작위 수정(혼합 읽기 75%, 4볼륨 사례 그래프 근삿값)이 들어올 때 recordsize=128K 경로(A1~A3)는 기존 128 KiB 블록을 읽어 체크섬 검증·병합 후 새 128 KiB를 CoW 기록해 최악 4배 증폭(쓰기 ~11 MB/s, 읽기 ~34 MB/s)이 발생하고, recordsize=32K 경로(B1~B2)는 오프셋 경계 정렬 시 선행 읽기 없이 32 KiB 단일 블록만 기록해 쓰기 ~23 MB/s, 읽기 ~70 MB/s를 유지하는 흐름을 대조한다.",
    lead="시작: 큰 파일 내 32 KiB 무작위 수정 — 혼합(읽기 75%) 4볼륨 사례 그래프 근삿값 기준",
)

# ── 1. 배경 레인 줄무늬·구분선 ──────────────────────────────────────────────
for k in range(N_LANES):
    yt = lane_y_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, yt, W - 16, yt, RULE, 0.8)
d.line(16, LANE_TOP_0 + N_LANES * LANE_H, W - 16, LANE_TOP_0 + N_LANES * LANE_H, RULE, 0.8)
d.line(LABEL_COL_W, LANE_TOP_0, LABEL_COL_W, LANE_TOP_0 + N_LANES * LANE_H, RULE, 0.8)

# 단계 헤더 (01 · 02 [focal] · 03 · 04)
steps = [
    ("01", "쓰기 요청", False),
    ("02", "읽기·병합", True),
    ("03", "CoW 기록", False),
    ("04", "사례 근삿값", False),
]
for j, (num, lab, focal) in enumerate(steps):
    d.step_hdr(step_cx(j), HEADER_Y, num, lab, focal=focal)

# 레인 라벨
lanes = [
    ("recordsize=128K", "불일치 경로", BAD),
    ("recordsize=32K", "일치 경로", OK),
]
for k, (l1, l2, col) in enumerate(lanes):
    ym = lane_y_mid(k)
    d.t(LABEL_COL_W // 2 + 8, ym - 4, l1, 12, col, MONO, "middle", 700)
    d.t(LABEL_COL_W // 2 + 8, ym + 16, l2, 13, MUTED, KR, "middle", 400)

# ── 2. 직각 화살표 (nodes 보다 먼저 그림) ──────────────────────────────────
# Lane 0 (A1 -> A2 -> A3)
ym0 = lane_y_mid(0)
d.arrow([(node_x(0) + NODE_W, ym0), (node_x(1) - 2, ym0)], ACC, m="acc", sw=1.6)
d.arrow([(node_x(1) + NODE_W, ym0), (node_x(2) - 2, ym0)], BAD, m="bad", sw=1.5)
d.arrow([(node_x(2) + NODE_W, ym0), (node_x(3) - 2, ym0)], BAD, m="bad", sw=1.5)

d.t((node_x(0) + NODE_W + node_x(1)) // 2, ym0 - 14, "A1", 12, ACC, MONO, "middle", 700)
d.t((node_x(1) + NODE_W + node_x(2)) // 2, ym0 - 14, "A2", 12, BAD, MONO, "middle", 700)
d.t((node_x(2) + NODE_W + node_x(3)) // 2, ym0 - 14, "A3", 12, BAD, MONO, "middle", 700)

# Lane 1 (B1: step 0 -> step 2 직접 통과, B2: step 2 -> step 3)
ym1 = lane_y_mid(1)
d.arrow([(node_x(0) + NODE_W, ym1), (node_x(2) - 2, ym1)], OK, m="ok", sw=1.6)
d.arrow([(node_x(2) + NODE_W, ym1), (node_x(3) - 2, ym1)], OK, m="ok", sw=1.5)

d.t(step_cx(1), ym1 - 14, "B1 경계 정렬 생략", 13, OK, KR, "middle", 600)
d.t((node_x(2) + NODE_W + node_x(3)) // 2, ym1 - 14, "B2", 12, OK, MONO, "middle", 700)

# ── 3. 노드 배치 (빈 셀은 미렌더) ───────────────────────────────────────────
# Lane 0: recordsize=128K (최악 4배 증폭)
d.node(node_x(0), node_y(0), NODE_W, NODE_H, "32 KiB 쓰기", "부분 갱신", c=INFO)
d.node(node_x(1), node_y(0), NODE_W, NODE_H, "128 KiB 읽기", "체크섬·병합", c=ACC, focal=True)
d.node(node_x(2), node_y(0), NODE_W, NODE_H, "128 KiB 기록", "최악 4배 증폭", c=BAD)
d.node(node_x(3), node_y(0), NODE_W, NODE_H, "쓰기 ~11 MB/s", "읽기 ~34 MB/s", c=BAD)

# Lane 1: recordsize=32K (증폭 없음, step 1 빈 셀)
d.node(node_x(0), node_y(1), NODE_W, NODE_H, "32 KiB 쓰기", "경계 정렬", c=INFO)
d.node(node_x(2), node_y(1), NODE_W, NODE_H, "32 KiB 기록", "단일 블록", c=OK)
d.node(node_x(3), node_y(1), NODE_W, NODE_H, "쓰기 ~23 MB/s", "읽기 ~70 MB/s", c=OK)

# ── 4. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("입력 요청", INFO),
        ("읽기·병합 증폭 (강조)", ACC),
        ("최악 4배 증폭", BAD),
        ("일치 경로 (증폭 없음)", OK),
    ],
)

out = d.save("03-04.recordsize-io-amp.svg")
print("saved:", out)

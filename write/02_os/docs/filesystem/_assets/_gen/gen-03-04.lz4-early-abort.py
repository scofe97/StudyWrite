#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 128 KiB(32×4 KiB 섹터) 논리 블록 쓰기에서 먼저 12.5% 절감과 섹터 배수 내림으로 출력 한도 112 KiB(28×4K)를 산출하고, LZ4 압축 중 매치가 없는 구간은 보폭을 늘려 지나가다가 출력 버퍼 한도(112 KiB) 단일 관문(focal)을 넘으면 즉시 실패 반환해 원본(32×4K)을 기록하며, 한도 내 완료 시 물리 섹터(4K) 올림·패딩으로 절감을 확인한 뒤 압축 블록을 기록하는 흐름도.
"""OpenZFS LZ4 조기 중단과 12.5% 출력 한도 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class ZfsFlowchart13(D):
    """한글 13px 가독성과 Flowchart 도형(Oval·Rect·Diamond)을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def oval(self, x, y, w, h, title, sub=None, c=INFO, tinted=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{PAPER}"/>')
        if tinted:
            self.tone(x, y, w, h, c, r=20, op="14", sw=1.2)
            tc = c
        else:
            self.box(x, y, w, h, PAPER2, c, 1.1, r=20)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, 13, tc, tf, "middle", 700)
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13, tc, tf, "middle", 700)

    def proc(self, x, y, w, h, title, sub=None, c=INFO):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, 13, INK, tf, "middle", 700)
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13, INK, tf, "middle", 700)

    def diamond(self, cx, cy, hw, hh, line1, line2=None, c=INFO, focal=False):
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        if focal:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
            self.o.append(f'<polygon points="{pts}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.6"/>')
            tc = ACC
        else:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.1"/>')
            tc = INK
        tf1 = KR if _has_kr(line1) else MONO
        if line2:
            tf2 = KR if _has_kr(line2) else MONO
            self.t(cx, cy - 3, line1, 13, tc, tf1, "middle", 700)
            self.t(cx, cy + 15, line2, 13 if tf2 == KR else 11, INK if focal else MUTED, tf2, "middle", 500)
        else:
            self.t(cx, cy + 5, line1, 13, tc, tf1, "middle", 700)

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


# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
W, H = 920, 748
assert W <= 1000 and W % 4 == 0 and H % 4 == 0

CX = 236
HW = 168
HH = 40
OUT_X = 548
OUT_W = 328
OUT_H = 56
ARR_MID = (CX + HW + OUT_X) // 2  # (404 + 548) // 2 = 476

START_Y = 104   # h=52 -> bot=156
P1_Y = 200      # h=52 -> bot=252 (gap=44, arrow=42)
P2_Y = 296      # h=52 -> bot=348 (gap=44, arrow=42)
D1_CY = 436     # top=396, bot=476 (gap=48, arrow=46)
P3_Y = 524      # h=52 -> bot=576 (gap=48, arrow=46)
END_Y = 620     # h=52 -> bot=672 (gap=44, arrow=42)
LEG_Y = 696     # gap=24 above legend, bottom room = 748 - 720 = 28px >= 16
assert H - (LEG_Y + 24) >= 16

d = ZfsFlowchart13(
    W,
    H,
    "FLOWCHART · 03-04 §2",
    "LZ4 출력 한도 검사와 조기 중단",
    "128 KiB(32×4 KiB) 논리 블록 쓰기에서 먼저 12.5% 절감과 섹터 배수 내림으로 출력 한도 112 KiB(28×4K)를 정한 뒤, LZ4 압축 중 매치가 없는 구간은 보폭을 늘려 건너뛰고 출력 버퍼 한도(112 KiB, 강조)를 넘으면 즉시 실패 반환해 원본(32×4K)을 기록하며, 한도 내 완료 시 4K 물리 섹터 올림과 절감 확인 후 압축 블록을 기록하는 흐름도.",
    lead="시작: 128 KiB(32×4 KiB) 블록 쓰기 — 출력이 112 KiB 한도를 넘으면 즉시 실패 반환해 원본을 씁니다",
)

# ── 1. 직각 화살표 (도형보다 먼저 그림; 최단 42px, 최장 142px → 42*4=168 > 142) ──
# Start -> P1 (156 -> 198, 42px)
d.arrow([(CX, START_Y + 52), (CX, P1_Y - 2)], INFO, m="info", sw=1.5)
d.t(CX + 16, START_Y + 52 + 24, "1 한도 계산", 13, INFO, KR, "start", 600)

# P1 -> P2 (252 -> 294, 42px)
d.arrow([(CX, P1_Y + 52), (CX, P2_Y - 2)], INFO, m="info", sw=1.5)
d.t(CX + 16, P1_Y + 52 + 24, "2 LZ4 압축", 13, INFO, KR, "start", 600)

# P2 -> D1 (348 -> 394, 46px)
d.arrow([(CX, P2_Y + 52), (CX, D1_CY - HH - 2)], ACC, m="acc", sw=1.6)
d.t(CX + 16, P2_Y + 52 + 26, "3 한도 판별", 13, ACC, KR, "start", 600)

# D1 right -> Abort Oval (404 -> 546, 142px)
d.arrow([(CX + HW, D1_CY), (OUT_X - 2, D1_CY)], WARN, m="warn", sw=1.5)
d.t(ARR_MID, D1_CY - 12, "3a 초과·실패", 13, WARN, KR, "middle", 600)

# D1 down -> P3 (476 -> 522, 46px)
d.arrow([(CX, D1_CY + HH), (CX, P3_Y - 2)], INFO, m="info", sw=1.5)
d.t(CX + 16, D1_CY + HH + 26, "3b 이하·성공", 13, INFO, KR, "start", 600)

# P3 -> End Oval (576 -> 618, 42px)
d.arrow([(CX, P3_Y + 52), (CX, END_Y - 2)], OK, m="ok", sw=1.6)
d.t(CX + 16, P3_Y + 52 + 24, "4 절감 기록", 13, OK, KR, "start", 600)

# ── 2. 도형 배치 ─────────────────────────────────────────────────────────────
d.oval(CX - 140, START_Y, 280, 52, "시작: 128 KiB 블록", "32×4 KiB 섹터", c=INFO)
d.proc(CX - 140, P1_Y, 280, 52, "출력 한도 산출", "112 KiB (28×4K)", c=INFO)
d.proc(CX - 140, P2_Y, 280, 52, "LZ4 압축 시도", "비매치 보폭 증가", c=INFO)

d.diamond(CX, D1_CY, HW, HH, "112 KiB 내 완료?", "출력 한도 단일 관문", c=ACC, focal=True)

d.oval(OUT_X, D1_CY - OUT_H // 2, OUT_W, OUT_H, "조기 중단·원본 기록", "32×4K · 실패 반환", c=WARN, tinted=True)
d.proc(CX - 140, P3_Y, 280, 52, "4K 물리 섹터 올림", "패딩 후 절감 확인", c=INFO)
d.oval(CX - 148, END_Y, 296, 52, "압축 블록 기록", "예 12×4K · 절감", c=OK, tinted=True)

# ── 3. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("입력·압축 처리", INFO),
        ("112 KiB 출력 한도 (강조)", ACC),
        ("한도 초과 조기 중단", WARN),
        ("압축 블록 기록", OK),
    ],
)

out = d.save("03-04.lz4-early-abort.svg")
print("saved:", out)

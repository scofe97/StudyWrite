#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt — 0~30초 시간축 위에서 상단 버그 커널(c9399f21 운영 실측: 타 요청 9건이 깨울 때마다 5*HZ 대기창이 리셋돼 9초 앱 타임아웃을 넘어 28.63초 정지)과 하단 수정 커널(151d95a1 계산상·실측 아님: 타 요청이 깨워도 최초 jiffies+5*HZ 고정 마감에 5초 대기 포기)을 대조하는 간트 타임라인 도식. focal 은 하단의 5초 대기 포기 막대 1곳.
"""커널 5*HZ 대기 리셋 버그(c9399f21) 대 고정 마감(151d95a1) 타임라인 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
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


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Gantt13(D):
    """한글 13px 가독성과 Gantt 시간축 규약을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def phase(self, x, y, w, h, label, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{INK}05" stroke="{INK}24" stroke-width="1"/>'
        )
        kr = _has_kr(label)
        self.t(x + 16, y + 24, label, 13 if kr else 12, c, KR if kr else MONO, "start", 700)

    def bar(self, x, y, w, h, c, label=None, focal=False, op="22", text_c=None):
        if focal:
            self.tone(x, y, w, h, ACC, r=4, op="24", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=4, op=op, sw=1.1)
            tc = text_c or INK
        if label:
            lf = KR if _has_kr(label) else MONO
            self.t(x + w // 2, y + h // 2 + 5, label, 13 if lf == KR else 12, tc, lf, "middle", 600)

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


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
# Timeline: x=200..920 (720px for 30s -> 24px per second)
W, H = 960, 612
X0 = 200
SCALE = 24  # px / sec
assert W % 4 == 0 and H % 4 == 0


def tx(sec):
    return int(round(X0 + sec * SCALE))


d = Gantt13(
    W,
    H,
    "GANTT · 02-02 §3",
    "5초 리셋 버그(c9399f21)와 고정 마감(151d95a1) 대조",
    "0~30초 시간축 위에서 상단 버그 커널(c9399f21, 운영 실측)은 타 요청 9건이 깨울 때마다 5*HZ 대기창이 리셋돼 9초 앱 타임아웃을 넘어 28.63초까지 정지하는 반면, 하단 수정 커널(151d95a1, 계산상·실측 아님)은 타 요청이 깨워도 최초 jiffies+5*HZ 고정 마감에 5초 대기 포기로 돌아가는 차이를 대조하는 간트 타임라인 도식.",
    lead="커널 대기 5초 · 앱 타임아웃 9초 (시작: 닫힘 상태에서 seqid=2를 받은 요청 B)",
)

# ── 1. 시간축 눈금과 세로 그리드 (0s..30s) ─────────────────────────────────
AXIS_Y = 112
GRID_BOT = 544
for sec in (0, 5, 10, 15, 20, 25, 30):
    x = tx(sec)
    d.t(x, AXIS_Y, f"{sec}s", 11, MUTED, MONO, "middle", 600)
    d.line(x, AXIS_Y + 8, x, GRID_BOT, f"{INK}14", 0.9)
d.line(16, AXIS_Y + 8, W - 20, AXIS_Y + 8, RULE, 0.9)

# ── 2. 상단·하단 Phase 구획 (폭 928 >= 760 -> shape_overlaps 안전) ─────────
# Phase A: 버그 커널 (y=132..324, h=192)
d.phase(16, 132, 928, 192, "A · c9399f21 실측", BAD)
# Phase B: 수정 커널 (y=344..544, h=200)
d.phase(16, 344, 928, 200, "B · 151d95a1 계산", OK)

# ── 3. 주요 마일스톤 수직선 ────────────────────────────────────────────────
X_5S = tx(5.0)     # 320
X_9S = tx(9.0)     # 416
X_286 = tx(28.63)  # 887

# 9s 앱 포기선 (상단 Phase A 관통)
d.line(X_9S, 140, X_9S, 324, BAD, 1.3, "4 3")
d.t(X_9S + 8, 156, "9s 앱 500", 13, BAD, KR, "start", 700)

# 28.6s 해제선 (Phase A)
d.line(X_286, 140, X_286, 324, WARN, 1.2, "4 3")
d.t(X_286 - 8, 156, "28.6s 해제", 13, WARN, KR, "end", 700)

# 5s 고정 마감선 (Phase B)
d.line(X_5S, 352, X_5S, 544, ACC, 1.4, "4 3")
d.t(X_5S + 10, 368, "5s 고정 마감", 13, ACC, KR, "start", 700)

# ── 4. 상단 Phase A 트랙 행 (y=172, 224, 276) ──────────────────────────────
d.t(188, 192, "요청 B open()", 13, INK, KR, "end", 600)
d.bar(X0, 174, X_286 - X0, 28, BAD, label="28.6s 정지", op="18", text_c=BAD)

d.t(188, 244, "5*HZ 리셋창", 13, WARN, KR, "end", 600)
reset_edges = [0.0, 1.7, 2.2, 5.1, 8.3, 11.9, 15.0, 18.7, 23.5, 28.63]
for idx in range(len(reset_edges) - 1):
    s0, s1 = reset_edges[idx], reset_edges[idx + 1]
    bx1, bx2 = tx(s0), tx(s1)
    is_last = idx == len(reset_edges) - 2
    col = OK if is_last else WARN
    lbl = "5.1s 무요청" if is_last else ("4.78s" if idx == 7 else None)
    d.bar(bx1 + 2, 226, max(8, bx2 - bx1 - 4), 28, col, label=lbl, op="18", text_c=col)

d.t(188, 296, "타 요청 (9건)", 13, INFO, KR, "end", 600)
wakeup_times = [1.7, 2.2, 5.1, 8.3, 11.9, 15.0, 15.2, 18.7, 23.5]
for wt in wakeup_times:
    wx = tx(wt)
    d.tone(wx - 2, 280, 4, 24, INFO, r=2, op="44", sw=1.1)
d.t(tx(24.3), 296, "간격 <5s 깨움", 13, INFO, KR, "start", 500)

# ── 5. 하단 Phase B 트랙 행 (y=384, 436, 488) ──────────────────────────────
# Row B1 (FOCAL ACC): 요청 B open() 고정 마감 0..5s
d.t(188, 404, "요청 B open()", 13, INK, KR, "end", 600)
d.bar(X0, 386, X_5S - X0, 28, ACC, label="5s 대기 포기", focal=True)
d.t(X_5S + 14, 404, "계산상(실측 아님)", 13, ACC, KR, "start", 600)

# Row B2: 타 요청이 깨워도 남은 시간만 대기
d.t(188, 456, "남은 시간 대기", 13, OK, KR, "end", 600)
for s0, s1 in [(0.0, 1.7), (1.7, 2.2), (2.2, 5.0)]:
    bx1, bx2 = tx(s0), tx(s1)
    d.bar(bx1 + 2, 438, max(8, bx2 - bx1 - 4), 28, OK, op="18")
d.t(X_5S + 14, 456, "리셋 없이 종료", 13, OK, KR, "start", 600)

# Row B3: 타 요청 깨움 눈금 (5s 구간 내 동일 시각 깨움)
d.t(188, 508, "타 요청 깨움", 13, INFO, KR, "end", 600)
for wt in (1.7, 2.2):
    wx = tx(wt)
    d.tone(wx - 2, 492, 4, 24, INFO, r=2, op="44", sw=1.1)
d.t(X_5S + 14, 508, "깨워도 마감 고정", 13, INFO, KR, "start", 500)

# ── 6. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 564
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("타 요청 깨움", INFO),
        ("5*HZ 리셋 구간", WARN),
        ("장시간 정지 · 500", BAD),
        ("5s 대기 포기 (강조)", ACC),
        ("정상 만료 구간", OK),
    ],
)

out = d.save("02-02.deadline-reset-timeline.svg")
print("saved:", out)

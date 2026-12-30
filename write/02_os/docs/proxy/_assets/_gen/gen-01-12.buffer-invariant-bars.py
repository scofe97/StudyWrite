#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-bar
"""Nginx proxy_buffer_size 32k 단독 상향 실패와 세트 상향 성공 비교 막대 차트.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 488
PLOT_X = 88
PLOT_R = 920
PLOT_W = PLOT_R - PLOT_X  # 832
PLOT_TOP = 112
PLOT_BOT = 368
PLOT_H = PLOT_BOT - PLOT_TOP  # 256
MAX_VAL = 256  # KiB (1 px == 1 KiB)
LEG_Y = 440
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def y_of(kib):
    return round(PLOT_BOT - (kib / MAX_VAL) * PLOT_H)


d = D(
    W,
    H,
    "PROXY · 01-12 · BUFFER INVARIANT",
    "32k 단독 상향 붕괴와 8×32k 세트 상향 비교",
    "기본 proxy_buffers 8×4k 의 한 장 제외 상한 28 KiB, proxy_buffer_size 32k 단독 상향 시 최소 하한 S(32 KiB)와 "
    "busy 기본값(64 KiB) 초과, 그리고 proxy_buffers 8×32k 세트 상향 시 busy(64 KiB)와 허용 상한(224 KiB)을 0~256 KiB 축에 비교한다.",
    lead="기본 8×4k 상한(28 KiB)은 S(32 KiB)와 busy 기본값(64 KiB)보다 낮아, 32k 만 넣으면 허용 구간이 붕괴합니다.",
)

# 1. Y축 눈금선 (0~256 KiB, 64 KiB 간격)
for tick in (0, 64, 128, 192, 256):
    y = y_of(tick)
    col = "rgba(245,245,243,0.25)" if tick == 0 else "rgba(245,245,243,0.08)"
    sw = 1.0 if tick == 0 else 0.8
    d.line(PLOT_X, y, PLOT_R, y, col, sw)
    d.t(PLOT_X - 10, y + 4, f"{tick} KiB", 11, MUTED, MONO, "end")

# Y축 선
d.line(PLOT_X, PLOT_TOP, PLOT_X, PLOT_BOT, "rgba(245,245,243,0.25)", 1.0)

# 2. 기본 허용 상한 28 KiB 기준 점선 (실패 3막대를 한눈에 가름, 라벨은 Y축 빈 공간에 배치)
y_ref = y_of(28)
d.line(PLOT_X, y_ref, PLOT_R, y_ref, WARN, 1.0, "4 3")
d.t(PLOT_X - 10, y_ref + 4, "28 KiB", 11, WARN, MONO, "end", 600)

# 3. 막대 5개 (pitch=160, bar_w=88 >= 50%, 단일 0~256 KiB 축)
bars = [
    ("기본 허용 상한", "7×4k", 28, WARN, False),
    ("최소 하한 S", "32k 단독", 32, BAD, False),
    ("busy 기본값", "2×S (단독)", 64, ACC, True),
    ("세트 busy 값", "8×32k 때", 64, INFO, False),
    ("세트 허용 상한", "7×32k", 224, OK, False),
]
PITCH = 160
BAR_W = 88
FIRST_CX = PLOT_X + 96

for idx, (label, sub, val, col, focal) in enumerate(bars):
    cx = FIRST_CX + idx * PITCH
    bx = cx - BAR_W // 2
    by = y_of(val)
    bh = PLOT_BOT - by
    # mask behind bar
    d.o.append(f'<rect x="{bx}" y="{by}" width="{BAR_W}" height="{bh}" fill="#0D1117"/>')
    op = "24" if focal else "1A"
    sw = 1.8 if focal else 1.2
    d.tone(bx, by, BAR_W, bh, col, r=2, op=op, sw=sw)
    # value label above bar
    val_y = by - 8
    d.t(cx, val_y, f"{val} KiB", 11, ACC if focal else col, MONO, "middle", 600)
    # x-axis labels
    d.t(cx, PLOT_BOT + 22, label, 13, INK if focal else MUTED, KR, "middle", 600)
    d.t(cx, PLOT_BOT + 42, sub, 13, MUTED, KR, "middle")

# 4. 그룹 구분선 (단독 실패 1~3 vs 세트 성공 4~5)
sep_x = FIRST_CX + 2 * PITCH + PITCH // 2
d.line(sep_x, PLOT_TOP + 8, sep_x, PLOT_BOT + 48, "rgba(191,192,192,0.22)", 1.0, "3 4")
d.t(FIRST_CX + PITCH, PLOT_TOP - 10, "실패: 8×4k + 32k 단독", 13, BAD, KR, "middle", 600)
d.t(FIRST_CX + 3.5 * PITCH, PLOT_TOP - 10, "성공: 8×32k 세트 상향", 13, OK, KR, "middle", 600)

# 5. 범례 (본문 5색 전부 선언)
d.legend(
    LEG_Y,
    [
        ("기본 상한", WARN),
        ("구간 붕괴", BAD),
        ("초과 기본(Focal)", ACC),
        ("세트 busy", INFO),
        ("세트 상한", OK),
    ],
)

out_path = ASSETS / "01-12.buffer-invariant-bars.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")

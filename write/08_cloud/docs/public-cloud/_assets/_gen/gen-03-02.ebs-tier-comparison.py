#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-bar
"""블록 크기(16K~1M)별 2 TiB 이상 st1 버스트 중(500 IOPS 상한) 대 gp3 기본(3,000 IOPS·125 MiB/s) 이론 처리량 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 540
PX0, PX1 = 84, 824   # plot width = 740
PY0, PY1 = 128, 428  # plot height = 300 -> 0..500 MiB/s (0.60 px / MiB/s)
VMAX = 500.0
SCALE = (PY1 - PY0) / VMAX  # 0.60 px / MiB/s
LEG_Y = 488
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def vy(v):
    return round(PY1 - v * SCALE)


d = D(
    W,
    H,
    "BAR · EBS ST1 VS GP3 THROUGHPUT",
    "블록 크기별 st1(2 TiB 이상) 대 gp3 기본 처리량",
    "2 TiB 이상 st1 볼륨이 버스트 중일 때(500 IOPS 상한) 무작위 블록 크기 16 KiB~1 MiB에 따른 "
    "이론 최대 처리량(7.8, 31.3, 62.5, 125, 250, 500 MiB/s)과 gp3 기본 사양(3,000 IOPS, 125 MiB/s)의 "
    "처리량(16 KiB에서 46.9 MiB/s, 64 KiB 이상 125 MiB/s)을 0 기준 선형 축에서 비교합니다.",
    lead="2 TiB 이상 · 버스트 중(500 IOPS) 기준 · gp3는 기본 3,000 IOPS·125 MiB/s(유료 최대 2,000 MiB/s)",
)

# 1. 수평 그리드선 (0..500 MiB/s) 및 축
for v in (0, 100, 200, 300, 400, 500):
    y = vy(v)
    if v == 0:
        d.line(PX0, y, PX1, y, MUTED, 1.1)
    elif v == 500:
        d.line(PX0, y, PX1, y, INFO, 0.9, "4 4")
    else:
        d.line(PX0, y, PX1, y, RULE, 0.8)
    d.t(PX0 - 12, y + 4, f"{v}", 11, MUTED, MONO, "end")

d.line(PX0, PY0, PX0, PY1, MUTED, 1.1)
d.t(PX0, PY0 - 16, "MiB/s", 11, MUTED, MONO, "start", 600)

# 전제 조건 표기 (축 상단 좌측 정렬, 16자 이내)
d.t(PX0 + 56, PY0 - 16, "2 TiB 이상·버스트 중", 13, INFO, KR, "start", 600)

# 기준선: gp3 기본 125 MiB/s, st1 캡 500 MiB/s
y_gp3_base = vy(125)
d.line(PX0, y_gp3_base, PX1, y_gp3_base, OK, 1.0, "4 4")
d.t(PX1 + 12, y_gp3_base + 5, "gp3 기본 125", 13, OK, KR, "start", 600)
d.t(PX1 + 12, vy(500) + 5, "st1 캡 500", 13, INFO, KR, "start", 600)

# 2. 묶음 막대 6쌍 (st1 500 IOPS vs gp3 기본 3,000 IOPS)
DATA = [
    ("16K", 7.8, 46.9, True),
    ("64K", 31.3, 125.0, False),
    ("128K", 62.5, 125.0, False),
    ("256K", 125.0, 125.0, False),
    ("512K", 250.0, 125.0, False),
    ("1M", 500.0, 125.0, False),
]
PITCH = 120
BAR_W = 40
GAP = 8
GROUP_W = BAR_W * 2 + GAP  # 88
START_X = PX0 + 20


def fmt_val(v):
    return f"{int(v)}" if v == int(v) else f"{v:.1f}"


for i, (cat, st1_v, gp3_v, focal) in enumerate(DATA):
    gx = START_X + i * PITCH
    cx = gx + GROUP_W // 2

    # Bar 1: st1 (16K만 ACC 강조, 나머지는 INFO)
    x1 = gx
    y1 = vy(st1_v)
    h1 = max(4, PY1 - y1)
    y1_draw = PY1 - h1
    c1 = ACC if focal else INFO
    d.o.append(f'<rect x="{x1}" y="{y1_draw}" width="{BAR_W}" height="{h1}" fill="{PAPER}"/>')
    d.tone(x1, y1_draw, BAR_W, h1, c1, r=3, op="26" if focal else "20", sw=1.5 if focal else 1.1)
    val_y1 = y1_draw - 6 if cat == "128K" else y1_draw - 8
    d.t(x1 + BAR_W // 2, val_y1, fmt_val(st1_v), 11, c1, MONO, "middle", 700 if focal else 600)

    # Bar 2: gp3 기본
    x2 = gx + BAR_W + GAP
    y2 = vy(gp3_v)
    h2 = PY1 - y2
    d.o.append(f'<rect x="{x2}" y="{y2}" width="{BAR_W}" height="{h2}" fill="{PAPER}"/>')
    d.tone(x2, y2, BAR_W, h2, OK, r=3, op="18", sw=1.1)
    d.t(x2 + BAR_W // 2, y2 - 8, fmt_val(gp3_v), 11, OK, MONO, "middle", 600)

    # X-axis category label
    d.t(cx, PY1 + 22, cat, 12, ACC if focal else INK, MONO, "middle", 700 if focal else 600)

# 16K st1 수식 주석 (300~400 그리드 사이 완전히 빈 공간: y=200..228)
CALL1_Y = 200  # 400선=188, 300선=248 사이
d.arrow([(START_X + 20, CALL1_Y + 28), (START_X + 20, PY1 - 24)], ACC, "acc", 1.2)
d.o.append(f'<rect x="{START_X - 8}" y="{CALL1_Y}" width="132" height="28" rx="4" fill="{PAPER}"/>')
d.tone(START_X - 8, CALL1_Y, 132, 28, ACC, r=4, op="16", sw=1.1)
d.t(START_X + 58, CALL1_Y + 18, "500×16K = 7.8", 11, ACC, MONO, "middle", 700)

# 16K gp3 46.9 막대에 3,000 IOPS 주석 (200~300 그리드 사이: y=264..292, x=156..268)
GP3_CX = START_X + BAR_W + GAP + BAR_W // 2  # 172
CALL2_Y = 264  # 300선=248, 200선=308 사이
d.arrow([(GP3_CX, CALL2_Y + 28), (GP3_CX, vy(46.9) - 24)], OK, "ok", 1.2)
d.o.append(f'<rect x="{GP3_CX - 16}" y="{CALL2_Y}" width="108" height="28" rx="4" fill="{PAPER}"/>')
d.tone(GP3_CX - 16, CALL2_Y, 108, 28, OK, r=4, op="16", sw=1.1)
d.t(GP3_CX + 38, CALL2_Y + 18, "3,000 IOPS", 11, OK, MONO, "middle", 700)

d.t((PX0 + PX1) // 2, PY1 + 46, "I/O 블록 크기 (무작위)", 13, MUTED, KR, "middle")

d.legend(
    LEG_Y,
    [
        ("st1 16K 급감", ACC),
        ("st1 500 IOPS", INFO),
        ("gp3 기본 3k IOPS", OK),
    ],
)

out = ASSETS / "03-02.ebs-tier-comparison.svg"
d.save(str(out))
print(f"wrote {out.name}")

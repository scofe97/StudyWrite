#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-line
"""0~180분 연속 부하에서 r7g.2xlarge 한도, st1 2 TiB×4 한도, 실제 도달 처리량 min() 시간축 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 540
PX0, PX1 = 88, 808   # plot width = 720 -> 180분 = 4 px/분
PY0, PY1 = 112, 432  # plot height = 320 -> 0..2,000 MiB/s (0.16 px / MiB/s)
VMAX = 2000.0
TMAX = 180.0
LEG_Y = 492
assert all(v % 4 == 0 for v in (W, H, PX0, PX1, PY0, PY1, LEG_Y))
assert H - (LEG_Y + 24) >= 16


def vx(mins):
    return round(PX0 + (mins / TMAX) * (PX1 - PX0))


def vy(mib):
    return round(PY1 - (mib / VMAX) * (PY1 - PY0))


d = D(
    W,
    H,
    "LINE · EC2 VS VOLUME TIMELINE",
    "r7g.2xlarge + st1 2 TiB×4 시간축 min() 병목",
    "0~180분 연속 부하에서 st1 2 TiB×4의 버스트 한도(2,000 MiB/s)와 합산 기준선(320 MiB/s), "
    "r7g.2xlarge의 EBS 대역폭(0~30분 1,192 MiB/s, 30분 이후 298 MiB/s), 그리고 두 한도의 최솟값인 "
    "실제 도달 처리량 min()을 한 축에 겹쳐 30분 단일 꺾임과 버킷 미고갈을 보입니다.",
    lead="0~180분 연속 부하 · 30분 뒤 EC2 기준선(298)이 볼륨 기준선(320)보다 낮아 두 번째 꺾임이 없습니다",
)

# 1. Y축 그리드선 (0..2,000 MiB/s, 500 간격) 및 축선
for v in (0, 500, 1000, 1500, 2000):
    y = vy(v)
    d.line(PX0, y, PX1, y, MUTED if v == 0 else RULE, 1.1 if v == 0 else 0.8)
    d.t(PX0 - 12, y + 4, f"{v:,}", 11, MUTED, MONO, "end")

d.line(PX0, PY0, PX0, PY1, MUTED, 1.1)
d.t(PX0, PY0 - 14, "MiB/s", 11, MUTED, MONO, "start", 600)

# X축 눈금 (0..180분, 30분 간격)
for m in (0, 30, 60, 90, 120, 150, 180):
    x = vx(m)
    if m == 30:
        d.line(x, PY0, x, PY1, ACC, 1.0, "3 4")
    elif m > 0:
        d.line(x, PY1, x, PY1 + 6, MUTED, 1.0)
    d.t(x, PY1 + 22, f"{m}분", 13, ACC if m == 30 else MUTED, KR, "middle", 700 if m == 30 else 400)

d.t((PX0 + PX1) // 2, PY1 + 46, "연속 부하 시간 (분)", 13, MUTED, KR, "middle")

# 2. 데이터 시리즈 (0 기준 선형 축, 모든 좌표 실측·공식값)
x0, x30, x180 = vx(0), vx(30), vx(180)
y_vol_burst = vy(2000)   # 112
y_vol_base = vy(320)     # 381
y_ec2_burst = vy(1192)   # 241
y_ec2_base = vy(298)     # 384

# Focal 영역 음영 (min() 아래)
d.o.append(
    f'<polygon points="{x0},{y_ec2_burst} {x30},{y_ec2_burst} {x30},{y_ec2_base} {x180},{y_ec2_base} '
    f'{x180},{PY1} {x0},{PY1}" fill="{ACC}" opacity="0.08"/>'
)

# Series 1: st1 2 TiB×4 버스트 한도 (2,000 MiB/s)
d.o.append(
    f'<polyline points="{x0},{y_vol_burst} {x180},{y_vol_burst}" '
    f'fill="none" stroke="{INFO}" stroke-width="1.6" stroke-dasharray="6 4"/>'
)

# Series 2: st1 8 TiB 합산 기준선 (320 MiB/s)
d.o.append(
    f'<polyline points="{x0},{y_vol_base} {x180},{y_vol_base}" '
    f'fill="none" stroke="{OK}" stroke-width="1.5" stroke-dasharray="4 4"/>'
)

# Series 3: r7g.2xlarge EC2 한도 (1,192 -> 298 MiB/s, min()과 겹치므로 반투명 넓은 띠로 동시 표기)
d.o.append(
    f'<polyline points="{x0},{y_ec2_burst} {x30},{y_ec2_burst} {x30},{y_ec2_base} {x180},{y_ec2_base}" '
    f'fill="none" stroke="{WARN}" stroke-width="6.0" opacity="0.48" stroke-linejoin="round"/>'
)

# Series 4 (Focal): 실제 도달 처리량 min(EC2, 볼륨)
d.o.append(
    f'<polyline points="{x0},{y_ec2_burst} {x30},{y_ec2_burst} {x30},{y_ec2_base} {x180},{y_ec2_base}" '
    f'fill="none" stroke="{ACC}" stroke-width="2.2" stroke-linejoin="round"/>'
)
for cx, cy in ((x0, y_ec2_burst), (x30, y_ec2_burst), (x30, y_ec2_base), (x180, y_ec2_base)):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{ACC}"/>')

# 3. 우측 끝단 시리즈 라벨 (여유 간격으로 겹침 0)
d.t(PX1 + 12, y_vol_burst + 5, "볼륨 캡 2,000", 13, INFO, KR, "start", 600)
d.t(PX1 + 12, y_vol_base - 14, "볼륨 기준 320", 13, OK, KR, "start", 600)
d.t(PX1 + 12, y_ec2_base + 14, "실제 min 298", 13, ACC, KR, "start", 700)
d.t(PX1 + 12, y_ec2_base + 34, "EC2 기준 298", 13, WARN, KR, "start", 600)

# 4. 핵심 구간 주석 2곳 (그리드선·시리즈선과 완전히 분리된 빈 공간)
# 주석 A: 0~30분 구간 위 (y=200..226, 1500선=192, 1192선=241 사이)
d.t((x0 + x30) // 2, y_ec2_burst - 16, "1,192 MiB/s", 11, ACC, MONO, "middle", 700)

# 주석 B: 30분 단일 꺾임 설명 (x=240..404, y=136..184 — 2000선=112, 1500선=192 사이)
BX1, BY1, BW1, BH1 = 240, 132, 168, 48
d.o.append(f'<rect x="{BX1}" y="{BY1}" width="{BW1}" height="{BH1}" rx="4" fill="{PAPER}"/>')
d.tone(BX1, BY1, BW1, BH1, ACC, r=4, op="14", sw=1.1)
d.t(BX1 + BW1 // 2, BY1 + 20, "30분 단일 꺾임", 13, ACC, KR, "middle", 700)
d.t(BX1 + BW1 // 2, BY1 + 38, "1,192→298 MiB/s", 11, INK, MONO, "middle", 600)
d.arrow([(BX1, BY1 + 24), (x30 + 6, BY1 + 24)], ACC, "acc", 1.2)

# 주석 C: 30~180분 미고갈 증명 (x=448..644, y=284..332 — 1000선=272, 500선=352 사이)
BX2, BY2, BW2, BH2 = 448, 284, 196, 48
d.o.append(f'<rect x="{BX2}" y="{BY2}" width="{BW2}" height="{BH2}" rx="4" fill="{PAPER}"/>')
d.tone(BX2, BY2, BW2, BH2, OK, r=4, op="14", sw=1.1)
d.t(BX2 + BW2 // 2, BY2 + 20, "298 < 320 · 미고갈", 13, OK, KR, "middle", 700)
d.t(BX2 + BW2 // 2, BY2 + 38, "버킷 +22 MiB/s 충전", 13, INK, KR, "middle", 600)
d.arrow([(BX2 + BW2 // 2, BY2 + BH2), (BX2 + BW2 // 2, y_vol_base - 8)], OK, "ok", 1.2)

d.legend(
    LEG_Y,
    [
        ("볼륨 캡 2,000", INFO),
        ("볼륨 기준 320", OK),
        ("EC2 한도", WARN),
        ("실제 min()", ACC),
    ],
)

out = ASSETS / "03-02.ec2-vs-volume-timeline.svg"
d.save(str(out))
print(f"wrote {out.name}")

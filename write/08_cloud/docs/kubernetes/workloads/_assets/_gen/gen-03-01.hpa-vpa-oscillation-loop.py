#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-loop — HPA(CPU Utilization)와 VPA(requests.cpu 자동 상향)가 동일 공유 허브(resources.requests.cpu)에 결합될 때 발생하는 5단계 순환. 총부하 800m 가 그대로여도 VPA 가 requests 를 올리고 내릴 때마다 replicas 가 4↔2 로 바뀜을 보이며, 상단 우측 탈출 조건(지표 축 분리)을 함께 둔다. 허브로 향하는 write-back 스포크는 실제로 requests 를 쓰는 VPA station 2곳에만 둔다(HPA 는 읽기만 한다). focal 은 VPA 분모 상향(station 3) 1곳.
"""HPA와 VPA 동일 CPU 지표 분모 간섭 순환 진동 루프.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import math
import pathlib
import sys

sys.dont_write_bytecode = True

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 요약·범례 한글을 13px 이상으로 유지한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


# ── Parametric Loop 좌표 공식 (5 stations + 1 hub, viewBox 920×692) ────────
W, H = 920, 692
CX, CY, R = 440, 368, 236
SW, SH = 188, 68
HW, HH = 168, 72
MARK = 1.2  # 화살촉 돌출 보정 (§2.2)
LEGEND_Y = 640  # 하단 여유 692 - (640 + 24) = 28px >= 16px

assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "LOOP · 03-01 §3",
    "HPA × VPA 동일 CPU 지표 분모 간섭 진동 루프",
    "HPA(CPU Utilization 목표 80%)가 읽는 resources.requests.cpu 를 VPA 가 바꿀 때의 5단계 순환 예시. 부하 400m/250m(160%)에서 HPA가 2→4로 확장하고(80%), VPA가 requests.cpu를 250m→500m로 올리면 40%가 되어 HPA가 4→2로 축소한다(400m/500m=80%). VPA 권고가 500m→250m로 내려가면 다시 160%가 되어 처음으로 돌아간다.",
    lead="InPlaceOrRecreate 여도 총부하 800m 그대로에서 replicas 가 4↔2 로 흔들립니다",
)

# (title, line1, line2, col, focal) — 시계 방향 5 스테이션 (top = -90deg)
STATIONS = [
    ("1 부하 집중", "2 Pod · 400m / 250m", "사용률 160% (목표 80%)", WARN, False),
    ("2 HPA 수평 확장", "replicas: 2 → 4", "200m / 250m = 80%", INFO, False),
    ("3 VPA 분모 상향", "requests.cpu 250m→500m", "사용률 40%로 급락", ACC, True),
    ("4 HPA 축소", "replicas: 4 → 2", "400m / 500m = 80%", BAD, False),
    ("5 VPA 분모 하향", "requests.cpu 500m→250m", "권고가 내려갈 때", MUTED, False),
]
N = len(STATIONS)


def r4(v):
    return int(round(v / 4.0)) * 4


theta = [math.radians(-90 + k * 360.0 / N) for k in range(N)]
P = [(CX + R * math.cos(t), CY + R * math.sin(t)) for t in theta]
BOX = [(r4(px - SW / 2), r4(py - SH / 2)) for px, py in P]


def circle_hits(bx, by):
    pts = []
    for xe in (bx, bx + SW):
        dx = xe - CX
        if abs(dx) <= R:
            s = math.sqrt(max(0.0, R * R - dx * dx))
            for y in (CY - s, CY + s):
                if by - 1e-6 <= y <= by + SH + 1e-6:
                    pts.append((xe, y))
    for ye in (by, by + SH):
        dy = ye - CY
        if abs(dy) <= R:
            s = math.sqrt(max(0.0, R * R - dy * dy))
            for x in (CX - s, CX + s):
                if bx - 1e-6 <= x <= bx + SW + 1e-6:
                    pts.append((x, ye))
    return pts


def ang(pt):
    return math.atan2(pt[1] - CY, pt[0] - CX)


def split_entry_exit(k):
    t = theta[k]
    ent = ext = None
    for pt in circle_hits(*BOX[k]):
        dl = (ang(pt) - t + math.pi) % (2 * math.pi) - math.pi
        if dl < 0 and (ent is None or dl > (ang(ent) - t + math.pi) % (2 * math.pi) - math.pi):
            ent = pt
        if dl > 0 and (ext is None or dl < (ang(ext) - t + math.pi) % (2 * math.pi) - math.pi):
            ext = pt
    return ent, ext


HITS = [split_entry_exit(k) for k in range(N)]

# ── 1) 시계 방향 원호 (Ring flow — A R R 0 0 1, 노드 뒤에 배치) ────────────
for k in range(N):
    j = (k + 1) % N
    qx, qy = HITS[k][1]
    ent = HITS[j][0]
    phi = ang(ent) - MARK / R
    ex, ey = CX + R * math.cos(phi), CY + R * math.sin(phi)
    is_focal_edge = (k == 2 or j == 2)
    c = ACC if j == 2 else (BAD if k == 2 else MUTED)
    mk = "acc" if j == 2 else ("bad" if k == 2 else "ar")
    sw = 1.6 if is_focal_edge else 1.3
    d.path(f"M {qx:.3f} {qy:.3f} A {R} {R} 0 0 1 {ex:.3f} {ey:.3f}", c, sw, m=mk)


# ── 2) 점선 write-back 스포크 (requests 를 쓰는 VPA station → 중앙 허브) ──
def box_dist(ux, uy, a, b):
    ds = []
    if abs(ux) > 1e-9:
        ds.append(a / abs(ux))
    if abs(uy) > 1e-9:
        ds.append(b / abs(uy))
    return min(ds)


for k in (2, 4):  # HPA station 은 허브를 읽기만 하므로 스포크가 없다
    ux, uy = math.cos(theta[k]), math.sin(theta[k])
    ds = box_dist(ux, uy, SW / 2, SH / 2)
    dh = box_dist(ux, uy, HW / 2, HH / 2)
    sx, sy = P[k][0] - ds * ux, P[k][1] - ds * uy
    hx, hy = CX + (dh + 6) * ux, CY + (dh + 6) * uy
    sc = ACC if k == 2 else SOFT
    sm = "acc" if k == 2 else "soft"
    d.arrow([(sx, sy), (hx, hy)], sc, sm, 1.3 if k == 2 else 1.1, "5 4")

# 스포크 라벨 1개만 강조(station 2 → hub: 분모 쓰기, PAPER 마스크 + 오프셋)
mx2 = (P[2][0] + CX) / 2 + 26
my2 = (P[2][1] + CY) / 2 - 4
d.o.append(f'<rect x="{mx2 - 28}" y="{my2 - 11}" width="56" height="16" rx="3" fill="{PAPER}"/>')
d.t(mx2, my2 + 1, "분모 쓰기", 12, ACC, KR, "middle", 600)


# ── 3) 스테이션 상자 (Z-order: 원호·스포크 위에 얹는다) ────────────────────
def est_width(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in txt)


for k, (title, l1, l2, col, focal) in enumerate(STATIONS):
    bx, by = BOX[k]
    bcx = bx + SW // 2
    d.o.append(f'<rect x="{bx}" y="{by}" width="{SW}" height="{SH}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(bx, by, SW, SH, ACC, r=6, op="18", sw=1.6)
    else:
        d.tone(bx, by, SW, SH, col, r=6, op="10", sw=1.1)

    d.t(bcx, by + 21, title, 13, ACC if focal else col, KR, "middle", 700)
    for li, line in enumerate((l1, l2)):
        is_kr = any("가" <= ch <= "힣" for ch in line)
        fsize = 12 if is_kr else 10.0
        fam = KR if is_kr else MONO
        assert est_width(line, fsize) <= SW - 6, f"overflow: {line} ({est_width(line, fsize):.1f} > {SW - 6})"
        d.t(bcx, by + 41 + li * 18, line, fsize, INK if li == 0 else MUTED, fam, "middle", 600 if li == 0 else 400)

# ── 4) 중앙 공유 허브 (유일한 고대비 INK 바탕 허브) ───────────────────────
HX, HY = CX - HW // 2, CY - HH // 2
d.box(HX, HY, HW, HH, INK, INK, 1.2, 8)
d.t(CX, CY - 13, "공유 분모 허브", 13, PAPER2, KR, "middle", 700)
d.t(CX, CY + 6, "resources.requests.cpu", 10.5, PAPER, MONO, "middle", 700)
d.t(CX, CY + 24, "HPA 읽기 · VPA 쓰기", 12, PAPER2, KR, "middle", 600)

# ── 5) 우상단 탈출 조건 카드 (축 분리 가이드, OK 톤) ──────────────────────
EX, EY, EW, EH = 696, 100, 208, 68
d.tone(EX, EY, EW, EH, OK, r=6, op="12", sw=1.2)
d.t(EX + EW // 2, EY + 21, "탈출: 지표 축 분리", 13, OK, KR, "middle", 700)
d.t(EX + EW // 2, EY + 41, "CPU HPA + VPA memory·Off", 11.5, INK, MONO, "middle", 600)
d.t(EX + EW // 2, EY + 59, "RPS HPA + VPA cpu", 11.5, MUTED, MONO, "middle", 500)

# ── 6) 범례 (하단 여유 28px >= 16px) ───────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("부하 급등", WARN),
        ("HPA 확장", INFO),
        ("VPA 분모 상향", ACC),
        ("HPA 축소", BAD),
        ("축 분리 탈출", OK),
    ],
)

out = d.save(str(ASSETS / "03-01.hpa-vpa-oscillation-loop.svg"))
print("saved:", out)

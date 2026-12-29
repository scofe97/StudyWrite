# 타입 스펙: type-radar — 6대 아키텍처 품질 속성(0~5 척도)을 정육각형 축으로 채점하고 3/5 개선 축(PF-1 focal·PF-2)을 대조한다.
# 사실 출처: portal-tunnel@129b6de5 (portal/discovery/controller.go:73, sdk/listener.go:36,581,
#   portal/discovery/relayset.go:301-308, portal/server.go:37,44-45,889-926,1000-1007,
#   portal/lease.go:49,199-200,271-304,337, portal/keyless/bindings.go:14, portal/proxy.go:100-132,
#   portal/transport/reverse_pool.go:13-15,186-213, portal/transport/stream_mux.go:290-294,
#   agent/dashboard.go:1, e2e/harness_test.go:29-35, e2e/ingress_test.go:40,64,75, e2e/quic_auth_test.go:81,144)
import math
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, KR, MONO

W, H = 920, 540
d = D(
    W,
    H,
    "PORTAL-TUNNEL · 129B6DE5 QUALITY RADAR",
    "portal-tunnel 6속성 품질 평가",
    "가용성·성능·확장성·변경용이성·유지보수성·테스트용이성 6대 아키텍처 품질 속성의 0~5 실측 평가 레이더",
    lead="전송·신원 불변식은 4점으로 견고하나 선형 Lookup(PF-1)과 단일 메모리(PF-2)가 3점에 머뭅니다",
)

# 6대 속성 정의 (시계방향: 상단 -90도 시작, 60도 간격)
# (속성명, 점수, 상태색, focal 여부, 우측 카드 근거 라벨, 축 라벨 정렬)
AXES = [
    ("가용성", 4, INFO, False, "다중 릴레이 · MITM 프로브", "middle"),
    ("성능", 3, ACC, True, "Lookup 2회 선형 탐색 (PF-1)", "start"),
    ("확장성", 3, WARN, False, "단일 메모리 · 상수 예산 (PF-2)", "start"),
    ("변경용이성", 4, INFO, False, "단일 소유권 · 대형 파일 (ST-1)", "middle"),
    ("유지보수성", 4, INFO, False, "불변식 주석 · SNI 경고 (TR-5)", "end"),
    ("테스트용이성", 4, INFO, False, "23/24 통과 · 127.0.0.2 (E2E-1)", "end"),
]

CX, CY, R = 252, 280, 136
N = len(AXES)
SCALE = 5.0


def vertex(idx, frac):
    angle = -math.pi / 2.0 + (2.0 * math.pi * idx) / N
    return round(CX + frac * R * math.cos(angle)), round(CY + frac * R * math.sin(angle))


# 1. 동심 정육각형 격자 (1..5)
for lvl in range(1, 6):
    frac = lvl / SCALE
    pts = " ".join(f"{x},{y}" for x, y in (vertex(i, frac) for i in range(N)))
    stroke = "rgba(191,192,192,0.34)" if lvl == 5 else RULE
    sw = "1.0" if lvl == 5 else "0.7"
    d.o.append(f'<polygon points="{pts}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>')

# 2. 중심에서 외곽 꼭짓점으로 이어지는 6개 축선 (화살표 없음)
for i in range(N):
    ox, oy = vertex(i, 1.0)
    d.line(CX, CY, ox, oy, c=RULE, sw=0.8)

# 3. 축 이름 (외곽선 바깥 16~24px)
for i, (name, score, color, is_focal, _, anchor) in enumerate(AXES):
    angle = -math.pi / 2.0 + (2.0 * math.pi * i) / N
    if i == 0:
        lx, ly = CX, CY - R - 20
    elif i == 3:
        lx, ly = CX, CY + R + 24
    else:
        ox, oy = vertex(i, 1.0)
        lx = ox + (16 if anchor == "start" else -16)
        ly = oy + 4
    fill_c = ACC if is_focal else (WARN if score <= 3 else INK)
    weight = 600 if score <= 3 else 500
    d.t(lx, ly, name, 12, fill_c, fam=KR, anchor=anchor, weight=weight)

# 4. 상단 축 눈금 숫자 (1..5)
for lvl in range(1, 6):
    ty = round(CY - (lvl / SCALE) * R) + 3
    d.t(CX - 10, ty, str(lvl), 10, MUTED, fam=MONO, anchor="end")

# 5. 실측 점수 다각형 (129b6de5)
poly_pts = [vertex(i, score / SCALE) for i, (_, score, _, _, _, _) in enumerate(AXES)]
pts_str = " ".join(f"{x},{y}" for x, y in poly_pts)
d.o.append(f'<polygon points="{pts_str}" fill="{INFO}28" stroke="{INFO}" stroke-width="1.8"/>')

# 6. 꼭짓점 마커 (focal PF-1은 이중 링 강조)
for (px, py), (_, score, color, is_focal, _, _) in zip(poly_pts, AXES):
    if is_focal:
        d.o.append(f'<circle cx="{px}" cy="{py}" r="9" fill="none" stroke="{ACC}" stroke-width="1.2" opacity="0.75"/>')
        d.o.append(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{ACC}"/>')
    else:
        d.o.append(f'<circle cx="{px}" cy="{py}" r="4" fill="{color}"/>')

# 7. 우측 6속성 점수·근거 카드 열
PX, PW = 468, 428
CARD_H, PITCH, Y0 = 48, 56, 116
d.t(PX, 104, "129b6de5 6속성 실측 근거", 12, MUTED, fam=KR, anchor="start", weight=600)

for i, (name, score, color, is_focal, evidence, _) in enumerate(AXES):
    cy = Y0 + i * PITCH
    if is_focal:
        d.tone(PX, cy, PW, CARD_H, ACC, r=6, op="18", sw=1.4)
    elif score <= 3:
        d.tone(PX, cy, PW, CARD_H, WARN, r=6, op="12", sw=1.0)
    else:
        d.box(PX, cy, PW, CARD_H, fill=PAPER2, stroke=RULE, sw=0.9, r=6)

    d.t(PX + 16, cy + 29, name, 13, INK, fam=KR, anchor="start", weight=600)
    d.t(PX + 116, cy + 29, f"{score}/5", 13, color, fam=MONO, anchor="start", weight=600)
    d.t(PX + 160, cy + 29, evidence, 12, INK if is_focal else MUTED, fam=KR, anchor="start", weight=500 if is_focal else 400)

# 8. 범례
d.legend(
    484,
    [
        ("우수 영역 (4/5)", INFO),
        ("개선 검토 (3/5)", WARN),
        ("핵심 병목 · Focal (PF-1)", ACC),
    ],
)

out = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "05-01.quality-radar.svg"))
d.save(out)
print(f"saved: {out}")

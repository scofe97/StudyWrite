#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: AWS IAM User Guide (Policy evaluation logic — single account & cross-account), AWS Organizations (SCPs & RCPs)
# 타입 스펙: type-flowchart
"""AWS IAM 단일 계정 요청 평가 순서(Explicit Deny → RCP·SCP → Resource Policy → Identity → Boundary → Session)와 크로스 계정 양쪽 Allow 조건."""
import importlib.util
import pathlib
import sys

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

W, H = 920, 836
LEG_Y = 788
assert W % 4 == 0 and H % 4 == 0 and LEG_Y % 4 == 0
assert H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def diamond(d, cx, cy, hw, hh, fill=PAPER2, stroke=RULE, sw=1.1):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def oval(d, cx, cy, w, h, fill, stroke, sw=1.2):
    r = h // 2
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{cy - h // 2}" width="{w}" height="{h}" '
        f'rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def dot(d, cx, cy, c):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{c}"/>')


d = D(
    W,
    H,
    "AWS IAM · POLICY EVALUATION FLOWCHART",
    "AWS IAM 요청 평가 순서와 크로스 계정 조건",
    "단일 계정 API 요청은 기본 거부(Implicit Deny)에서 시작해 1 Explicit Deny, 2 Organizations RCP·SCP 통과, "
    "3 Resource Policy, 4 Identity Policy, 5 Permissions Boundary 통과, 6 Session Policy 통과 순으로 평가된다. "
    "2·5·6단계는 해당 정책이 없으면 통과한다. 단일 계정에서 Resource Policy가 세션이나 사용자를 직접 허용하면 바로 Allow로 단축되며, "
    "역할 ARN 허용은 별도 분기로 5단계 Boundary와 6단계 Session Policy를 추가로 통과한다. "
    "신뢰 정책이나 KMS 키 정책에 Allow가 없으면 Implicit Deny로 거부된다. "
    "크로스 계정 요청은 호출 계정(Account A)과 대상 계정(Account B) 양쪽 모두 Allow여야 최종 허용된다.",
    lead="Explicit Deny가 최우선이며 2·5·6단계는 정책이 없으면 통과합니다. 크로스 계정은 양쪽 모두 Allow여야 합니다",
)

# ── 좌표 상수 (전부 4의 배수, 마름모 기울기 28/112 = 1/4 정확) ──────────────
CX = 300       # 주 판정 축 중심
HW, HH = 112, 28  # 마름모 반폭·반높이 (x=188..412, h=56)
STRIDE = 92    # 단계 수직 간격 (수직 화살표 36px)
Y0 = 204       # 1단계 마름모 중심 y
YS = [Y0 + i * STRIDE for i in range(6)]  # 204, 296, 388, 480, 572, 664
BUS_X = 520    # 오른쪽 Implicit Deny 수집 수직선 (412..520 = 108px 여유)
DENY_CX = 640  # 오른쪽 Explicit/Implicit Deny 타원 중심 (w=168 → x=556..724)
ALLOW_CY = 744 # 하단 Allow 타원 중심 (h=32 → y=728..760)
RAIL_OUT = 36  # 단일 계정 세션·유저 직접 Allow 우회선
RAIL_IN = 128  # 단일 계정 역할 ARN 허용 → Boundary 합류선

# ── 1. 구획 (단일 계정 + 크로스 계정, 먼저 그려 z-order 확보) ─────────────────
d.zone(16, 88, 528, 684, "단일 계정 (1~6단계)", size=12, c=MUTED)
ZX, ZY, ZW, ZH = 576, 496, 328, 276
d.zone(ZX, ZY, ZW, ZH, "크로스 계정 (A → B)", size=12, c=MUTED)

# ── 2. 직각 연결선 (노드보다 먼저 그림) ──────────────────────────────────────
# 시작 → 1단계 (36px)
d.arrow([(CX, 140), (CX, YS[0] - HH)], INFO, "info", 1.4)

# 수직 주 경로 (1→2→3→4→5→6→Allow, 각 36px)
for i in range(5):
    y1 = YS[i] + HH
    y2 = YS[i + 1] - HH
    col = WARN if i in (1, 3, 4) else INFO
    mk = "warn" if col == WARN else "info"
    d.arrow([(CX, y1), (CX, y2)], col, mk, 1.4)
d.arrow([(CX, YS[5] + HH), (CX, ALLOW_CY - 16)], OK, "ok", 1.5)

# 1단계 → Explicit Deny (오른쪽 직선 144px, 수직 36px 의 정확히 4배)
d.arrow([(CX + HW, YS[0]), (DENY_CX - 84, YS[0])], BAD, "bad", 1.5)

# Implicit Deny 수집선 (2, 3 신뢰·키 정책, 4, 5, 6 → BUS_X → Implicit Deny)
IMP_CY = 436
d.path(f"M {CX + HW} {YS[1]} L {BUS_X} {YS[1]} L {BUS_X} {YS[5]} L {CX + HW} {YS[5]}", BAD, 1.3)
d.path(f"M {CX + HW} {YS[2]} L {BUS_X} {YS[2]}", BAD, 1.3)
d.path(f"M {CX + HW} {YS[3]} L {BUS_X} {YS[3]}", BAD, 1.3)
d.path(f"M {CX + HW} {YS[4]} L {BUS_X} {YS[4]}", BAD, 1.3)
d.arrow([(BUS_X, IMP_CY), (DENY_CX - 84, IMP_CY)], BAD, "bad", 1.5)

# 3단계 왼쪽 분기: 마름모에서 두 출발점을 분리 (초록 Allow 선과 앞 구간 비공유)
#   - 세션·유저 직접 허용: 왼쪽 꼭짓점 (188, 388) → Allow 직행 (RAIL_OUT)
#   - 역할 ARN 허용: 좌하단 변 (252, 404) → 5단계 Boundary 합류 (RAIL_IN)
d.arrow([(CX - HW, YS[2]), (RAIL_OUT, YS[2]), (RAIL_OUT, ALLOW_CY), (CX - 72, ALLOW_CY)], OK, "ok", 1.5)
d.arrow([(CX - HW + 64, YS[2] + 16), (RAIL_IN, YS[2] + 16), (RAIL_IN, YS[4]), (CX - HW, YS[4])], WARN, "warn", 1.4, dash="5 3")

# 크로스 계정 내부 연결선 (A, B → AND 게이트 → Allow, 각 36px)
AX, BX = 664, 816
d.arrow([(AX, 588), (AX, 624)], INFO, "info", 1.4)
d.arrow([(BX, 588), (BX, 624)], INFO, "info", 1.4)
d.arrow([(740, 664), (740, 700)], OK, "ok", 1.4)

# ── 3. 노드 (타원·마름모·상자) ───────────────────────────────────────────────
# 시작 타원 (단일 계정 명시)
oval(d, CX, 124, 212, 32, f"{INFO}16", INFO, 1.2)
d.t(CX, 129, "시작: 단일 계정 API 요청", 12, INK, KR, "middle", 600)

# 6단계 판정 마름모 (3단계 Resource Policy 가 유일한 Focal ACC)
steps = [
    ("1 Explicit Deny?", PAPER2, BAD, 1.2, INK),
    ("2 RCP·SCP 통과?", PAPER2, WARN, 1.2, INK),
    ("3 Resource Policy", f"{ACC}18", ACC, 1.6, ACC),
    ("4 Identity Policy?", PAPER2, INFO, 1.2, INK),
    ("5 Boundary 통과?", PAPER2, WARN, 1.2, INK),
    ("6 Session 통과?", PAPER2, WARN, 1.2, INK),
]
for i, (label, fill, stroke, sw, tcol) in enumerate(steps):
    diamond(d, CX, YS[i], HW, HH, fill, stroke, sw)
    fam = KR if has_kr(label) else MONO
    d.t(CX, YS[i] + 4, label, 12, tcol, fam, "middle", 600)

# 오른쪽 종료 타원 2개
oval(d, DENY_CX, YS[0], 168, 36, f"{BAD}1A", BAD, 1.3)
d.t(DENY_CX, YS[0] + 4, "Explicit Deny", 12, BAD, MONO, "middle", 600)

oval(d, DENY_CX, IMP_CY, 168, 36, f"{BAD}1A", BAD, 1.3)
d.t(DENY_CX, IMP_CY + 4, "Implicit Deny", 12, BAD, MONO, "middle", 600)

# 하단 Allow 타원
oval(d, CX, ALLOW_CY, 144, 32, f"{OK}1A", OK, 1.4)
d.t(CX, ALLOW_CY + 4, "Allow", 13, OK, MONO, "middle", 700)

# 합류 점 (r=4, flowchart merge dot — 오른쪽 BUS_X 합류만 유지)
dot(d, BUS_X, YS[2], BAD)
dot(d, BUS_X, YS[3], BAD)
dot(d, BUS_X, YS[4], BAD)
dot(d, BUS_X, IMP_CY, BAD)

# 크로스 계정 패널 노드
d.box(592, 524, 144, 64, PAPER2, INFO, 1.1, 6)
d.t(AX, 544, "계정 A", 12, INK, KR, "middle", 600)
d.t(AX, 562, "SCP·Identity", 11, INFO, MONO, "middle")
d.t(AX, 578, "Boundary·Session", 10, MUTED, MONO, "middle")

d.box(748, 524, 136, 64, PAPER2, INFO, 1.1, 6)
d.t(BX, 544, "계정 B", 12, INK, KR, "middle", 600)
d.t(BX, 562, "RCP·Resource", 11, INFO, MONO, "middle")
d.t(BX, 578, "Trust 포함", 12, MUTED, KR, "middle")

d.tone(600, 624, 280, 40, OK, r=6, op="14", sw=1.2)
d.t(740, 649, "A Allow AND B Allow", 12, OK, MONO, "middle", 600)

oval(d, 740, 718, 144, 36, f"{OK}1A", OK, 1.3)
d.t(740, 723, "Allow", 13, OK, MONO, "middle", 700)

# ── 4. 분기 라벨 (선에 닿지 않게 여백 확보) ──────────────────────────────────
# 수직선 오른쪽 라벨 (start 정렬)
v_labels = [
    (0, "No", MUTED, MONO),
    (1, "Yes·없음", OK, KR),
    (2, "위임·없음", MUTED, KR),
    (3, "Yes", OK, MONO),
    (4, "Yes·없음", OK, KR),
    (5, "Yes·없음", OK, KR),
]
for idx, txt, col, fam in v_labels:
    y_mid = (YS[idx] + HH + (YS[idx + 1] - HH if idx < 5 else ALLOW_CY - 16)) // 2 + 4
    sz = 12 if fam == KR else 11
    d.t(CX + 12, y_mid, txt, sz, col, fam, "start", 600)

# 오른쪽 분기 라벨 (가로선 위로 띄움)
d.t(484, YS[0] - 10, "Yes", 11, BAD, MONO, "middle", 600)
d.t(466, YS[1] - 10, "No", 11, BAD, MONO, "middle", 600)
d.t(466, YS[2] - 26, "신뢰·키 정책", 12, BAD, KR, "middle", 600)
d.t(466, YS[2] - 10, "Allow 없음", 12, BAD, KR, "middle", 600)
d.t(466, YS[3] - 10, "No", 11, BAD, MONO, "middle", 600)
d.t(466, YS[4] - 10, "No", 11, BAD, MONO, "middle", 600)
d.t(466, YS[5] - 10, "No", 11, BAD, MONO, "middle", 600)

# 왼쪽 단축 분기 라벨 (레일 사이 여백)
d.t(RAIL_OUT + 8, 528, "세션·유저", 12, OK, KR, "start", 600)
d.t(RAIL_OUT + 8, 546, "직접 Allow", 12, OK, KR, "start", 600)
d.t(RAIL_IN + 8, 472, "역할", 12, WARN, KR, "start", 600)
d.t(RAIL_IN + 8, 488, "ARN", 11, WARN, MONO, "start", 600)

# ── 5. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("핵심 분기", ACC),
        ("허용(Allow)", OK),
        ("가드레일·제한", WARN),
        ("거부(Deny)", BAD),
        ("요청·일반 판정", INFO),
    ],
)

out = ASSETS / "01-01.policy-evaluation.svg"
d.save(str(out))
print(f"wrote {out.name}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture-delta — 이전(부팅 시 중앙 rsync 서버에서 앱·라이브러리·설정을 풀링해 SPOF·심볼릭 링크 껍데기·설정 드리프트·롤백 불가가 누적되는 구조)에서 이후(Build-time Packer 불변 AMI + Runtime CodeDeploy 훅과 SSM Parameter Store allowlist 주입으로 경계를 분리하고 실패 시 자동 롤백하는 구조)로의 변화를 Before · Changes · After 3패널로 동기화 대조한다. focal 은 Build-time 공통 기준을 고정하는 Packer AMI. (dd-overflow-check 준수를 위해 SVG transform 대신 전역 좌표 직접 산출)
"""04-01 부팅 시 중앙 rsync 풀링에서 Packer 불변 이미지·CodeDeploy 런타임 주입 분리.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
본문 근거: 04-01.Packer 불변 이미지·CodeDeploy 런타임 주입.md §1.
"""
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

W, H = 920, 560
LEG_Y = 516
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 3패널 좌표 (좌 288 · 중 256 · 우 312 · 간격 16 · 좌우 여백 16)
LX, LW = 16, 288
MX, MW = 320, 256
RX, RW = 592, 312
assert RX + RW + 16 == W

# 동기화된 수직 대역 (Before · Changes · After 동일 Y, 4의 배수)
HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 356
Y1, H1 = 156, 64   # Tier 1: 원천·아티팩트
Y2, H2 = 280, 68   # Tier 2: EC2 기동·배포
Y3, H3 = 408, 64   # Tier 3: 런타임 결과


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, round(w, 1), limit)


d = D(
    W,
    H,
    "ARCHITECTURE DELTA · 04-01",
    "부팅 rsync 풀링에서 불변 이미지·런타임 주입 분리",
    "이전 구조는 새 EC2 부팅마다 중앙 rsync 서버 1대에서 앱과 설정을 당겨 와 단일 장애점, 껍데기 symlink, php.ini 드리프트, 롤백 불가와 하드코딩 세션 200초 타임아웃을 유발했다. 이후 구조는 Packer AMI 에 OS·PHP·공통 구성을 굽고 CodeDeploy 훅이 SSM Parameter Store allowlist 27종을 렌더링해 0.04초 정상 응답과 실패 시 자동 롤백을 확보한다.",
    lead="부팅 시 중앙 rsync 풀링을 Build-time Packer AMI 와 Runtime CodeDeploy allowlist 주입으로 분리합니다",
)

# ── 상단 3패널 헤더 ────────────────────────────────────────────────────────
for px, pw, title, col in (
    (LX, LW, "BEFORE", BAD),
    (MX, MW, "CHANGES", INK),
    (RX, RW, "AFTER", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2)
    fit(title, 13, pw - 16)
    d.t(px + pw // 2, HDR_Y + 23, title, 13, col, MONO, "middle", 700)

# 3패널 외곽 프레임
for px, pw in ((LX, LW), (MX, MW), (RX, RW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# ── 화살표 (nodes 보다 먼저 그림, 직각만 사용) ─────────────────────────────
BCX = LX + LW // 2          # 160
BW = LW - 24                # 264

d.arrow([(BCX, Y1 + H1), (BCX, Y2 - 2)], BAD, m="bad", sw=1.5, dash="5 4")
d.arrow([(BCX, Y2 + H2), (BCX, Y3 - 2)], BAD, m="bad", sw=1.5, dash="5 4")

d.t(BCX + 10, Y1 + H1 + 34, "A1 부팅 동기화", 12, BAD, KR, "start", 600)
d.t(BCX + 10, Y2 + H2 + 34, "A2 롤백 불가", 12, BAD, KR, "start", 600)

HALF_W = 136
AX_L = RX + 12              # 604
AX_R = RX + 164             # 756
ACX_L = AX_L + HALF_W // 2  # 672
ACX_R = AX_R + HALF_W // 2  # 824
ACX_M = RX + RW // 2        # 748
AFW = RW - 24               # 288

d.arrow([(ACX_L, Y1 + H1), (ACX_L, Y2 - 2)], ACC, m="acc", sw=1.6)
d.arrow([(ACX_R, Y1 + H1), (ACX_R, Y2 - 2)], INFO, m="info", sw=1.5)
d.arrow([(ACX_M, Y2 + H2), (ACX_M, Y3 - 2)], OK, m="ok", sw=1.6)

d.t(ACX_L - 10, Y1 + H1 + 34, "B1 기동", 12, ACC, KR, "end", 600)
d.t(ACX_R + 10, Y1 + H1 + 34, "B2 주입", 12, INFO, KR, "start", 600)
d.t(ACX_M + 10, Y2 + H2 + 34, "B3 검증", 12, OK, KR, "start", 600)

# ── BEFORE 패널 노드 ──────────────────────────────────────────────────────
# Tier 1: - rsync 서버 (REMOVED: 점선 테두리 + 마이너스 표지)
d.o.append(
    f'<rect x="{LX + 12}" y="{Y1}" width="{BW}" height="{H1}" rx="6" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3" stroke-dasharray="5 4"/>'
)
d.t(BCX, Y1 + 26, "− rsync 서버", 13, BAD, KR, "middle", 700)
d.t(BCX, Y1 + 48, "단일 장애점", 12, MUTED, KR, "middle")

# Tier 2: EC2 부팅
d.box(LX + 12, Y2, BW, H2, PAPER2, BAD, 1.1, 6)
d.t(BCX, Y2 + 28, "EC2 부팅", 13, INK, KR, "middle", 600)
d.t(BCX, Y2 + 50, "symlink·php.ini", 12, MUTED, MONO, "middle")

# Tier 3: 하드코딩 세션 타임아웃
d.tone(LX + 12, Y3, BW, H3, BAD, r=6, op="12", sw=1.1)
d.t(BCX, Y3 + 26, "하드코딩 세션", 13, BAD, KR, "middle", 600)
d.t(BCX, Y3 + 48, "200s 타임아웃", 12, INK, KR, "middle")

# ── AFTER 패널 노드 ───────────────────────────────────────────────────────
# Tier 1 좌: + Packer AMI (Focal 1곳: ACC)
d.o.append(
    f'<rect x="{AX_L}" y="{Y1}" width="{HALF_W}" height="{H1}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
fit("+ Packer AMI", 12, HALF_W - 12)
d.t(ACX_L, Y1 + 26, "+ Packer AMI", 12, ACC, MONO, "middle", 700)
d.t(ACX_L, Y1 + 48, "OS·PHP 고정", 12, INK, KR, "middle")

# Tier 1 우: + SSM Store (ADDED: INFO)
d.tone(AX_R, Y1, HALF_W, H1, INFO, r=6, op="14", sw=1.2)
fit("+ SSM Store", 12, HALF_W - 12)
d.t(ACX_R, Y1 + 26, "+ SSM Store", 12, INFO, MONO, "middle", 700)
d.t(ACX_R, Y1 + 48, "27종 파라미터", 12, INK, KR, "middle")

# Tier 2: EC2 ASG + CodeDeploy
d.tone(RX + 12, Y2, AFW, H2, OK, r=6, op="12", sw=1.2)
d.t(ACX_M, Y2 + 28, "EC2 ASG", 13, INK, MONO, "middle", 700)
d.t(ACX_M, Y2 + 50, "CodeDeploy 훅", 12, OK, KR, "middle", 600)

# Tier 3: allowlist 반영 결과
d.tone(RX + 12, Y3, AFW, H3, OK, r=6, op="14", sw=1.2)
d.t(ACX_M, Y3 + 26, "allowlist 반영", 13, OK, KR, "middle", 600)
d.t(ACX_M, Y3 + 48, "0.04s 응답", 12, INK, KR, "middle")

# ── 중앙 패널: 변화 원장 (CHANGES) ─────────────────────────────────────────
CX = MX + 12
CW = MW - 24   # 232
CM = CX + CW // 2

ENTRIES = [
    ("REMOVED", "rsync", "부팅 SPOF 제거", BAD, 156, 68),
    ("ADDED", "Packer", "불변 AMI 빌드", ACC, 240, 68),
    ("ADDED", "SSM·훅", "런타임 값 주입", INFO, 324, 68),
    ("CHANGED", "복구", "롤백 불가 → 자동 롤백", OK, 408, 64),
]

for tag, head, sub, col, ey, eh in ENTRIES:
    d.tone(CX, ey, CW, eh, col, r=6, op="12", sw=1.1)
    top_txt = f"{tag} {head}"
    fit(top_txt, 12, CW - 12)
    fit(sub, 12, CW - 12)
    d.t(CM, ey + 25, top_txt, 12, col, kr(head), "middle", 700)
    d.t(CM, ey + 47, sub, 12, MUTED, kr(sub), "middle")

# ── 범례 (LEG_Y=516, H=560 -> 아래 여백 20px >= 16px) ─────────────────────
d.legend(
    LEG_Y,
    [
        ("제거 (REMOVED)", BAD),
        ("불변 빌드 (Focal)", ACC),
        ("런타임 주입", INFO),
        ("전환·자동 복구", OK),
    ],
)

out = ASSETS / "04-01.rsync-vs-golden-image.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""05-01 §2 — 헥사고날 IaC(spec = Port)와 클라우드·로컬 검증 Adapter 분리 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 05-01 §2 「plan 한계와 헥사고날 IaC」.
출처 근거: flex 기술블로그 backend28 (2026-07-06) · Pulumi Architecture 공식 문서.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


class D12(D):
    """한글 12px+ 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 12, MUTED, KR, "start")
            tw = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 34 + tw


def badge(d_obj, cx, cy, num, c):
    d_obj.o.append(f'<circle cx="{cx}" cy="{cy}" r="11" fill="{PAPER}" stroke="{c}" stroke-width="1.3"/>')
    d_obj.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 700)


# ── 레이아웃 좌표 (type-architecture conventions, 모든 좌표 4의 배수) ─────────
# 폭 920 -> 1.3% 기준 = 11.96px (12~14px 한글 전부 목표치 충족)
W = 920
LEG_Y = 524
H = 568  # LEG_Y + 44 -> 아래 여백 20px >= 16px
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D12(
    W,
    H,
    "ARCHITECTURE · 05-01 · HEXAGONAL IAC ADAPTERS",
    "헥사고날 IaC 명세 Port와 클라우드·로컬 Adapter 분리",
    "좌측 플랫폼 명세(ClusterSpec Port)에 network·cluster·identity·storage·bootstrap 5모듈 계약을 고정하고, "
    "우측 하단 로컬 검증 Adapter(kind·vcluster)로 apply 전 실제 기동을 확인한 뒤 우측 상단 Pulumi 클라우드 Adapter(AWS 신규·NCP 그린필드)로 승격·반영하는 구조. 기존 AWS Terraform 자산은 별도 유지한다.",
    lead="spec을 Port 인터페이스로 고정해 apply 전 로컬 Adapter로 기동을 검증하고 클라우드 Adapter로 승격합니다",
)

# ── 1. 3개 평면 경계 Zone (z-order 최하단, D.zone 사용) ──────────────────────
LX, LY, LW, LH = 20, 108, 344, 388
d.zone(LX, LY, LW, LH, "플랫폼 명세 (Port)", size=12, c=INFO)

RX, R1Y, RW, R1H = 448, 108, 452, 168
d.zone(RX, R1Y, RW, R1H, "클라우드 Adapter", size=12, c=OK)

R2Y, R2H = 328, 168
d.zone(RX, R2Y, RW, R2H, "로컬 검증 Adapter", size=12, c=WARN)

# ── 2. 직각 화살표 (노드보다 먼저 그려 z-order 보장, 대각선 금지) ────────────
# 1: 시작 트리거 -> ClusterSpec (Port)
d.arrow([(192, 172), (192, 204)], INFO, "info", 1.5)

# 2: ClusterSpec (Port) -> 로컬 검증 Adapter (apply 전 선행 주입)
d.arrow([(344, 248), (404, 248), (404, 412), (448, 412)], WARN, "warn", 1.6)

# 3: 로컬 검증 Adapter -> 클라우드 Adapter (로컬 통과 후 승격 게이트, 점선, zone 마스크 밖 x=728)
d.arrow([(728, 328), (728, 276)], OK, "ok", 1.6, dash="4 3")

# 4: ClusterSpec (Port) -> 클라우드 Adapter (동일 Port 로 실제 API 적용)
d.arrow([(344, 224), (404, 224), (404, 192), (448, 192)], ACC, "acc", 1.7)

# ClusterSpec -> 5모듈 계약 내부 연결 점선
d.line(192, 268, 192, 292, ACC, 1.1, dash="3 3")

# ── 3. 좌측 내부: 시작 트리거 + Focal Port + 5모듈 표준 계약 ─────────────────
d.tone(40, 132, 304, 40, INFO, 6, "14", 1.2)
d.t(192, 157, "시작: 인프라 변경 PR", 13, INFO, KR, "middle", 600)

# 유일한 Focal 노드 (ClusterSpec Port)
d.o.append(f'<rect x="40" y="204" width="304" height="64" rx="6" fill="{PAPER}"/>')
d.tone(40, 204, 304, 64, ACC, 6, "1C", 1.6)
d.t(192, 230, "ClusterSpec (Port)", 14, ACC, MONO, "middle", 700)
d.t(192, 252, "선언 계약 인터페이스 · 타입 검증", 12, INK, KR, "middle", 500)

# 5모듈 표준 계약 상자
d.o.append(f'<rect x="40" y="292" width="304" height="192" rx="6" fill="{PAPER}"/>')
d.box(40, 292, 304, 192, PAPER2, INFO, 1.0, 6)
d.t(192, 314, "5모듈 표준 분해 계약", 12, INFO, KR, "middle", 600)

MODS_GRID = [
    (52, 324, 132, 44, "network", "VPC · 서브넷"),
    (200, 324, 132, 44, "cluster", "K8s 제어평면"),
    (52, 376, 132, 44, "identity", "신원 연합 WIF"),
    (200, 376, 132, 44, "storage", "DB · 스토리지"),
    (52, 428, 280, 44, "bootstrap", "ArgoCD · 공통 애드온"),
]
for mx, my, mw, mh, mname, msub in MODS_GRID:
    d.box(mx, my, mw, mh, PAPER, RULE, 0.9, 5)
    d.t(mx + mw // 2, my + 18, mname, 12, INK, MONO, "middle", 600)
    d.t(mx + mw // 2, my + 36, msub, 12, MUTED, KR, "middle", 400)

# ── 4. 우측 상단 내부: 클라우드 Adapter (AWS · NCP) ──────────────────────────
CLOUD_CARDS = [
    (464, 132, 200, 84, "AWS Adapter", "Pulumi · AWS 구현", "신규 스택용(기존 TF 유지)"),
    (684, 132, 200, 84, "NCP Adapter", "Pulumi · NCP 구현", "그린필드 5모듈 적용"),
]
for cx, cy, cw, ch, ctitle, csub1, csub2 in CLOUD_CARDS:
    d.o.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="6" fill="{PAPER}"/>')
    d.box(cx, cy, cw, ch, PAPER2, OK, 1.1, 6)
    d.t(cx + cw // 2, cy + 25, ctitle, 13, OK, MONO, "middle", 600)
    d.t(cx + cw // 2, cy + 48, csub1, 12, INK, KR, "middle", 500)
    d.t(cx + cw // 2, cy + 68, csub2, 12, MUTED, KR, "middle", 400)

d.tone(464, 228, 420, 36, OK, 6, "14", 1.1)
d.t(674, 251, "실제 클라우드 API 반영 · IAM · 쿼터 검증", 12, OK, KR, "middle", 600)

# ── 5. 우측 하단 내부: 로컬 검증 Adapter (kind · vcluster) ───────────────────
LOCAL_CARDS = [
    (464, 352, 200, 84, "kind Adapter", "로컬 K8s 노드 기동", "리소스 · 의존성 확인"),
    (684, 352, 200, 84, "vcluster Adapter", "가상 제어평면 격리", "빠른 회귀 테스트"),
]
for cx, cy, cw, ch, ctitle, csub1, csub2 in LOCAL_CARDS:
    d.o.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="6" fill="{PAPER}"/>')
    d.box(cx, cy, cw, ch, PAPER2, WARN, 1.1, 6)
    d.t(cx + cw // 2, cy + 25, ctitle, 13, WARN, MONO, "middle", 600)
    d.t(cx + cw // 2, cy + 48, csub1, 12, INK, KR, "middle", 500)
    d.t(cx + cw // 2, cy + 68, csub2, 12, MUTED, KR, "middle", 400)

d.tone(464, 448, 420, 36, WARN, 6, "14", 1.1)
d.t(674, 471, "실행 · 기동 사전 검증 · 클라우드 IAM · 쿼터 제외", 12, WARN, KR, "middle", 600)

# ── 6. 순서 번호 배지 및 승격 라벨 (선·상자 겹침 회피) ──────────────────────
badge(d, 216, 188, 1, INFO)
badge(d, 424, 388, 2, WARN)
badge(d, 704, 302, 3, OK)
d.t(744, 307, "로컬 통과 후 승격", 12, OK, KR, "start", 600)
badge(d, 424, 168, 4, ACC)

# ── 7. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("명세·5모듈", INFO),
        ("Port 계약(Focal)", ACC),
        ("로컬 검증 Adapter", WARN),
        ("클라우드 Adapter", OK),
    ],
)

out = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "05-01.hexagonal-iac-adapters.svg")
d.save(str(out))
print(f"wrote {pathlib.Path(out).name} {W}x{H}")

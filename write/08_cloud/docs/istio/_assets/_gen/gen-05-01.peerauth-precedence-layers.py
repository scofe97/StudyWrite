#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers — Istio PeerAuthentication 3계층(Mesh-wide · Namespace · Workload) + 워크로드 하위 portLevelMtls(focal) 상속·오버라이드 및 타깃 포트 최종 해석
"""Istio PeerAuthentication 3계층(메시·네임스페이스·워크로드)과 하위 portLevelMtls 상속·오버라이드 구조 도식 생성기.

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


class D13(D):
    """W=960 에서 한글 13px 가독성(kr-ratio >= 1.3%)을 확보하는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += 36 + int(tw)


W, H = 960, 588
assert W % 4 == 0 and H % 4 == 0

SX, SW = 108, 516
LH = 76
LY = [104, 192, 280]  # L1, L2, L3 (stride 88)
SX_P, SW_P, PY, PH = 148, 476, 372, 80  # L3 하위 portLevelMtls
RX, RW = 688, 256
GUARD_Y, GUARD_H = 480, 40
LEG_Y = 540
assert H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "LAYERS · PEERAUTHENTICATION SCOPE PRECEDENCE",
    "PeerAuthentication 3계층과 portLevelMtls 해석",
    "Istio PeerAuthentication 은 메시 전역(istio-system, PERMISSIVE), 네임스페이스(payments, STRICT), "
    "워크로드(app: legacy-metrics, UNSET) 3계층 중 좁은 범위가 넓은 범위를 덮어쓰며 UNSET 은 상위 계층 값을 상속한다. "
    "워크로드 정책 하위 필드인 portLevelMtls(9091: PERMISSIVE, 8080: UNSET)에서 컨테이너 타깃 포트별로 최종 모드가 분기되어 "
    "8080 은 상위 payments 의 STRICT 를 상속해 평문을 차단하고, 9091 은 PERMISSIVE 예외를 적용받는다. "
    "루트 네임스페이스(istio-system)의 selector 정책은 무시되며, L1~L3 전 스코프에서 동일 범위 중복 시 CreationTimestamp 가 가장 이른 정책(동률 시 이름순)만 채택한다.",
    lead="메시·네임스페이스·워크로드 3계층 중 좁은 범위가 덮어쓰고, 워크로드 하위 portLevelMtls 가 타깃 포트를 오버라이드합니다",
)

# ── 1. 좌측 방향 지시자 (transform 미사용 — 넓은 범위 상속 ↓ → 좁은 범위 우선) ─
d.t(52, 116, "넓은 범위", 13, MUTED, KR, "middle", 600)
d.t(52, 136, "상속 ↓", 13, INFO, KR, "middle", 600)
d.line(52, 148, 52, 412, MUTED, 1.4)
d.o.append(f'<polygon points="52,420 47,410 57,410" fill="{ACC}"/>')
d.t(52, 440, "좁은 범위", 13, ACC, KR, "middle", 600)
d.t(52, 460, "우선 적용", 13, ACC, KR, "middle", 600)

# ── 2. 직각 연결 화살표 (z-order: 선 먼저, 박스 뒤) ─────────────────────────
# L1 -> 루트 스코프 가드 (L1 전용 규칙)
d.arrow([(SX + SW, 142), (RX - 4, 142)], BAD, "bad", 1.4, "5 4")
# L3 -> L3 하위 portLevelMtls 종속 연결 (직각 엘보)
d.arrow([(120, LY[2] + LH), (120, PY + 40), (SX_P - 4, PY + 40)], ACC, "acc", 1.5)
# portLevelMtls -> 타깃 포트 8080 (UNSET -> 상위 STRICT 상속)
d.arrow([(SX + SW, 396), (656, 396), (656, 308), (RX - 4, 308)], OK, "ok", 1.5)
# portLevelMtls -> 타깃 포트 9091 (PERMISSIVE 예외)
d.arrow([(SX + SW, 420), (RX - 4, 420)], WARN, "warn", 1.5)

# ── 3. 중앙 3계층 리소스 스코프 스택 (L1~L3) ─────────────────────────────────
LAYERS = [
    ("L1", "MESH", "메시 전역 · istio-system", "selector 없음 · mtls: PERMISSIVE", "기본값 PERMISSIVE", INFO),
    ("L2", "NS", "네임스페이스 · payments", "selector 없음 · mtls: STRICT", "메시 정책 덮어씀", OK),
    ("L3", "POD", "워크로드 · app: legacy-metrics", "selector 지정 · mtls: UNSET", "payments STRICT 상속", OK),
]

for (idx, tag, title, spec, note, col), y in zip(LAYERS, LY):
    d.tone(SX, y, SW, LH, col, r=6, op="12", sw=1.1)
    d.line(SX + 64, y + 10, SX + 64, y + LH - 10, RULE, 0.8)
    d.t(SX + 32, y + 32, idx, 13, col, MONO, "middle", 700)
    d.t(SX + 32, y + 54, tag, 10, MUTED, MONO, "middle", 600)
    d.t(SX + 80, y + 30, title, 14, col, KR, "start", 700)
    d.t(SX + 80, y + 56, spec, 13, INK, KR, "start", 500)
    d.t(SX + SW - 14, y + 30, note, 13, MUTED, KR, "end", 500)

# L3 하위 portLevelMtls (유일 focal ACC)
d.tone(SX_P, PY, SW_P, PH, ACC, r=6, op="1A", sw=1.6)
d.line(SX_P + 72, PY + 10, SX_P + 72, PY + PH - 10, RULE, 0.8)
d.t(SX_P + 36, PY + 34, "PORT", 13, ACC, MONO, "middle", 700)
d.t(SX_P + 36, PY + 56, "L3 FIELD", 9, MUTED, MONO, "middle", 600)
d.t(SX_P + 88, PY + 32, "portLevelMtls · 타깃 포트", 14, ACC, KR, "start", 700)
d.t(SX_P + 88, PY + 58, "9091: PERMISSIVE · 8080: UNSET", 13, INK, KR, "start", 500)
d.t(SX_P + SW_P - 14, PY + 32, "selector 필수", 13, MUTED, KR, "end", 500)

# ── 4. 우측 가드·최종 포트 해석 카드 3개 ─────────────────────────────────────
# 카드 1: L1 전용 루트 스코프 가드 (BAD, y=100..184)
d.tone(RX, 100, RW, 84, BAD, r=6, op="12", sw=1.1)
d.t(RX + 16, 124, "루트 스코프 가드", 14, BAD, KR, "start", 700)
d.t(RX + 16, 148, "istio-system selector: 무시", 13, INK, KR, "start", 500)
d.t(RX + 16, 170, "메시 전역은 selector 생략", 13, MUTED, KR, "start", 400)

# 카드 2: 타깃 포트 8080 (OK, y=264..352, center 308)
d.tone(RX, 264, RW, 88, OK, r=6, op="12", sw=1.2)
d.t(RX + 16, 290, "타깃 포트 8080 (API)", 14, OK, KR, "start", 700)
d.t(RX + 16, 314, "UNSET → STRICT 상속", 13, INK, KR, "start", 500)
d.t(RX + 16, 338, "mTLS 필수 · 평문 차단", 13, MUTED, KR, "start", 400)

# 카드 3: 타깃 포트 9091 (WARN, y=376..464, center 420)
d.tone(RX, 376, RW, 88, WARN, r=6, op="12", sw=1.2)
d.t(RX + 16, 402, "타깃 포트 9091 (메트릭)", 14, WARN, KR, "start", 700)
d.t(RX + 16, 426, "PERMISSIVE 예외 적용", 13, INK, KR, "start", 500)
d.t(RX + 16, 450, "Service 포트 아님 · 컨테이너 기준", 13, MUTED, KR, "start", 400)

# ── 5. 하단 전 스코프 공통 중복 가드 바 (L1~L3 공통) ─────────────────────────
d.tone(SX, GUARD_Y, (RX + RW) - SX, GUARD_H, BAD, r=6, op="10", sw=1.1)
d.t(SX + 16, GUARD_Y + 25, "전 스코프 중복 가드 (L1~L3 공통)", 13, BAD, KR, "start", 700)
d.t(RX + RW - 16, GUARD_Y + 25, "동일 범위 중복: 가장 먼저 만든 정책 우선 · 동률 시 이름순", 13, INK, KR, "end", 500)

# ── 6. 범례 ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("메시 기본", INFO),
        ("STRICT 적용", OK),
        ("PERMISSIVE 예외", WARN),
        ("포트 오버라이드 (초점)", ACC),
        ("가드 · 중복 규칙", BAD),
    ],
)

out = ASSETS / "05-01.peerauth-precedence-layers.svg"
d.save(str(out))
print(f"wrote {out.name}")

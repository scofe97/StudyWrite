#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""Istio Sidecar, Istio Ambient, Cilium Service Mesh, Cilium CNI+Ambient 결합 4모델 × 4평가 축 비교 매트릭스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

sys.dont_write_bytecode = True

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

# ── §1 Inputs (도식 1과 열 순서 통일: Sidecar → Cilium → Ambient → 결합) ─────
ROLES = [
    ("Istio Sidecar", "파드당 Envoy"),
    ("Cilium Mesh", "eBPF + 노드 Envoy"),
    ("Istio Ambient", "ztunnel + waypoint"),
    ("Cilium + Ambient", "CNI + 메시 결합"),
]

COMPONENTS = [
    ("L4 암호화 · 신원", "전송 보안"),
    ("L7 배치 · CVE 격리", "멀티테넌트"),
    ("메모리 · 홉 지연", "자원 비용"),
    ("Wasm · L7 기능", "확장 범위"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad"
GRID = [
    # Row 0: L4 암호화 · 신원
    [
        ("파드당 mTLS", "SPIFFE · Envoy", "ok"),
        ("WireGuard·IPsec", "ztunnel mTLS 는 Beta", "warn"),
        ("HBONE mTLS", "Rust ztunnel · L4", "ok"),
        ("HBONE mTLS", "Ambient L4 위임", "ok"),
    ],
    # Row 1: L7 배치 · CVE 격리 (Col 1 Cilium Mesh 가 유일한 Focal)
    [
        ("파드당 격리", "L7 공격면 전 파드", "warn"),
        ("노드 공유 Envoy", "CVE 폭발 반경 큼", "focal"),
        ("NS·Svc Waypoint", "테넌트별 격리", "ok"),
        ("NS·Svc Waypoint", "L7 분리 · 충돌 주의", "warn"),
    ],
    # Row 2: 메모리 · 홉 지연
    [
        ("O(N) 메모리", "로컬 2홉 · 60MB(1.24)", "bad"),
        ("최소 L3·L4 비용", "L7 시 노드 Envoy 홉", "ok"),
        ("저메모리 L4", "L7 시 waypoint 홉", "warn"),
        ("CNI+ztunnel 공존", "이중 제어면 관리", "warn"),
    ],
    # Row 3: Wasm · L7 기능
    [
        ("전용 Wasm·TE", "전체 Envoy L7", "ok"),
        ("제한적 L7 · CEC", "전용 Wasm CRD 없음", "bad"),
        ("waypoint Wasm", "targetRefs 확장", "ok"),
        ("Istio L7 단일화", "Cilium L7 미사용", "ok"),
    ],
]

# ── §2 Layout formulas (4의 배수, W=940 ≤ 1000) ────────────────────────────
LEFT_PAD = 12
RIGHT_PAD = 48
COMP_COL_W = 192
COMP_ROLE_GAP = 12
ROLE_COL_W = 160
ROLE_COL_GAP = 12
HEADER_Y = 92
HEADER_H = 52
ROW_Y0 = 156
ROW_H = 56
ROW_STRIDE = 64

N_ROLES = len(ROLES)
N_COMPS = len(COMPONENTS)

W = (
    LEFT_PAD
    + COMP_COL_W
    + COMP_ROLE_GAP
    + N_ROLES * ROLE_COL_W
    + (N_ROLES - 1) * ROLE_COL_GAP
    + RIGHT_PAD
)
ROWS_BOTTOM = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48
assert W == 940 and W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def pick_font(txt):
    return KR if has_kr(txt) else MONO


d = D(
    W,
    H,
    "ARCHITECTURE MATRIX · SERVICE MESH DATAPLANE TRADEOFFS",
    "서비스 메시 4모델의 암호화·격리·비용·확장성 트레이드오프",
    "Istio Sidecar, Cilium Service Mesh, Istio Ambient, Cilium CNI와 Istio Ambient 결합 4개 모델을 "
    "L4 암호화·신원, L7 프록시 배치와 멀티테넌트 CVE 격리, 메모리·홉 지연 비용, Wasm·고급 L7 기능 범위 4개 축으로 비교한다. "
    "핵심 분기 지점은 Cilium Service Mesh 의 노드 공유 Envoy 배치다. "
    "Cilium 은 eBPF L3·L4 단락으로 오버헤드가 가장 작지만, 한 노드의 여러 네임스페이스가 단일 C++ Envoy 프로세스를 공유해 "
    "Noisy Neighbor 와 멀티테넌트 CVE 폭발 반경이 커진다.",
    lead="Cilium 은 eBPF 로 L3·L4 비용을 최소화하지만 노드 공유 Envoy 의 멀티테넌트 CVE 반경이 Ambient Waypoint 와 갈립니다",
)

# ── 헤더 행 (y=92, h=52) ────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, sw=0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 22, "평가 축", 13, INK, KR, weight=600)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 40, "핵심 4기준", 12, MUTED, KR)

for j, (rname, rsub) in enumerate(ROLES):
    rx = role_x(j)
    cx = rx + ROLE_COL_W // 2
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, MUTED, sw=1.0, r=6)
    d.t(cx, HEADER_Y + 22, rname, 13 if has_kr(rname) else 12, INK, pick_font(rname), weight=600)
    d.t(cx, HEADER_Y + 40, rsub, 12 if has_kr(rsub) else 11, MUTED, pick_font(rsub))

# ── 데이터 행 (연결선 없음 — Matrix 규약) ───────────────────────────────────
STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
}

for i, (cname, hint) in enumerate(COMPONENTS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, sw=0.9, r=4)
    d.t(LEFT_PAD + 12, ry + 23, cname, 13, INK, KR, anchor="start", weight=600)
    d.t(LEFT_PAD + 12, ry + 43, hint, 12, MUTED, KR, anchor="start")

    for j, (line1, line2, st) in enumerate(GRID[i]):
        x = role_x(j)
        cx = x + ROLE_COL_W // 2
        c = STATE_COLOR[st]
        s1 = 13 if has_kr(line1) else 12
        s2 = 12 if has_kr(line2) else 11
        if st == "focal":
            d.tone(x, ry, ROLE_COL_W, ROW_H, ACC, r=4, op="1A", sw=1.5)
            d.t(cx, ry + 23, line1, s1, ACC, pick_font(line1), weight=600)
            d.t(cx, ry + 43, line2, s2, INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(x, ry, ROLE_COL_W, ROW_H, c, r=4, op=op, sw=sw)
            d.t(cx, ry + 23, line1, s1, c, pick_font(line1), weight=600)
            d.t(cx, ry + 43, line2, s2, MUTED, pick_font(line2))

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("핵심 격리 분기(Focal)", ACC),
        ("강점 · 격리 우수", OK),
        ("조건부 · 트레이드오프", WARN),
        ("제약 · 고비용", BAD),
    ],
)

out = ASSETS / "01-01.mesh-architecture-tradeoff-matrix.svg"
d.save(str(out))
print(f"wrote {out.name}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 레인 넷(Prometheus · Kubernetes API · istiod · Tempo/Jaeger) × 단계 넷(병렬 원천 수집 · 필드 추출 · 합성/독립 조회 · UI 출력)
"""Kiali가 자체 에이전트나 시계열 DB 없이 4대 원천을 조합해 토폴로지 그래프·배지·KIA 검증 경고·제어면 상태·스팬 패널을 출력하는 데이터 흐름.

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

W, H = 1000, 672
LABEL_W = 104
STEP_W = 220
RIGHT_PAD = 16
N_STEPS = 4
N_LANES = 4
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 116
NODE_W = 168
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 16
Y_END = Y_LANES + N_LANES * LANE_H  # 600
LEG_Y = 624
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · KIALI STATELESS 4-SOURCE TOPOLOGY SYNTHESIS",
    "Kiali 무상태 4원천 조합과 토폴로지·검증 합성 흐름",
    "Kiali는 데이터 플레인에 별도 에이전트나 시계열 DB를 두지 않고 UI 열람 시 Prometheus(기능상 필수 메트릭), "
    "Kubernetes API(워크로드·라벨·Istio CRD·MeshConfig), istiod(xDS 프록시 동기화·레지스트리, 선택), "
    "Tracing 백엔드(Tempo 또는 Jaeger 스팬, 선택) 네 원천에 병렬 질의를 보낸다(1a~1d). "
    "Prometheus 시계열의 canonical_service·connection_security_policy 라벨과 Kubernetes API의 CRD·MeshConfig를 "
    "Kiali 합성 엔진이 인메모리에서 교차 조인한 뒤(2), UI에 트래픽 그래프·mTLS 자물쇠와 정책 배지·KIA 경고를 출력한다(3). "
    "선택적 istiod 상태는 토폴로지·KIA 합성 엔진과 독립적으로 조회해 Envoy·Ambient 제어면 상태 탭으로 출력하고, "
    "선택적 Tracing 스팬은 istio.namespace·k8s.namespace.name 기반 권한 대리 확인 뒤 스팬 상관 패널로 직결된다.",
    lead="Prometheus·K8s를 인메모리 합성하고, 선택 istiod·Tracing은 독립 경로로 상태·상관 패널에 직결합니다",
)

# 1. 단계 헤더 (01..04, 03 SYNTH · LOOKUP 가 유일한 강조 열)
steps = [
    ("01", "START (4)", False),
    ("02", "EXTRACT", False),
    ("03", "SYNTH", True),
    ("04", "UI", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 31, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 구분선 (x1=16 사용 — dd-lint 범례 구분선 오탐 회피)
lanes = [
    ("Prometheus", "PROM", INFO),
    ("K8s API", "K8S", INFO),
    ("istiod", "CTRL", WARN),
    ("Tracing", "SPAN", MUTED),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 48, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 12, INK, MONO, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 대각선 금지, 선 교차 0, 동일 폭 52px 유지)
row_arrows = [
    (0, INFO, "info", None, "1a"),
    (1, INFO, "info", None, "1b"),
    (2, WARN, "warn", None, "1c"),
    (3, MUTED, "ar", "5 4", "1d"),
]
for k, col, mk, dash, tag in row_arrows:
    x0, _, w0, _ = node_rect(k, 0)
    x1, _, _, _ = node_rect(k, 1)
    cy = lane_cy(k)
    d.arrow([(x0 + w0, cy), (x1, cy)], col, mk, 1.5, dash)
    d.t((x0 + w0 + x1) // 2, cy - 12, tag, 11, col, MONO, "middle", 600)

# Step 1 -> Step 2
# Prometheus + K8s API -> Kiali 합성 엔진 (유일 focal 노드: Lane 1, Step 2)
x12, y12, w12, h12 = node_rect(1, 2)
cx2 = step_cx(2)

x01, _, w01, _ = node_rect(0, 1)
d.arrow([(x01 + w01, lane_cy(0)), (cx2, lane_cy(0)), (cx2, y12)], INFO, "info", 1.5)
d.o.append(f'<rect x="{cx2 - 74}" y="{lane_cy(0) - 34}" width="148" height="20" rx="4" fill="{PAPER}"/>')
d.t(cx2, lane_cy(0) - 20, "2 Prom·K8s 조인", 13, ACC, KR, "middle", 600)

x11, _, w11, _ = node_rect(1, 1)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], INFO, "info", 1.5)

# istiod 독립 경로: (2,1) -> (2,2) 프록시·Ambient 조회 -> (2,3) Envoy·Ambient (토폴로지·KIA 비합류)
x21, _, w21, _ = node_rect(2, 1)
x22, _, w22, _ = node_rect(2, 2)
x3_l, _, _, _ = node_rect(0, 3)
d.arrow([(x21 + w21, lane_cy(2)), (x22, lane_cy(2))], WARN, "warn", 1.5)
d.arrow([(x22 + w22, lane_cy(2)), (x3_l, lane_cy(2))], WARN, "warn", 1.5)

# Tracing 선택 경로: (3,1) -> (3,2) 스팬 대리 인가 -> (3,3) 스팬 상관 패널 (교차 0, 52px 균일)
x31, _, w31, _ = node_rect(3, 1)
x32, _, w32, _ = node_rect(3, 2)
d.arrow([(x31 + w31, lane_cy(3)), (x32, lane_cy(3))], MUTED, "ar", 1.4, "5 4")
d.arrow([(x32 + w32, lane_cy(3)), (x3_l, lane_cy(3))], MUTED, "ar", 1.4, "5 4")

# Step 2 (Kiali 합성 엔진) -> Step 3 (UI 출력 2채널: 그래프·mTLS, 배지·KIA 경고)
out_mid = x12 + w12 + 26
cy1 = lane_cy(1)

d.arrow([(x12 + w12, cy1 - 16), (out_mid, cy1 - 16), (out_mid, lane_cy(0)), (x3_l, lane_cy(0))], OK, "ok", 1.5)
d.arrow([(x12 + w12, cy1 + 4), (x3_l, cy1 + 4)], OK, "ok", 1.5)
d.t(out_mid - 10, lane_cy(0) + 48, "3 UI 출력", 13, OK, KR, "end", 600)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Step 0: 4대 원천 (병렬 출발)
    (0, 0, "Prometheus", "istio_requests_total", "istio_tcp_sent_bytes_total", False, INFO),
    (1, 0, "Kubernetes API", "Pod·Service·CRD", "app·version 라벨", False, INFO),
    (2, 0, "istiod", "xDS 동기화", "레지스트리", False, WARN),
    (3, 0, "Tempo·Jaeger", "스팬 원천", "선택 백엔드", False, MUTED),
    # Step 1: 필드·라벨 추출
    (0, 1, "라벨 추출", "canonical_service", "connection_security_policy", False, INFO),
    (1, 1, "구조·정책", "VS·DR·MeshConfig", "selector·포트", False, INFO),
    (2, 1, "프록시 상태", "SYNCED·STALE", "ztunnel·waypoint", False, WARN),
    (3, 1, "속성 추출", "istio.namespace", "k8s.namespace.name", False, MUTED),
    # Step 2: 유일 Focal 노드 + istiod/Tracing 독립 조회·인가 노드
    (1, 2, "Kiali 합성 엔진", "무상태 조인", "토폴로지·KIA 검증", True, ACC),
    (2, 2, "Ambient 조회", "합성 독립", "제어면 상태", False, WARN),
    (3, 2, "스팬 대리 인가", "합성 독립", "권한 대리 확인", False, MUTED),
    # Step 3: UI 출력
    (0, 3, "그래프·mTLS", "RPS·5xx·자물쇠", "Animation", False, OK),
    (1, 3, "배지·KIA", "CB·Fault·VS", "Error·Warn", False, OK),
    (2, 3, "Envoy·Ambient", "프록시·ztunnel", "제어면 건강", False, OK),
    (3, 3, "스팬 패널", "지연·로그", "Tracing", False, MUTED),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == WARN:
        d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
        t_col = WARN
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.1)
        t_col = OK
    elif k == 3 and j == 2:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="5 4"/>'
        )
        t_col = INK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    d.t(cx, y + 22, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
    sz1 = 13 if has_kr(l1) else (10 if len(l1) >= 22 else 11)
    sz2 = 13 if has_kr(l2) else (10 if len(l2) >= 22 else 11)
    d.t(cx, y + 46, l1, sz1, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 68, l2, sz2, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("필수 원천 (Prom·K8s)", INFO),
        ("제어면 독립 (istiod)", WARN),
        ("합성 엔진 (핵심)", ACC),
        ("UI 출력", OK),
        ("선택 추적 (점선)", MUTED),
    ],
)

out = ASSETS / "06-03.kiali-topology-synthesis-flow.svg"
d.save(str(out))
print(f"wrote {out.name}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 레인 다섯(Prometheus · istiod/K8s · pilot-agent · Envoy · Spring Boot) × 단계 다섯(주입/발견 · 수신 · 1차 수집 · 순차 수집 · 병합/적재)
"""enablePrometheusMerge 기반 :15020/stats/prometheus 병합 스크레이프와 STRICT mTLS 수집 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 764
LABEL_W = 112
STEP_W = 172
RIGHT_PAD = 28
N_STEPS = 5
N_LANES = 5
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 40
Y_LANES = Y_START + HEADER_H  # 136
LANE_H = 112
NODE_W = 156
NODE_H = 68
NODE_PAD = (LANE_H - NODE_H) // 2  # 22
Y_END = Y_LANES + N_LANES * LANE_H  # 696
LEG_Y = 716
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def pick_font(txt):
    return KR if has_kr(txt) else MONO


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · ENABLEPROMETHEUSMERGE & STRICT MTLS",
    "enablePrometheusMerge 병합 스크레이프와 STRICT mTLS 수집 흐름",
    "파드 생성 시 1회 제어 평면 istiod 웹훅이 Spring Boot 원본 어노테이션(:8081/actuator/prometheus)을 ISTIO_PROMETHEUS_ANNOTATIONS 환경변수로 이관하고 "
    "K8s Pod 어노테이션을 :15020/stats/prometheus 로 재작성해 K8s API 를 거쳐 외부 Prometheus SD 가 발견한다(1a·1b). "
    "주기 스크레이프 시 사이드카 없는 Prometheus 의 평문 GET :15020 요청이 ISTIO_INBOUND 제외 포트 15020 으로 15006 STRICT mTLS 를 우회해 "
    "파드 내부 pilot-agent handleStats 에 도달한다(2). 단일 앱 타깃 기준 handleStats 가 파드 루프백으로 Envoy :15090 을 먼저 수집(3)한 뒤 "
    "Spring Boot :8081 을 순차 수집(4, 다중 앱 타깃은 병렬)해 에이전트 자체 통계와 병합(5a·5b, 앱 실패 시 Envoy·Agent 유지)하여 Prometheus 로 응답 적재한다(6).",
    lead="파드 생성 시 istiod 웹훅이 :15020 으로 재작성하고, 수집 시 pilot-agent 가 루프백 수집(단일 순차·다중 병렬)·병합을 맡습니다",
)

# 1. 단계 헤더 (01..05, 05 MERGE·INGEST 강조)
steps = [
    ("01", "INJECT · SD", False),
    ("02", "RECEIVE", False),
    ("03", "SCRAPE 1", False),
    ("04", "SCRAPE 2", False),
    ("05", "MERGE · INGEST", True),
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
    ("Prometheus", "NO SIDECAR", INFO),
    ("istiod · K8s", "생성 1회", WARN),
    ("pilot-agent", "PORT :15020", ACC),
    ("Envoy 프록시", "PORT :15090", OK),
    ("Spring Boot", "PORT :8081", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 13 if has_kr(code) else 10, col, pick_font(code), "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13 if has_kr(name) else 12, INK, pick_font(name), "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# APP POD 경계 표시 (Lane 2~4: pilot-agent + Envoy + Spring Boot 공유 localhost)
pod_y = Y_LANES + 2 * LANE_H + 4
pod_h = 3 * LANE_H - 8
d.o.append(
    f'<rect x="{LABEL_W + 4}" y="{pod_y}" width="{W - LABEL_W - 24}" height="{pod_h}" rx="8" '
    f'fill="none" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="6 4" opacity="0.65"/>'
)
# 빈 상단 여백(Col 2~3 사이)에 배치해 화살표·노드와 겹치지 않도록 분리
d.t(step_cx(3), pod_y + 18, "APP POD · localhost 공유", 13, MUTED, KR, "middle", 600)

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로 전용, 대각선 금지)
x40, y40, w40, h40 = node_rect(4, 0)  # 시작: 원본 설정
x10, y10, w10, h10 = node_rect(1, 0)  # istiod 웹훅·API
x00, y00, w00, h00 = node_rect(0, 0)  # K8s SD 발견
x21, y21, w21, h21 = node_rect(2, 1)  # handleStats 수신
x32, y32, w32, h32 = node_rect(3, 2)  # Envoy 로컬 수집
x43, y43, w43, h43 = node_rect(4, 3)  # Actuator 로컬 수집
x24, y24, w24, h24 = node_rect(2, 4)  # pilot-agent 병합 (Focal)
x04, y04, w04, h04 = node_rect(0, 4)  # Prometheus 적재

# 1a: 파드 매니페스트 원본 어노테이션 -> 제어면 istiod 웹훅·K8s API 재작성 (파드 생성 1회, 점선)
d.arrow([(step_cx(0), y40), (step_cx(0), y10 + h10)], WARN, "warn", 1.4, "4 3")
d.t(step_cx(0) + 12, lane_cy(3) + 4, "1a 웹훅 재작성", 13, WARN, KR, "start", 600)

# 1b: K8s API -> Prometheus K8s SD 발견 (점선, 라벨을 Lane 0 하단 여백에 두어 구분선 접촉 회피)
d.arrow([(step_cx(0), y10), (step_cx(0), y00 + h00)], WARN, "warn", 1.4, "4 3")
d.t(step_cx(0) + 12, y00 + h00 + 14, "1b SD 발견", 13, WARN, KR, "start", 600)

# 2: Prometheus -> pilot-agent handleStats 평문 GET :15020
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y21)], INFO, "info", 1.5)
d.t(step_cx(1) - 10, lane_cy(0) - 14, "2 평문 GET :15020", 13, INFO, KR, "middle", 600)

# 3: pilot-agent handleStats -> Envoy localhost:15090 (1차 루프백 수집)
d.arrow([(x21 + w21, lane_cy(2)), (step_cx(2), lane_cy(2)), (step_cx(2), y32)], OK, "ok", 1.5)
d.t((x21 + w21 + step_cx(2)) // 2, lane_cy(2) - 12, "3 :15090", 11, OK, MONO, "middle", 600)

# 4: pilot-agent handleStats -> Spring Boot localhost:8081 (단일 타깃 2차 순차 · 다중 앱 병렬)
d.arrow([(step_cx(1), y21 + h21), (step_cx(1), lane_cy(4)), (x43, lane_cy(4))], OK, "ok", 1.5)
d.t(step_cx(1) + 12, lane_cy(4) - 12, "4 :8081 (단일 순차·다중 병렬)", 13, OK, KR, "start", 600)

# 5a: Envoy -> pilot-agent 병합
ax5a = step_cx(4) - 24
d.arrow([(x32 + w32, lane_cy(3)), (ax5a, lane_cy(3)), (ax5a, y24 + h24)], OK, "ok", 1.5)
d.t(step_cx(3), lane_cy(3) - 12, "5a Envoy", 11, OK, MONO, "middle", 600)

# 5b: Spring Boot -> pilot-agent 병합
ax5b = step_cx(4) + 24
d.arrow([(x43 + w43, lane_cy(4)), (ax5b, lane_cy(4)), (ax5b, y24 + h24)], OK, "ok", 1.5)
d.t(ax5b + 12, lane_cy(3) + 20, "5b 앱", 13, OK, KR, "start", 600)

# 6: pilot-agent 병합 응답 -> Prometheus 적재 (유일한 Focal 교차 레인 화살표)
d.arrow([(step_cx(4), y24), (step_cx(4), y04 + h04)], ACC, "acc", 1.8)
d.t(step_cx(4) - 14, lane_cy(1) + 4, "6 병합 응답", 13, ACC, KR, "end", 600)

# 4. 노드 정의 (lane, step, title, line1, line2, focal, col)
nodes = [
    # Step 0: 파드 생성 1회 -> istiod 웹훅·K8s API -> Prometheus SD 발견
    (4, 0, "시작: 원본 설정", "port: 8081", "/actuator/prometheus", False, WARN),
    (1, 0, "istiod 웹훅·API", ":15020 재작성", "원본 ENV 이관", False, WARN),
    (0, 0, "K8s SD 발견", "port: 15020", "/stats/prometheus", False, INFO),
    # Step 1: pilot-agent 15020 수신 (iptables RETURN 우회)
    (2, 1, "handleStats 수신", "15020 제외 우회", "15006 mTLS 미경유", False, INFO),
    # Step 2: 1차 루프백 수집 (Envoy)
    (3, 2, "Envoy 로컬 수집", "localhost:15090", "istio_requests_total", False, OK),
    # Step 3: 2차 루프백 수집 (Spring Boot)
    (4, 3, "Actuator 로컬 수집", "localhost:8081", "JVM · HikariCP", False, OK),
    # Step 4: 병합 허브 (Focal) & Prometheus 적재
    (2, 4, "pilot-agent 병합", "Envoy·앱·자체통계", "앱 실패→Envoy·Agent", True, ACC),
    (0, 4, "Prometheus 적재", "단일 스크레이프", "STRICT 충돌 해소", False, INFO),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = OK if col == OK else (WARN if col == WARN else INK)

    d.t(cx, y + 20, title, 13 if has_kr(title) else 11, t_col, pick_font(title), "middle", 600)
    d.t(cx, y + 40, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, pick_font(l1), "middle")
    d.t(cx, y + 58, l2, 13 if has_kr(l2) else 11, MUTED, pick_font(l2), "middle")

d.legend(
    LEG_Y,
    [
        ("생성 1회 · 웹훅 재작성", WARN),
        ("K8s SD · 평문 수신 · 적재", INFO),
        ("파드 루프백 수집", OK),
        ("단일 병합 허브", ACC),
    ],
)

out = ASSETS / "06-01.prometheus-merge-scrape-flow.svg"
d.save(str(out))
print("wrote", out.name)

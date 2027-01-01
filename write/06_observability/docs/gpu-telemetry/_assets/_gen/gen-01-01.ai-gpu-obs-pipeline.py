#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""GPU 노드(DCGM Exporter) · 추론/에이전트 파드(vLLM · OTel SDK)에서 Prometheus · OTel Collector를 거쳐
Grafana Tempo · Langfuse v4 · Grafana 통합 상관 분석으로 이어지는 데이터 흐름 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ImportError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 604
LABEL_W = 88
STEP_W = 222
RIGHT_PAD = 24
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 48
Y_LANES = Y_START + HEADER_H  # 144
LANE_H = 136
NODE_W = 146
NODE_H = 92
NODE_PAD = (LANE_H - NODE_H) // 2  # 22
Y_END = Y_LANES + N_LANES * LANE_H  # 552
LEG_Y = Y_END  # 552 (단일 구분선으로 범례 분리)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 26) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


def legend_13(d, y, items):
    """폭 1000 에서 1.3% 목표를 맞추는 13px 한글 범례."""
    d.line(12, y, d.w - 24, y, RULE, 0.8)
    d.t(12, y + 26, "LEGEND", 8, SOFT, MONO, "start")
    x = 96
    for lab, c in items:
        d.o.append(
            f'<rect x="{x}" y="{y + 15}" width="14" height="12" rx="2" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        d.t(x + 22, y + 26, lab, 13, MUTED, KR, "start")
        kr_cnt = sum(1 for ch in lab if "가" <= ch <= "힣")
        asc_cnt = len(lab) - kr_cnt
        x += 22 + int(kr_cnt * 13.5 + asc_cnt * 7.8) + 34


d = D(
    W,
    H,
    "DATA FLOW · GPU & LLM AGENT OBSERVABILITY PIPELINE",
    "GPU 메트릭과 LLM·에이전트 OTLP 통합 관측 파이프라인",
    "GPU 노드의 DCGM Exporter(:9400 /metrics)와 추론 파드의 vLLM(/metrics)은 Prometheus가 수집하고, "
    "에이전트 앱의 OTel SDK(OTLP)는 OTel Collector에서 마스킹 뒤 일반 트레이스는 Grafana Tempo(gRPC)로, "
    "LLM·에이전트 스팬은 Langfuse v4(/api/public/otel HTTP -> ClickHouse·PG·Valkey·S3)로 분기 전송해 "
    "Grafana에서 통합 상관 분석하는 데이터 흐름.",
    lead=None,
)
d.t(
    12,
    76,
    "Prometheus가 GPU·서빙 지표를 긁고 OTel Collector가 스팬을 Tempo·Langfuse v4로 분기해 Grafana에서 상관 분석합니다",
    13,
    MUTED,
    KR,
    "start",
)

# 1. 단계 헤더 (01..04, 02 COLLECT 유일 Focal)
steps = [
    ("01", "SOURCE", False),
    ("02", "COLLECT", True),
    ("03", "STORE", False),
    ("04", "ANALYZE", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 12, num, 11, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 32, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨
lanes = [
    ("GPU 지표", "METRICS", INFO),
    ("추론 · 앱", "OTLP", ACC),
    ("LLM 관측", "LANGFUSE", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(12, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2 + 4, ly + 56, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 4, ly + 78, name, 13, INK, KR, "middle", 600)

d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로만 사용, 교차 0, 모든 라벨 선·상자와 분리)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x03, y03, w03, h03 = node_rect(0, 3)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)

mid_x01 = (x00 + w00 + x01) // 2  # 310 (간격 76px: 272..348)

# 1: (0,0) DCGM Exporter -> (0,1) Prometheus
d.arrow([(x00 + w00, lane_cy(0) - 16), (x01, lane_cy(0) - 16)], INFO, "info", 1.5)
d.t(mid_x01, lane_cy(0) - 28, "1 :9400", 11, INFO, MONO, "middle", 600)

# 2: (1,0) 추론 · 앱 파드 -> (0,1) Prometheus (직각 우회, 라벨은 세로선 왼쪽 빈 복도 배치)
d.arrow(
    [(x10 + w10, lane_cy(1) - 18), (mid_x01, lane_cy(1) - 18), (mid_x01, lane_cy(0) + 18), (x01, lane_cy(0) + 18)],
    INFO,
    "info",
    1.5,
)
d.t(mid_x01 - 10, Y_LANES + LANE_H - 10, "2 vllm", 11, INFO, MONO, "end", 600)

# 3 (Focal arrow): (1,0) 추론 · 앱 파드 -> (1,1) OTel Collector
d.arrow([(x10 + w10, lane_cy(1) + 16), (x11, lane_cy(1) + 16)], ACC, "acc", 1.8)
d.o.append(f'<rect x="{mid_x01 - 26}" y="{lane_cy(1) + 24}" width="52" height="18" rx="4" fill="{PAPER}"/>')
d.t(mid_x01, lane_cy(1) + 37, "3 OTLP", 11, ACC, MONO, "middle", 600)

# 4a: (1,1) OTel Collector -> (1,2) Grafana Tempo
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], WARN, "warn", 1.5)
d.t((x11 + w11 + x12) // 2, lane_cy(1) - 14, "4a gRPC", 11, WARN, MONO, "middle", 600)

# 4b: (1,1) OTel Collector -> (2,2) Langfuse v4 (빈 셀 (2,1) 경유)
d.arrow([(step_cx(1), y11 + h11), (step_cx(1), lane_cy(2)), (x22, lane_cy(2))], OK, "ok", 1.6)
d.t((step_cx(1) + x22) // 2 + 4, lane_cy(2) - 14, "4b OTLP/HTTP", 11, OK, MONO, "middle", 600)

# 5a: (0,1) Prometheus -> (0,3) Grafana 통합 (빈 셀 (0,2) 통과)
d.arrow([(x01 + w01, lane_cy(0)), (x03, lane_cy(0))], INFO, "info", 1.5)
d.t(step_cx(2), lane_cy(0) - 14, "5a PromQL", 11, INFO, MONO, "middle", 600)

# 5b: (1,2) Grafana Tempo -> (0,3) Grafana 통합 (빈 셀 (1,3) 경유)
d.arrow([(x12 + w12, lane_cy(1)), (step_cx(3), lane_cy(1)), (step_cx(3), y03 + h03)], WARN, "warn", 1.5)
d.t(step_cx(3) - 17, lane_cy(1) - 14, "5b TraceQL", 11, WARN, MONO, "end", 600)

# 6: (2,2) Langfuse v4 -> (2,3) OLAP · 평가 UI
d.arrow([(x22 + w22, lane_cy(2)), (x23, lane_cy(2))], OK, "ok", 1.5)
d.t((x22 + w22 + x23) // 2, lane_cy(2) - 14, "6 S3·큐", 13, OK, KR, "middle", 600)

# 4. 노드 정의 (빈 셀 미렌더, 예산 600자 이내 유지)
nodes = [
    (0, 0, "시작: GPU 노드", "DCGM Exporter", "pod-resources", ":9400 /metrics", False, INFO),
    (0, 1, "Prometheus", "ServiceMonitor", "DCGM_*·vllm:*", "30s scrape", False, INFO),
    (0, 3, "Grafana 통합", "DCGM·vLLM·Trace", "pod·trace_id 조인", "대시보드·경보", False, INFO),
    (1, 0, "추론 · 앱 파드", "vLLM /metrics", "OTel (gen_ai.*)", "OTLP :4317/4318", False, INFO),
    (1, 1, "OTel Collector", "memory_limiter", "PII 마스킹", "Tempo·Langfuse", True, ACC),
    (1, 2, "Grafana Tempo", "일반 APM 스팬", "Object Storage", "gRPC :4317", False, WARN),
    (2, 2, "Langfuse v4", "/api/public/otel", "v4 실시간 헤더", "Web·Worker", False, OK),
    (2, 3, "OLAP · 평가 UI", "ClickHouse 25.12+", "PG·Valkey·S3", "비용·Score·프롬프트", False, OK),
]

for k, j, title, l1, l2, l3, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
        t_col = ACC
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = col if col in (WARN, OK) else INK

    t_sz = 13 if has_kr(title) else 12
    d.t(cx, y + 22, title, t_sz, t_col, KR if has_kr(title) else MONO, "middle", 600)
    for idx, line_txt in enumerate((l1, l2, l3)):
        ly = y + 43 + idx * 18
        is_kr = has_kr(line_txt)
        lc = INK if (focal and idx == 0) else MUTED
        d.t(cx, ly, line_txt, 13 if is_kr else 11, lc, KR if is_kr else MONO, "middle")

legend_13(
    d,
    LEG_Y,
    [
        ("메트릭 · 상관", INFO),
        ("Collector(Focal)", ACC),
        ("Tempo 트레이스", WARN),
        ("Langfuse 관측", OK),
    ],
)

out = ASSETS / "01-01.ai-gpu-obs-pipeline.svg"
d.save(str(out))
print(f"wrote {out.name}")

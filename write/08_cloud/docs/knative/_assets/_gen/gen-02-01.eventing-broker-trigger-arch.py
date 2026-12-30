#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Knative Eventing Source·Broker·Trigger·ksvc 종단 아키텍처 및 Dispatcher Reply 재유입 흐름.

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
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 640
LEG_Y = 592
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 3단 존 구획 (4의 배수, Reply 재유입 6번은 KNATIVE EVENT MESH 내부 경계 유지)
Z_Y, Z_H = 104, 456
Z1_X, Z1_W = 16, 204     # 16..220
Z2_X, Z2_W = 300, 360    # 300..660 (좌측 48px 통로 + Broker/Trigger 224px + 우측 88px 재유입/호출 통로)
Z3_X, Z3_W = 772, 212    # 772..984

# 내부 상자 좌표
B1_X, B1_W = 28, 180     # 28..208, cx=118
B1_CX = B1_X + B1_W // 2
B2_X, B2_W = 348, 224    # 348..572, cx=460
B2_CX = B2_X + B2_W // 2
B3_X, B3_W = 784, 188    # 784..972, cx=878
B3_CX = B3_X + B3_W // 2

d = D(
    W,
    H,
    eyebrow="KNATIVE EVENTING · SOURCE TO KSVC ARCHITECTURE",
    title="Event Source·Broker·Trigger와 Scale-to-Zero ksvc 연동",
    desc="KafkaSource와 ApiServerSource가 이벤트를 CloudEvents HTTP POST로 Broker에 넣고 Filter·Dispatcher가 Trigger 규칙을 평가해 ksvc를 호출하며 200 Reply를 Broker Ingress로 재유입하는 아키텍처",
    lead="Source 변환 → Broker 내부 전달·Trigger 규칙 평가 → ksvc 호출 → 브로커 디스패처가 200 Reply를 Ingress로 재유입",
)

# 1) 3단 존 배경 (z-order 최하단)
d.zone(Z1_X, Z_Y, Z1_W, Z_H, "PRODUCERS & SOURCES")
d.zone(Z2_X, Z_Y, Z2_W, Z_H, "KNATIVE EVENT MESH")
d.zone(Z3_X, Z_Y, Z3_W, Z_H, "SERVERLESS COMPUTE")

# 2) 직각 화살표 (z-order: zones -> arrows -> nodes -> labels)
# 1a: Kafka orders -> KafkaSource (52px)
d.arrow([(B1_CX, 176), (B1_CX, 228)], INFO, "info", 1.4)
# 1b: K8s API -> ApiServerSource (52px)
d.arrow([(B1_CX, 400), (B1_CX, 452)], INFO, "info", 1.4)

# 2a: KafkaSource -> Broker Ingress (y=176, rail x=240)
d.arrow([(B1_X + B1_W, 256), (240, 256), (240, 176), (B2_X + 12, 176)], INFO, "info", 1.5)
# 2b: ApiServerSource -> Broker Ingress (y=192, rail x=252) — 192 > 176 교차 없음
d.arrow([(B1_X + B1_W, 480), (252, 480), (252, 192), (B2_X + 12, 192)], INFO, "info", 1.5)

# 3a: Filter · Dispatcher -> Trigger 1 규칙 참조 (점선, 56px)
d.arrow([(B2_CX, 308), (B2_CX, 364)], ACC, "acc", 1.4, dash="4 3")
# 3b: Filter · Dispatcher -> Trigger 2 규칙 참조 (점선, rail x=324)
d.arrow([(B2_X + 12, 290), (324, 290), (324, 484), (B2_X, 484)], ACC, "acc", 1.4, dash="4 3")

# 4a: Filter · Dispatcher -> ksvc order-worker (직접 호출, rail x=628, Prefer: reply)
d.arrow([(544, 308), (544, 332), (628, 332), (628, 396), (B3_X, 396)], OK, "ok", 1.5)
# 4b: Filter · Dispatcher -> ksvc audit-logger (직접 호출, rail x=608, Prefer: reply)
d.arrow([(516, 308), (516, 348), (608, 348), (608, 484), (B3_X, 484)], OK, "ok", 1.5)

# 5: ksvc order-worker -> Filter · Dispatcher (HTTP 200 응답 반환 — 아웃바운드 호출 아님)
d.arrow([(B3_CX, 364), (B3_CX, 296), (B2_X + B2_W - 12, 296)], WARN, "warn", 1.5, dash="4 3")

# 6: Filter · Dispatcher -> Broker Ingress (KNATIVE EVENT MESH 내부 재유입, rail x=592)
d.arrow([(B2_X + B2_W - 12, 280), (592, 280), (592, 184), (B2_X + B2_W - 12, 184)], WARN, "warn", 1.5, dash="4 3")

# 3) Zone 1 노드 (생산자 + Event Source)
d.box(B1_X, 128, B1_W, 48, PAPER2, RULE, 1.0)
d.t(B1_CX, 148, "시작: Kafka orders", 13, INK, KR, "middle", 600)
d.t(B1_CX, 166, "주문 JSON 발행", 13, MUTED, KR, "middle", 400)

d.tone(B1_X, 228, B1_W, 56, INFO, r=6, op="14", sw=1.2)
d.t(B1_CX, 250, "KafkaSource", 13, INFO, MONO, "middle", 600)
d.t(B1_CX, 270, "dev.knative.kafka.event", 11, MUTED, MONO, "middle", 400)

d.box(B1_X, 352, B1_W, 48, PAPER2, RULE, 1.0)
d.t(B1_CX, 372, "시작: K8s API Server", 13, INK, KR, "middle", 600)
d.t(B1_CX, 390, "Pod · Event 변경", 13, MUTED, KR, "middle", 400)

d.tone(B1_X, 452, B1_W, 56, INFO, r=6, op="14", sw=1.2)
d.t(B1_CX, 474, "ApiServerSource", 13, INFO, MONO, "middle", 600)
d.t(B1_CX, 494, "CloudEvents v1.0 변환", 13, MUTED, KR, "middle", 400)

# 4) Zone 2 노드 (Broker FOCAL + 내부 3단 화살표 + 점선 Trigger 규칙 카드)
d.tone(B2_X, 124, B2_W, 196, ACC, r=6, op="14", sw=1.6)
d.t(B2_CX, 144, "Broker", 14, ACC, KR, "middle", 600)
d.t(B2_CX, 160, "eventing.knative.dev/v1", 11, MUTED, MONO, "middle", 400)

d.box(B2_X + 12, 168, B2_W - 24, 32, PAPER2, RULE, 0.9, r=4)
d.t(B2_CX, 189, "Ingress · HTTP POST", 13, INK, KR, "middle", 400)

d.box(B2_X + 12, 220, B2_W - 24, 32, PAPER2, RULE, 0.9, r=4)
d.t(B2_CX, 241, "Backing Channel · 버퍼", 13, INK, KR, "middle", 400)

d.box(B2_X + 12, 272, B2_W - 24, 36, PAPER2, RULE, 0.9, r=4)
d.t(B2_CX, 295, "Filter · Dispatcher", 13, INK, KR, "middle", 400)

# Broker 내부 수직 흐름 화살표 (20px, z-order 상자 위)
d.arrow([(B2_CX, 200), (B2_CX, 220)], ACC, "acc", 1.3)
d.arrow([(B2_CX, 252), (B2_CX, 272)], ACC, "acc", 1.3)

# Trigger 선언 규칙 카드 (점선 accent 테두리로 런타임 프록시 홉이 아닌 규칙 참조임을 명시)
d.o.append(
    f'<rect x="{B2_X}" y="364" width="{B2_W}" height="64" rx="6" fill="{ACC}10" stroke="{ACC}" stroke-width="1.1" stroke-dasharray="4 3"/>'
)
d.t(B2_CX, 388, "규칙: order-worker-trigger", 13, INK, KR, "middle", 600)
d.t(B2_CX, 410, "exact type: dev.knative.kafka.event", 10, MUTED, MONO, "middle", 400)

d.o.append(
    f'<rect x="{B2_X}" y="452" width="{B2_W}" height="64" rx="6" fill="{ACC}10" stroke="{ACC}" stroke-width="1.1" stroke-dasharray="4 3"/>'
)
d.t(B2_CX, 476, "Trigger 규칙: audit-trigger", 13, INK, KR, "middle", 600)
d.t(B2_CX, 498, "prefix type: dev.knative.apiserver.", 10, MUTED, MONO, "middle", 400)

# 5) Zone 3 노드 (Scale-to-Zero ksvc — Compute 역할 OK 단일 통일)
d.tone(B3_X, 364, B3_W, 64, OK, r=6, op="14", sw=1.2)
d.t(B3_CX, 388, "ksvc: order-worker", 13, OK, MONO, "middle", 600)
d.t(B3_CX, 410, "Activator 0→1 · 1→N KPA", 13, MUTED, KR, "middle", 400)

d.tone(B3_X, 452, B3_W, 64, OK, r=6, op="14", sw=1.2)
d.t(B3_CX, 476, "ksvc: audit-logger", 13, OK, MONO, "middle", 600)
d.t(B3_CX, 498, "202 빈 응답 · 종료", 13, MUTED, KR, "middle", 400)

# 6) 화살표 번호·흐름 라벨 (존 테두리·선 겹침 0)
d.t(B1_CX + 10, 206, "1a 소비", 13, INFO, KR, "start", 600)
d.t(B1_CX + 10, 430, "1b Watch", 13, INFO, KR, "start", 600)
d.t(262, 164, "2a CE POST", 11, INFO, MONO, "middle", 600)
d.t(258, 338, "2b CE", 11, INFO, MONO, "start", 600)
d.t(B2_CX - 10, 344, "3a 평가", 13, ACC, KR, "end", 600)
d.t(330, 344, "3b 평가", 13, ACC, KR, "start", 600)
d.t(716, 384, "4a Prefer: reply", 11, OK, MONO, "middle", 600)
d.t(716, 472, "4b Prefer: reply", 11, OK, MONO, "middle", 600)
d.t(716, 284, "5 200 Reply", 11, WARN, MONO, "middle", 600)
d.t(B3_CX, 284, "ce-type: order.processed", 11, WARN, MONO, "middle", 400)
d.t(600, 236, "6 재유입", 13, WARN, KR, "start", 600)

# 7) 범례
d.legend(
    LEG_Y,
    [
        ("Event Source", INFO),
        ("Broker · Trigger 규칙", ACC),
        ("Scale-to-Zero ksvc", OK),
        ("Reply 응답·재유입", WARN),
    ],
)

out = d.save(str(ASSETS / "02-01.eventing-broker-trigger-arch.svg"))
print(f"saved: {out}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 클라이언트·코어 쓰기·이벤트 스트림/앱 검증 워커·외부 LLM 게이트웨이·읽기/알림 경계와 번호 화살표 흐름
"""이벤트 기반 비동기 LLM 통합 파이프라인 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 676
LEG_Y = 628
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_node(d, x, y, w, h, title, l1, l2=None, col=INFO, focal=False):
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col in (WARN, BAD):
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.1)
        t_col = col
    elif col == OK:
        d.box(x, y, w, h, fill=PAPER2, stroke=OK, sw=1.1, r=6)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
        t_col = INK

    if l2:
        d.t(cx, y + 20, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + 38, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
        d.t(cx, y + 56, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")
    else:
        d.t(cx, y + 22, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + 44, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")


d = D(
    W,
    H,
    "ARCHITECTURE · ASYNC LLM INTEGRATION PIPELINE",
    "이벤트 기반 비동기 LLM 통합 파이프라인 구조",
    "클라이언트의 POST /products 요청이 Core Service에서 202 Accepted(PENDING_ENRICHMENT)로 즉시 응답되고 DB에 상품·보강 상태·Outbox 행이 단일 커밋(예시 15ms)된다. "
    "Outbox Relay·CDC가 ProductCreated 이벤트를 Kafka 토픽으로 발행하면 KEDA가 Consumer Lag 기반으로 Scale-to-Zero LLM 보강 워커를 maxReplicaCount 한도 안에서 확장한다. "
    "워커는 해시 캐시 조회와 CAS 선점 뒤 LLM 게이트웨이(토큰 버킷·일일 예산·지출한도400 서킷)를 거쳐 외부·사내 LLM(예시 p95 8s)을 호출하고 응답을 돌려받아, "
    "앱 경계에서 직접 스키마 재검증과 새니타이즈를 수행한다. 통과 결과는 상태·결과 저장소(COMPLETED)와 알림·스트림 서버(SSE·WebSocket) 또는 폴링으로 전달하며, "
    "지출 한도 400을 제외한 컨텍스트 초과·안전 거부·스키마 파손은 DLQ 격리 큐로 분리한다.",
    lead="동기 HTTP 쓰기와 장시간 LLM 추론을 Outbox·Kafka·Scale-to-Zero 워커로 분리하고 앱 검증·예산·DLQ로 보호합니다",
)

# 시작 요청 트리거
d.t(16, 98, "시작: POST /products · 상품 등록", 13, INFO, KR, "start", 600)

# 1. 4개 실행 경계 구획 (z-order: zones -> arrows -> nodes)
# 클라이언트(외부 주체)는 Zone 4 바깥 상단(y=384..444)에 독립 배치
d.zone(84, 116, 220, 208, "코어 쓰기 경계", size=13, c=MUTED)
d.zone(384, 116, 600, 208, "이벤트 스트림·워커 경계", size=13, c=MUTED)
d.zone(540, 440, 444, 160, "LLM 게이트웨이 경계", size=13, c=MUTED)
d.zone(84, 496, 384, 104, "읽기·알림 경계", size=13, c=MUTED)

# 2. 직각 화살표 (z-order: 노드보다 먼저)
# 1: 클라이언트 -> Core Service (좌측 빈 복도 x=40 통과)
d.arrow([(96, 412), (40, 412), (40, 172), (96, 172)], INFO, "info", 1.5)
d.t(52, 356, "1 POST /products (202)", 12, INFO, MONO, "start", 600)

# 2: Core Service -> DB + Outbox
d.arrow([(194, 204), (194, 248)], INFO, "info", 1.5)
d.t(206, 230, "2 단일 커밋", 13, INFO, KR, "start", 600)

# 3: DB + Outbox -> Kafka 토픽 (x=292..392, 복도 304..384 중앙 344)
d.arrow([(292, 280), (392, 280)], INFO, "info", 1.5)
d.t(344, 266, "3 Relay·CDC", 11, INFO, MONO, "middle", 600)

# Lag 수집 (dashed): Kafka -> KEDA
d.arrow([(450, 248), (450, 172), (564, 172)], WARN, "warn", 1.3, "4 3")
d.t(504, 158, "Lag 수집", 13, WARN, KR, "middle", 600)

# 0<->N 제어 (dashed): KEDA -> LLM 보강 워커
d.arrow([(664, 204), (664, 248)], WARN, "warn", 1.3, "4 3")
d.t(674, 230, "0↔N 제어", 13, WARN, KR, "start", 600)

# 4: Kafka -> LLM 보강 워커 (Focal 진입, x=508..564)
d.arrow([(508, 280), (564, 280)], ACC, "acc", 1.7)
d.t(536, 266, "4 소비", 13, ACC, KR, "middle", 600)

# 5a: LLM 보강 워커 -> LLM 게이트웨이 (x=692: Zone 3 타이틀 x=552..676 오른쪽 통과)
d.arrow([(692, 312), (692, 480)], ACC, "acc", 1.7)
d.t(680, 396, "5a 요청", 13, ACC, KR, "end", 600)

# 5b: LLM 게이트웨이 <-> 외부·사내 LLM (x=752..816, 간격 64px)
d.arrow([(752, 504), (816, 504)], WARN, "warn", 1.5)
d.arrow([(816, 532), (752, 532)], WARN, "warn", 1.3, "4 3")
d.t(784, 490, "5b 추론", 13, WARN, KR, "middle", 600)

# 5c: LLM 게이트웨이 -> LLM 보강 워커 응답 반환 (x=736: 타이틀 오른쪽 통과)
d.arrow([(736, 480), (736, 312)], WARN, "warn", 1.4, "4 3")
d.t(748, 396, "5c 응답 반환", 13, WARN, KR, "start", 600)

# 6a: LLM 보강 워커(앱 검증 통과) -> 상태·결과 저장소 (중앙 복도 x=504 통과)
d.arrow([(604, 312), (604, 360), (504, 360), (504, 554), (456, 554)], OK, "ok", 1.6)
d.t(504, 346, "6a 검증 통과·반영", 13, OK, KR, "middle", 600)

# 6b: LLM 보강 워커(비일시 실패) -> DLQ 격리 큐 (x=764..824, 간격 60px)
d.arrow([(764, 280), (824, 280)], BAD, "bad", 1.5)
d.t(794, 266, "6b 격리", 13, BAD, KR, "middle", 600)

# 7: 상태·결과 저장소 -> 알림·스트림 서버 (x=296..252)
d.arrow([(296, 554), (252, 554)], OK, "ok", 1.5)
d.t(274, 540, "7 통지", 13, OK, KR, "middle", 600)

# 8a: 알림·스트림 서버 -> 클라이언트 (x=216: Zone 4 타이틀 x=96..196 오른쪽 통과)
d.arrow([(216, 524), (216, 444)], OK, "ok", 1.5)
d.t(226, 474, "8a SSE·WS 푸시", 13, OK, KR, "start", 600)

# 8b: 클라이언트 -> 상태·결과 저장소 (상태 폴링, dashed, x=372)
d.arrow([(372, 444), (372, 524)], INFO, "info", 1.3, "4 3")
d.t(382, 474, "8b 상태 폴링", 13, INFO, KR, "start", 600)

# 3. 컴포넌트 노드 (z-order: 최상단)
# Zone 1
draw_node(d, 96, 140, 196, 64, "Core Service", "POST /products → 202", "PENDING_ENRICHMENT", INFO)
draw_node(d, 96, 248, 196, 64, "DB + Outbox", "단일 커밋 (예시 15ms)", "products·상태·Outbox", INFO)

# Zone 2
draw_node(d, 392, 248, 116, 64, "Kafka 토픽", "product.events", "Consumer Lag", INFO)
draw_node(d, 564, 140, 200, 64, "KEDA ScaledObject", "Lag 기반 0↔N 확장", "maxReplicaCount 상한", WARN)
draw_node(d, 564, 248, 200, 64, "LLM 보강 워커", "해시·CAS · 앱 재검증", "새니타이즈 · 분기 제어", ACC, focal=True)
draw_node(d, 824, 248, 148, 64, "DLQ 격리 큐", "product.dlq", "초과·거부(한도제외)", BAD)

# Zone 3
draw_node(d, 552, 480, 200, 76, "LLM 게이트웨이", "토큰 버킷 · 일일 예산", "예산·지출한도400 서킷", WARN)
draw_node(d, 816, 480, 156, 76, "외부·사내 LLM", "예시 p95 8s · 429", "Structured Output", WARN)

# 외부 클라이언트 (Zone 4 바깥)
draw_node(d, 96, 384, 360, 60, "클라이언트 (판매자 화면)", "202 수신 · 완료 후 설명 갱신", None, INFO)

# Zone 4
draw_node(d, 96, 524, 156, 64, "알림·스트림 서버", "SSE · WebSocket", None, OK)
draw_node(d, 296, 524, 160, 64, "상태·결과 저장소", "DB(상태) · 해시 캐시", "COMPLETED · 폴백", OK)

d.legend(
    LEG_Y,
    [
        ("클라이언트·코어·Kafka", INFO),
        ("보강 워커·앱 검증 (핵심)", ACC),
        ("배압·게이트웨이·LLM", WARN),
        ("저장·실시간 전달", OK),
        ("DLQ 격리", BAD),
    ],
)

out = ASSETS / "01-02.async-llm-pipeline-arch.svg"
d.save(str(out))
print("wrote", out.name)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""OpenFeign 실무 통합 호출 체인과 실패 분기 아키텍처 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import sys

sys.path.insert(0, ".")
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 476
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "SPRING CLOUD OPENFEIGN · INTEGRATION",
    "OpenFeign 실무 통합 호출 체인과 실패 분기",
    "호출처가 @FeignClient 메서드를 호출하면 바깥의 Circuit Breaker가 슬라이딩 윈도 실패율·느린 호출률 임계와 기본 1초 TimeLimiter를 감시하고, 내부 별도 스레드에서 RequestInterceptor가 논리 서비스명 요청을 가공한 뒤 LoadBalancer(FeignBlockingLoadBalancerClient)가 discovery로 인스턴스를 골라 LoadBalancerFeignRequestTransformer를 거쳐 대상 서비스로 보낸다. 실패·OPEN·1초 초과 시 저위험 읽기만 자리표시자나 오래됨 시각 캐시로 제한 대체하고, 운영·제어 경로는 fallbackFactory 예외 전파 또는 NoFallbackAvailableException으로 Fail-Closed 차단한다.",
    lead="Circuit Breaker가 바깥을 감싸고, 내부 별도 스레드에서 RequestInterceptor 뒤 LoadBalancer가 인스턴스를 고릅니다",
)

# 1) 실행 경계 존 (z-order: zone -> arrows -> boxes)
d.zone(388, 112, 388, 144, "서킷 내부 실행 · 별도 스레드", size=12, c=MUTED)

# 2) 상단 메인 호출 화살표 (1 -> 2 -> 3 -> 4) 및 복귀 루프
Y_BOX, H_BOX = 148, 92
Y_MID = Y_BOX + H_BOX // 2  # 194

# OPEN -> HALF_OPEN 시험 복귀 루프 (Box 1 상단)
d.arrow([(308, Y_BOX), (308, 120), (224, 120), (224, Y_BOX - 2)], c=MUTED, m="ar", sw=1.2, dash="4 3")
d.t(266, 108, "OPEN → HALF_OPEN 시험 복귀", 12, MUTED, KR)

# 1: 호출처 -> Circuit Breaker
d.arrow([(144, Y_MID), (174, Y_MID)], c=ACC, m="acc", sw=1.6)
d.t(160, Y_MID - 12, "1", 12, ACC, MONO, weight=700)

# 2: Circuit Breaker -> RequestInterceptor
d.arrow([(356, Y_MID), (398, Y_MID)], c=INFO, m="info", sw=1.5)
d.t(370, Y_MID - 12, "2", 12, INFO, MONO, weight=700)

# 3: RequestInterceptor -> LoadBalancer
d.arrow([(560, Y_MID), (586, Y_MID)], c=INFO, m="info", sw=1.5)
d.t(574, Y_MID - 12, "3", 12, INFO, MONO, weight=700)

# 4: LoadBalancer -> 대상 서비스
d.arrow([(764, Y_MID), (798, Y_MID)], c=OK, m="ok", sw=1.5)
d.t(786, Y_MID - 12, "4", 12, OK, MONO, weight=700)

# 3) 실패 · OPEN · 1초 초과 분기 화살표 (교차 없는 2갈래 직각 경로)
Y_ROW2, H_ROW2 = 316, 96
d.t(232, 268, "실패 · OPEN · 1초 초과", 12, MUTED, KR, anchor="end")

# 5a: 저위험 읽기 (WARN)
d.arrow([(244, Y_BOX + H_BOX), (244, 288), (468, 288), (468, Y_ROW2 - 2)], c=WARN, m="warn", sw=1.5)
d.t(480, 306, "5a", 11, WARN, MONO, anchor="start", weight=700)

# 5b: 운영·제어 Fail-Closed (BAD)
d.arrow([(296, Y_BOX + H_BOX), (296, 272), (764, 272), (764, Y_ROW2 - 2)], c=BAD, m="bad", sw=1.5)
d.t(776, 298, "5b", 11, BAD, MONO, anchor="start", weight=700)

# 4) 상단 노드 상자 (5개)
# 시작: 호출처
d.box(20, Y_BOX, 124, H_BOX, PAPER2, RULE, sw=1.0)
d.t(82, Y_BOX + 36, "시작: 호출처", 13, INK, KR, weight=600)
d.t(82, Y_BOX + 60, "@FeignClient", 12, MUTED, MONO)

# Circuit Breaker (focal 1곳)
d.tone(176, Y_BOX, 180, H_BOX, ACC, r=6, op="14", sw=1.4)
d.t(266, Y_BOX + 28, "Circuit Breaker", 13, ACC, MONO, weight=700)
d.t(266, Y_BOX + 52, "실패율·느린 호출 임계", 12, INK, KR)
d.t(266, Y_BOX + 74, "TimeLimiter 기본 1초", 12, MUTED, KR)

# RequestInterceptor
d.tone(400, Y_BOX, 160, H_BOX, INFO, r=6, op="12", sw=1.1)
d.t(480, Y_BOX + 28, "RequestInterceptor", 12, INFO, MONO, weight=600)
d.t(480, Y_BOX + 52, "논리 서비스명 URL", 12, INK, KR)
d.t(480, Y_BOX + 74, "선택 호스트 미확정", 12, MUTED, KR)

# LoadBalancer
d.tone(588, Y_BOX, 176, H_BOX, INFO, r=6, op="12", sw=1.1)
d.t(676, Y_BOX + 28, "LoadBalancer", 13, INFO, MONO, weight=600)
d.t(676, Y_BOX + 52, "discovery 인스턴스 선택", 12, INK, KR)
d.t(676, Y_BOX + 74, "RequestTransformer", 11, MUTED, MONO)

# 대상 서비스
d.tone(800, Y_BOX, 100, H_BOX, OK, r=6, op="14", sw=1.2)
d.t(850, Y_BOX + 28, "대상 서비스", 13, OK, KR, weight=600)
d.t(850, Y_BOX + 52, "실제 IP·포트", 12, INK, KR)
d.t(850, Y_BOX + 74, "HTTP 응답", 12, MUTED, KR)

# 5) 하단 카드 (의존성 + 실패 분기 2갈래)
# 필수 starter 의존성
d.box(20, Y_ROW2, 288, H_ROW2, PAPER2, RULE, sw=1.0)
d.t(32, Y_ROW2 + 22, "spring-cloud-starter-*", 12, INK, MONO, anchor="start", weight=600)
d.t(32, Y_ROW2 + 44, "openfeign · circuitbreaker-resilience4j", 11, MUTED, MONO, anchor="start")
d.t(32, Y_ROW2 + 66, "loadbalancer (optional · 직접 추가)", 12, INK, KR, anchor="start")
d.t(32, Y_ROW2 + 86, "discovery 클라이언트 함께 필요", 12, MUTED, KR, anchor="start")

# 5a: 저위험 읽기 · 제한적 대체
d.tone(332, Y_ROW2, 272, H_ROW2, WARN, r=6, op="12", sw=1.2)
d.t(468, Y_ROW2 + 28, "저위험 읽기 · 제한적 대체", 13, WARN, KR, weight=600)
d.t(468, Y_ROW2 + 54, "자리표시자 · 오래됨 시각 캐시", 12, INK, KR)
d.t(468, Y_ROW2 + 78, "빈 목록(0건) 대체 금지", 12, MUTED, KR)

# 5b: 운영·제어 · Fail-Closed
d.tone(628, Y_ROW2, 272, H_ROW2, BAD, r=6, op="12", sw=1.2)
d.t(764, Y_ROW2 + 28, "운영·제어 · Fail-Closed", 13, BAD, KR, weight=600)
d.t(764, Y_ROW2 + 54, "fallbackFactory 예외 전파·차단", 12, INK, KR)
d.t(764, Y_ROW2 + 78, "미지정 시 NoFallbackAvailable", 12, MUTED, KR)

# 6) 범례
d.legend(
    432,
    [
        ("서킷 관문", ACC),
        ("내부 체인", INFO),
        ("대상 응답", OK),
        ("저위험 대체", WARN),
        ("Fail-Closed 차단", BAD),
    ],
)

d.save("01-04.integration.svg")

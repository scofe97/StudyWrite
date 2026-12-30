#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
"""Knative Eventing HTTP 상태 코드별 ACK·백오프 재시도·DeadLetterSink 격리 상태 머신.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D13(D):
    """W=980 에서 lead·legend 한글을 13px(1.33%)로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w = sum(13 if "가" <= ch <= "힣" else 8.0 for ch in lab)
            x += int(w) + 46


W, H = 980, 588
LEG_Y = 540
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_state(d, x, y, w, h, name, l1, l2, col, focal=False):
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, h, ACC, r=8, op="18", sw=1.5)
        t_col = ACC
    else:
        d.tone(x, y, w, h, col, r=8, op="12", sw=1.2)
        t_col = col if col in (OK, WARN, BAD) else INK
    d.t(cx, y + 24, name, 12, t_col, MONO, "middle", 600)
    d.t(cx, y + 48, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 68, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")


def end_dot(d, cx, cy, col):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{col}" stroke-width="1.6"/>')
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{col}"/>')


d = D13(
    W,
    H,
    "STATE MACHINE · DELIVERY RETRY & DEADLETTERSINK",
    "HTTP 응답별 재시도 백오프와 DeadLetterSink 격리 전이",
    "KafkaBroker의 kafka-broker-dispatcher가 필터 통과 CloudEvent를 구독자에게 HTTP POST 전송(DISPATCHED)하면 2xx 수신 시 "
    "COMMITTED로 Kafka 오프셋을 커밋한다. 5xx·404·408·409·429·연결 오류·타임아웃이 발생하고 남은 재시도가 있으면(재시도 횟수<retry) "
    "BACKOFF_WAIT(예: PT1S×2^n, 2·4·8s…)를 거쳐 DISPATCHED로 재전송한다. 마지막 시도까지 실패해 소진되면(재시도 횟수==retry) 추가 대기 없이 "
    "DISPATCHED에서 DLS_FORWARD로 전이하며, 기타 4xx·3xx도 즉시 DLS_FORWARD로 이동한다. DLS_FORWARD는 knativeerrordest(항상)와 "
    "응답 존재 시 knativeerrorcode·knativeerrordata를 첨부해 동일 DeliverySpec 재시도로 전송하고, DLS 2xx면 DLS_COMMITTED, "
    "DLS 미설정 또는 최종 실패 시 로그 후 폐기(DROPPED)된다.",
    lead="KafkaBroker 기준 응답별 커밋·재시도·DLS 격리 전이이며, 재시도 소진 시 DISPATCHED에서 바로 DLS로 보냅니다",
)

# 시작 트리거
d.t(16, 100, "시작: 필터 통과 CloudEvent HTTP POST 전송", 13, INFO, KR, "start", 600)

Y1, H1 = 152, 88
CY1 = Y1 + H1 // 2  # 196
END_X = 952

# 시작 도트 (State Machine Start dot)
d.o.append(f'<circle cx="18" cy="{CY1}" r="6" fill="{INK}"/>')

# 1. 화살표 (z-order: 노드보다 먼저, 모두 직각 경로)
# 1 전송: Start -> DISPATCHED (길이 52px)
d.arrow([(24, CY1), (76, CY1)], INFO, "info", 1.5)
d.t(50, CY1 - 14, "1 전송", 13, INFO, KR, "middle", 600)

# 2 HTTP 2xx ACK: DISPATCHED -> COMMITTED (상단 우회)
d.arrow([(152, Y1), (152, 124), (814, 124), (814, Y1)], OK, "ok", 1.5)
d.t(492, 114, "2 HTTP 2xx (ACK)", 12, OK, MONO, "middle", 600)

# 3a 재시도 가능 실패·연결 오류·타임아웃 [시도<retry]: DISPATCHED -> BACKOFF_WAIT (길이 200px)
d.arrow([(228, 176), (428, 176)], WARN, "warn", 1.5)
d.t(328, 162, "3a 오류·타임아웃 [재시도<retry]", 13, WARN, KR, "middle", 600)
d.t(328, 194, "5xx·404·408·409·429", 11, WARN, MONO, "middle")

# 4 백오프 대기 후 재전송: BACKOFF_WAIT -> DISPATCHED (길이 200px, dashed)
d.arrow([(428, 224), (228, 224)], WARN, "warn", 1.5, "4 3")
d.t(328, 244, "4 백오프 후 재전송", 13, WARN, KR, "middle", 600)

# COMMITTED -> End dot (길이 52px)
d.arrow([(892, CY1), (END_X - 8, CY1)], OK, "ok", 1.5)

# 5a 재시도 소진 [시도==retry]: DISPATCHED -> DLS_FORWARD (내측 직각 경로, 추가 대기 없음)
d.arrow([(196, Y1 + H1), (196, 344), (384, 344)], ACC, "acc", 1.8)
d.t(290, 330, "5a 소진 [재시도==retry]", 13, ACC, KR, "middle", 600)

# 3b 기타 4xx·3xx 즉시 DLS 격리: DISPATCHED -> DLS_FORWARD (외측 직각 경로, 교차 없음)
d.arrow([(120, Y1 + H1), (120, 396), (384, 396)], BAD, "bad", 1.5)
d.t(252, 382, "3b 기타 4xx·3xx", 13, BAD, KR, "middle", 600)

# DLS_FORWARD 자체 동일 DeliverySpec 재시도 루프 (상단 빈 공간 활용)
d.arrow([(536, 320), (536, 284), (456, 284), (456, 320)], ACC, "acc", 1.3, "4 3")
d.t(496, 272, "DLS 동일 DeliverySpec 재시도", 13, ACC, KR, "middle", 600)

# 5b DLS 성공: DLS_FORWARD -> DLS_COMMITTED (길이 128px)
d.arrow([(608, 360), (736, 360)], OK, "ok", 1.5)
d.t(672, 346, "5b DLS 2xx", 12, OK, MONO, "middle", 600)

# DLS_COMMITTED -> End dot (길이 52px)
d.arrow([(892, 360), (END_X - 8, 360)], OK, "ok", 1.5)

# 5c DLS 미설정 또는 최종 실패: DLS_FORWARD -> DROPPED
d.arrow([(496, 416), (496, 472), (736, 472)], BAD, "bad", 1.5)
d.t(616, 458, "5c DLS 미설정·최종 실패", 13, BAD, KR, "middle", 600)

# DROPPED -> End dot (길이 52px)
d.arrow([(892, 472), (END_X - 8, 472)], BAD, "bad", 1.5)

# 2. 상태 상자
draw_state(d, 76, Y1, 152, H1, "DISPATCHED", "구독자 HTTP POST", "timeout 감시", INFO)
draw_state(d, 428, Y1, 180, H1, "BACKOFF_WAIT", "지수 백오프 대기", "예: PT1S×2^n (2·4·8s…)", WARN)
draw_state(d, 736, Y1, 156, H1, "COMMITTED", "HTTP 2xx 수신", "Kafka 오프셋 커밋", OK)

draw_state(d, 384, 320, 224, 96, "DLS_FORWARD", "오류 속성 (dest 필수)", "응답 시 code · data", ACC, focal=True)
draw_state(d, 736, 320, 156, 80, "DLS_COMMITTED", "DLS 격리 완료", "Kafka 오프셋 커밋", OK)
draw_state(d, 736, 432, 156, 80, "DROPPED", "로그 기록 후 폐기", "오프셋 진행 (유실)", BAD)

# 3. 종료 링 도트
end_dot(d, END_X, CY1, OK)
end_dot(d, END_X, 360, OK)
end_dot(d, END_X, 472, BAD)

d.legend(
    LEG_Y,
    [
        ("발송 대기", INFO),
        ("백오프 재시도", WARN),
        ("DLS 격리 (핵심)", ACC),
        ("커밋 완료", OK),
        ("즉시 격리·폐기", BAD),
    ],
)

out = ASSETS / "02-02.delivery-retry-dlq-state.svg"
out.parent.mkdir(parents=True, exist_ok=True)
d.save(str(out))
print("wrote", out.name)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-swimlane
"""InMemoryChannel 기반 기본 MTChannelBasedBroker 대 KafkaBroker 네이티브 데이터 플레인 비교.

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
    """W=1000 에서 lead·legend 한글을 13px(1.30%)로 유지한다."""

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


W, H = 1000, 588
LEG_Y = 540
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_step(d, cx, y, w, h, title, l1, l2, col, focal=False):
    x = cx - w // 2
    if focal:
        d.tone(x, y, w, h, ACC, r=8, op="18", sw=1.5)
        t_col = ACC
    else:
        d.tone(x, y, w, h, col, r=8, op="12", sw=1.2)
        t_col = col if col in (OK, WARN, BAD) else INK
    if has_kr(title):
        t_sz = 13
    else:
        t_sz = 10.5 if len(title) >= 20 else 12
    d.t(cx, y + 24, title, t_sz, t_col, MONO if not has_kr(title) else KR, "middle", 600)
    d.t(cx, y + 48, l1, 13 if has_kr(l1) else 12, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 70, l2, 13 if has_kr(l2) else 12, MUTED, KR if has_kr(l2) else MONO, "middle")


d = D13(
    W,
    H,
    "SWIMLANE · INMEMORYCHANNEL VS KAFKABROKER DATA PLANE",
    "InMemoryChannel 휘발 경로와 KafkaBroker 영속 데이터 플레인 비교",
    "5개 주체 레인(Producer, Broker Receiver, Backing Store, Dispatcher, Subscriber)에서 기본 MTChannelBasedBroker와 "
    "InMemoryChannel 조합(A1~A5)과 KafkaBroker 네이티브 데이터 플레인(B1~B5)을 비교한다. 경로 A는 InMemoryChannel이 "
    "이벤트를 메모리에만 두며, 기본 동기 모드에서는 구독자 전달이 끝난 뒤에야 Producer가 HTTP 202(A5)를 받는다. "
    "디스패처가 도중에 죽으면 남는 기록이 없어 Producer 재전송으로만 복구한다. 경로 B는 kafka-broker-receiver가 Kafka 파티션에 디스크·ISR 복제(acks=all, B3a)를 확인한 뒤 "
    "Producer에 HTTP 202(B3b)를 반환하고 kafka-broker-dispatcher가 구독자 2xx 확인 후 오프셋을 커밋한다.",
    lead="InMemoryChannel은 기록 없이 전달을 마친 뒤 202를 주고, KafkaBroker는 ISR 복제 뒤 바로 202를 줍니다",
)

# 시작 요청 트리거
d.t(16, 98, "시작: Producer CloudEvent POST", 13, INFO, KR, "start", 600)

# 5개 수직 주체 레인 (stride=196, 좌우 여백 10)
LANE_W = 196
LANES = [
    (108, "Producer", "Source · App"),
    (304, "Broker Receiver", "HTTP Ingress"),
    (500, "Backing Store", "Memory vs Disk"),
    (696, "Dispatcher", "Filter · Push"),
    (892, "Subscriber", "ksvc"),
]

# 레인 헤더 및 수직 구분선
for i, (cx, name, sub) in enumerate(LANES):
    x0 = 10 + i * LANE_W
    d.box(x0 + 8, 112, LANE_W - 16, 44, PAPER2, RULE, 1.0, 6)
    d.t(cx, 132, name, 12, INK, MONO, "middle", 600)
    d.t(cx, 148, sub, 11, MUTED, MONO, "middle")
    if i > 0:
        d.line(x0, 160, x0, 524, RULE, 0.8, "4 4")

# 경로 A · 기본 MTChannelBasedBroker + InMemoryChannel
d.t(20, 180, "경로 A · MTChannelBasedBroker + IMC (개발)", 13, BAD, KR, "start", 600)
YA, BH = 192, 84
CYA = YA + BH // 2  # 234
BW = 160

# 경로 A 화살표 (길이 36px, 모두 수평 직각)
a_edges = [
    (188, 224, 206, "A1", WARN, "warn"),
    (384, 420, 402, "A2", BAD, "bad"),
    (580, 616, 598, "A3", WARN, "warn"),
    (776, 812, 794, "A4", WARN, "warn"),
]
for x1, x2, mx, lab, col, mk in a_edges:
    d.arrow([(x1, CYA), (x2, CYA)], col, mk, 1.5)
    d.t(mx, CYA - 12, lab, 12, col, MONO, "middle", 600)

# 경로 A 응답(A5): 기본 동기 모드는 구독자 전달이 끝난 뒤에야 202 가 생산자에게 돌아간다
d.arrow([(892, YA + BH), (892, 300), (108, 300), (108, YA + BH)], BAD, "bad", 1.4, "4 3")
d.box(344, 307, 312, 18, PAPER, PAPER, 0.1, 2)
d.t(500, 320, "A5 전달이 끝난 뒤에야 202 (기본 동기 · 중간 기록 없음)", 13, BAD, KR, "middle", 600)

# 경로 A 단계 상자
draw_step(d, 108, YA, BW, BH, "Producer", "CloudEvent", "HTTP POST", INFO)
draw_step(d, 304, YA, BW, BH, "broker-ingress", "IMC 채널 전달", "디스크 미기록", WARN)
draw_step(d, 500, YA, BW, BH, "InMemoryChannel", "메모리에만 보관", "OOM 시 소실", BAD)
draw_step(d, 696, YA, BW, BH, "imc-dispatcher", "→ broker-filter", "2단 홉", WARN)
draw_step(d, 892, YA, BW, BH, "Subscriber", "HTTP 2xx 응답", "영속 기록 없음", WARN)

# 경로 A / 경로 B 수평 경계선
d.line(16, 340, 984, 340, MUTED, 0.9, "6 4")

# 경로 B · KafkaBroker 네이티브 데이터 플레인
d.t(20, 364, "경로 B · KafkaBroker 네이티브 (운영)", 13, OK, KR, "start", 600)
YB = 376
CYB = YB + BH // 2  # 418

# 경로 B 화살표 (길이 36px, B2는 focal ACC 인계)
b_edges = [
    (188, 224, 206, "B1", INFO, "info"),
    (384, 420, 402, "B2", ACC, "acc"),
    (580, 616, 598, "B4", OK, "ok"),
    (776, 812, 794, "B5", OK, "ok"),
]
for x1, x2, mx, lab, col, mk in b_edges:
    sw = 1.8 if col == ACC else 1.5
    d.arrow([(x1, CYB), (x2, CYB)], col, mk, sw)
    d.t(mx, CYB - 12, lab, 12, col, MONO, "middle", 600)

# 경로 B 2단 응답: Kafka->수신기 ISR 복제 ACK(B3a), 수신기->생산자 HTTP 202(B3b)
d.arrow([(500, YB + BH), (500, 488), (336, 488), (336, YB + BH)], OK, "ok", 1.5, "4 3")
d.t(418, 510, "B3a ISR 복제 ACK", 13, OK, KR, "middle", 600)
d.arrow([(272, YB + BH), (272, 488), (108, 488), (108, YB + BH)], OK, "ok", 1.5, "4 3")
d.t(190, 510, "B3b 202 (영속)", 13, OK, KR, "middle", 600)

# 경로 B 단계 상자
draw_step(d, 108, YB, BW, BH, "Producer", "CloudEvent", "HTTP POST", INFO)
draw_step(d, 304, YB, BW, BH, "kafka-broker-receiver", "Kafka 직접 쓰기", "채널 홉 제거", ACC, focal=True)
draw_step(d, 500, YB, BW, BH, "Kafka Partition", "디스크·ISR 복제", "acks=all 완료", OK)
draw_step(d, 696, YB, BW, BH, "kafka-broker-dispatcher", "필터 · 재시도", "성공 후 커밋", OK)
draw_step(d, 892, YB, BW, BH, "Subscriber", "HTTP 2xx 응답", "재처리 복구", OK)

d.legend(
    LEG_Y,
    [
        ("이벤트 발행", INFO),
        ("직접 쓰기 (핵심)", ACC),
        ("추가 홉", WARN),
        ("비영속 구간", BAD),
        ("영속·복구 경로", OK),
    ],
)

out = ASSETS / "02-02.imc-vs-kafka-broker-swimlane.svg"
out.parent.mkdir(parents=True, exist_ok=True)
d.save(str(out))
print("wrote", out.name)

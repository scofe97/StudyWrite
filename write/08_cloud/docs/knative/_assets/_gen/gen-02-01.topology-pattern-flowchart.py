#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""Knative Eventing 배선 토폴로지 선택 플로우차트.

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

W, H = 960, 764
LEG_Y = 716
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

CX = 220
D_RX, D_RY = 164, 48
RES_X, RES_W, RES_H = 560, 372, 72

# 주요 중심 y 좌표 (4의 배수, 수직 화살표 48px 통일)
Y_START_TOP, START_H = 96, 40
Y_D1 = 232   # 136 + 48 + 48
Y_D2 = 376   # 280 + 48 + 48
Y_D3 = 520   # 424 + 48 + 48
Y_R4 = 648   # 하단 Channel + Subscription 중심

d = D(
    W,
    H,
    eyebrow="KNATIVE EVENTING · TOPOLOGY DECISION FLOWCHART",
    title="요구사항별 Knative Eventing 배선 토폴로지 선택",
    desc="다중 소비자·버퍼·필터 여부, 속성 필터링과 Reply 재유입, 순차·분기 파이프라인 여부에 따라 Source→Sink, Broker+Trigger, Sequence/Parallel, Channel+Subscription을 고르는 결정 흐름도",
    lead="다중 소비자·버퍼 여부 → 속성 필터·Reply 재유입 → 고정 순차·분기 순으로 최소 복잡도 토폴로지를 고릅니다",
)


def diamond(cx, cy, rx, ry):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>'
    )


def result_box(y_cy, title, sub, color, focal=False):
    y0 = y_cy - RES_H // 2
    sw = 1.6 if focal else 1.2
    op = "18" if focal else "14"
    d.tone(RES_X, y0, RES_W, RES_H, color, r=6, op=op, sw=sw)
    d.t(RES_X + RES_W // 2, y0 + 28, title, 14, color if focal else INK, KR, "middle", 600)
    d.t(RES_X + RES_W // 2, y0 + 52, sub, 13, MUTED, KR, "middle", 400)


# 1) 화살표 먼저 배치 (z-order: bg -> arrows -> nodes -> labels)
d.arrow([(CX, Y_START_TOP + START_H), (CX, Y_D1 - D_RY)], MUTED, "ar", 1.4)
d.arrow([(CX + D_RX, Y_D1), (RES_X, Y_D1)], OK, "ok", 1.5)
d.arrow([(CX, Y_D1 + D_RY), (CX, Y_D2 - D_RY)], MUTED, "ar", 1.4)
d.arrow([(CX + D_RX, Y_D2), (RES_X, Y_D2)], ACC, "acc", 1.6)
d.arrow([(CX, Y_D2 + D_RY), (CX, Y_D3 - D_RY)], MUTED, "ar", 1.4)
d.arrow([(CX + D_RX, Y_D3), (RES_X, Y_D3)], WARN, "warn", 1.5)
d.arrow([(CX, Y_D3 + D_RY), (CX, Y_R4), (RES_X, Y_R4)], INFO, "info", 1.5)

# 2) 노드 (시작 타원 · 결정 다이아몬드 3개 · 결과 사각형 4개)
d.box(CX - 120, Y_START_TOP, 240, START_H, PAPER2, MUTED, 1.1, r=20)
d.t(CX, Y_START_TOP + 25, "시작: 이벤트 배선 요구", 13, INK, KR, "middle", 600)

diamond(CX, Y_D1, D_RX, D_RY)
d.t(CX, Y_D1 - 6, "소비자 2+ 또는 버퍼·필터?", 13, INK, KR, "middle", 600)
d.t(CX, Y_D1 + 14, "팬아웃 · 내구성 · 필터", 13, MUTED, KR, "middle", 400)

diamond(CX, Y_D2, D_RX, D_RY)
d.t(CX, Y_D2 - 6, "속성 필터 또는 Reply 재유입?", 13, INK, KR, "middle", 600)
d.t(CX, Y_D2 + 14, "ce-type · CESQL 라우팅", 13, MUTED, KR, "middle", 400)

diamond(CX, Y_D3, D_RX, D_RY)
d.t(CX, Y_D3 - 6, "고정 순차 · 병렬 분기?", 13, INK, KR, "middle", 600)
d.t(CX, Y_D3 + 14, "다단계 변환 파이프라인", 13, MUTED, KR, "middle", 400)

result_box(Y_D1, "Source → Sink 직접 연결", "1:1 HTTP 푸시 · 최소 홉 · 중간 버퍼 없음", OK)
result_box(Y_D2, "Broker + Trigger (이벤트 메시)", "exact · prefix · CESQL 필터 · Reply 재유입", ACC, focal=True)
result_box(Y_D3, "Sequence / Parallel", "flows.knative.dev/v1 · 내부 Channel 배선", WARN)
result_box(Y_R4, "Channel + Subscription", "무필터 전량 팬아웃 · spec.reply 명시 지정", INFO)

# 3) 화살표 번호·분기 라벨 (가로 선 위 12px, 세로 선 우측 start 정렬)
MID_X = (CX + D_RX + RES_X) // 2  # 472
d.t(CX + 12, Y_START_TOP + START_H + 28, "1 배선 범위 판단", 13, MUTED, KR, "start", 400)
d.t(MID_X, Y_D1 - 12, "1a 아니오 (단순 1:1)", 13, OK, KR, "middle", 600)
d.t(CX + 12, Y_D1 + D_RY + 28, "1b 예 (팬아웃·버퍼·필터)", 13, MUTED, KR, "start", 400)
d.t(MID_X, Y_D2 - 12, "2a 예 (동적 라우팅)", 13, ACC, KR, "middle", 600)
d.t(CX + 12, Y_D2 + D_RY + 28, "2b 아니오 (고정 배관)", 13, MUTED, KR, "start", 400)
d.t(MID_X, Y_D3 - 12, "3a 예 (순차 · 분기)", 13, WARN, KR, "middle", 600)
d.t(390, Y_R4 - 12, "3b 아니오 (단순 팬아웃)", 13, INFO, KR, "middle", 600)

# 4) 범례 (위아래 결과 노드 순서와 일치)
d.legend(
    LEG_Y,
    [
        ("직접 연결", OK),
        ("Broker 메시", ACC),
        ("Sequence/Parallel (Flow)", WARN),
        ("Channel 팬아웃", INFO),
    ],
)

out = d.save(str(ASSETS / "02-01.topology-pattern-flowchart.svg"))
print(f"saved: {out}")

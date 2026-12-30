#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""로컬 메모리 기반 속도 제한과 전역 gRPC RLS + Redis 속도 제한 경로 비교 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 688
LEG_Y = 640
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-09 · RATE LIMIT TOPOLOGIES",
    "로컬 메모리 대 전역 gRPC RLS 속도 제한 경로",
    "시작 요청(HTTP API)이 유입될 때 상단 로컬 경로(A1~A3)는 Nginx shm·HAProxy stick-table(단독)·Envoy 로컬 누출/토큰 버킷으로 "
    "외부 네트워크 왕복(0 RTT) 없이 통과하거나 429(Nginx 503 · HAProxy 403 주의)로 거부하고, 하단 전역 경로(B1~B6)는 Envoy ratelimit 필터가 "
    "외부 gRPC RLS와 Redis 클러스터에 질의·응답해 전역 한도를 적용하며 장애 시 점선 fail-open(통과) 또는 fail-closed(500)로 갈라지는 구조.",
    lead="시작: HTTP API 요청 유입 시 로컬 인스턴스 처리(A1~A3)와 전역 gRPC RLS + Redis 조회(B1~B6) 경로 대조",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 13
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="22" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 21, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


def node(x, y, w, h, title, sub, stroke=RULE, fill=PAPER2, sw=1.1, title_c=INK):
    d.box(x, y, w, h, fill, stroke, sw)
    t_kr = is_kr(title)
    s_kr = is_kr(sub)
    d.t(x + w / 2, y + 24, title, 13, title_c, KR if t_kr else MONO, "middle", 600)
    d.t(x + w / 2, y + 46, sub, 13 if s_kr else 11, MUTED, KR if s_kr else MONO, "middle")


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    sz = 13 if is_kr(txt) else 12
    lw = round(text_w(txt, sz) + 8)
    if anchor == "middle":
        rx = x - lw / 2
    elif anchor == "start":
        rx = x - 4
    else:
        rx = x - lw + 4
    d.o.append(f'<rect x="{rx}" y="{y - 13}" width="{lw}" height="18" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, anchor, 600)


# 1. Zones (z-order: bg -> zones -> arrows -> nodes -> labels -> legend)
zone(196, 96, 748, 224, "A · LOCAL (인스턴스 메모리 · 0 RTT)", MUTED)
zone(196, 336, 748, 284, "B · GLOBAL (외부 gRPC RLS + Redis)", MUTED)

# 2. Orthogonal connectors (all axis-aligned; dashed reserved strictly for fail-open)
# Client -> Track A & Track B
d.arrow([(144, 304), (168, 304), (168, 168), (216, 168)], INFO, "info", 1.5)
d.arrow([(168, 304), (168, 412), (216, 412)], INFO, "info", 1.5)

# Track A internal arrows
d.arrow([(340, 196), (340, 232)], INFO, "info", 1.3)
d.arrow([(468, 160), (672, 160)], OK, "ok", 1.6)
d.arrow([(468, 184), (516, 184), (516, 268), (672, 268)], BAD, "bad", 1.5)

# Track B internal arrows
d.arrow([(268, 444), (268, 536)], WARN, "warn", 1.5)
d.arrow([(348, 536), (348, 444)], WARN, "warn", 1.5)
d.arrow([(396, 556), (480, 556)], INFO, "info", 1.4)
d.arrow([(480, 580), (396, 580)], INFO, "info", 1.4)
d.arrow([(468, 396), (672, 396)], OK, "ok", 1.6)
d.arrow([(468, 428), (672, 428)], WARN, "warn", 1.5, dash="4 3")
d.arrow([(444, 444), (444, 488), (802, 488), (802, 536)], BAD, "bad", 1.5)

# 3. Nodes
# Entry client
node(16, 272, 128, 64, "시작: HTTP", "API 요청 유입", stroke=INFO, sw=1.2)

# Track A nodes
node(216, 136, 252, 60, "로컬 프록시", "Nginx · HAProxy · Envoy", stroke=INFO, sw=1.1)
d.box(216, 232, 252, 72, PAPER2, INFO, 1.0)
d.t(342, 252, "로컬 메모리 상태", 13, INK, KR, "middle", 600)
d.t(342, 272, "shm · stick-table(단독)", 13, MUTED, KR, "middle")
d.t(342, 292, "누출 / 토큰 버킷", 13, MUTED, KR, "middle")

node(672, 136, 260, 60, "업스트림 백엔드", "통과 · 네트워크 0 RTT", stroke=OK, sw=1.1)
d.tone(672, 232, 260, 72, BAD, r=6, op="14", sw=1.1)
d.t(802, 260, "429 즉시 거부", 13, BAD, KR, "middle", 600)
d.t(802, 284, "Nginx 503 · HAProxy 403 주의", 13, MUTED, KR, "middle")

# Track B nodes (FOCAL = 1 box ONLY: Envoy ratelimit filter decision point)
d.tone(216, 380, 252, 64, ACC, r=6, op="14", sw=1.5)
d.t(342, 404, "Envoy ratelimit 필터", 13, ACC, KR, "middle", 600)
d.t(342, 426, "timeout 20ms · 장애 분기", 13, INK, KR, "middle")

node(672, 380, 260, 64, "업스트림 백엔드", "허용 · fail-open 우회", stroke=OK, sw=1.1)
node(216, 536, 180, 64, "Global gRPC RLS", "전역 정책 판정", stroke=WARN, sw=1.1)
node(480, 536, 172, 64, "Redis 클러스터", "전역 카운터 공유", stroke=INFO, sw=1.1)

d.tone(672, 536, 260, 64, BAD, r=6, op="14", sw=1.1)
d.t(802, 560, "429 / 500 차단", 13, BAD, KR, "middle", 600)
d.t(802, 582, "초과 429 · 장애 500", 13, MUTED, KR, "middle")

# 4. Connector labels (clear of boxes, lines, and zone borders)
alabel(156, 216, "A1", INFO, anchor="end")
alabel(156, 388, "B1", INFO, anchor="end")

alabel(324, 218, "조회", INFO, anchor="end")
alabel(570, 148, "A2 통과 (0 RTT)", OK)
alabel(594, 256, "A3 한도 초과", BAD)

alabel(256, 492, "B2 질의", WARN, anchor="end")
alabel(360, 514, "B4 판정", WARN, anchor="start")
alabel(438, 544, "B3 왕복", INFO)
alabel(570, 384, "B5 허용", OK)
alabel(570, 448, "B5' 장애 fail-open", WARN)
alabel(632, 476, "B6 초과 429 · 장애 500", BAD)

# 5. Legend
d.legend(
    LEG_Y,
    [
        ("요청·상태", INFO),
        ("전역 분기", ACC),
        ("통과", OK),
        ("원격·점선 우회", WARN),
        ("차단", BAD),
    ],
)

out_path = ASSETS / "01-09.ratelimit-topologies.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")

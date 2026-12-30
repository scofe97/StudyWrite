#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Knative Scale-to-Zero 0→1 활성화(SKS Proxy)와 여유 용량 확보 후 SKS Serve 직행 전환 시퀀스 도식.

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


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


W, H = 1000, 784
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "SEQUENCE · KNATIVE SCALE-TO-ZERO ACTIVATOR & SKS MODE SWITCH",
    "0→1 Activator 버퍼링과 SKS Serve 직행 전환 시퀀스",
    "파드가 0개인 SKS Proxy 모드에서 Ingress 가 첫 HTTP 요청을 Activator 로 라우팅하면, "
    "Activator 가 요청을 메모리에 홀딩하고 WebSocket 으로 Autoscaler 에 Stat 을 보고하며 Poke 로 즉시 깨운다. "
    "Autoscaler 가 K8s API 로 Deployment 를 0 에서 1 로 기동하고 queue-proxy 가 50ms 프로빙으로 앱 준비를 확인하면, "
    "Activator 가 200ms 프로빙 keep-alive 연결로 홀딩 요청을 전달해 queue-proxy 와 Activator 를 거쳐 타임아웃·큐 한도 안에서 200 OK 를 반환한다. "
    "이후 want > 0 이고 ExcessBurstCapacity >= 0 이 되면 KPA 가 SKS 를 Serve 모드로 전환해 "
    "Ingress 가 Activator 를 우회하고 queue-proxy 로 직행한다.",
    lead="0 파드에서는 Activator 가 첫 요청을 버퍼링해 깨우고, 여유 용량 확보 뒤에는 SKS Serve 로 직행합니다",
)

# 비동기 단방향 Stat 보고용 open arrowhead
d.o.insert(
    d.o.index("</defs>"),
    f'<marker id="open-warn" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="0 0, 8 4, 0 8" fill="none" stroke="{WARN}" stroke-width="1.3"/>'
    f"</marker>",
)

# 5 참여자 레인 좌표 (4의 배수 격자, 간격 196px)
ACTORS = [
    ("ing", "Ingress", "HTTP Router"),
    ("act", "Activator", "Buffer · Throttler"),
    ("qp", "queue-proxy", "Sidecar (Pod)"),
    ("app", "User App", "Container"),
    ("kpa", "Autoscaler", "KPA · SKS"),
]
LANE_W = 148
LANE_H = 44
Y_ACTOR = 96
XS = [108, 304, 500, 696, 892]
LX = {k: x for (k, _, _), x in zip(ACTORS, XS)}
Y_RAIL_TOP = Y_ACTOR + LANE_H + 4   # 144
Y_RAIL_BOT = 708

# 1. Lifelines (dashed)
for k in LX:
    d.line(LX[k], Y_RAIL_TOP, LX[k], Y_RAIL_BOT, RULE, 1.0, "3 5")

# 2. Two chronological phase frames (PHASE 1: SKS Proxy 0->1 / PHASE 2: SKS Serve direct)
FRM_X = 24
FRM_W = 952
P1_Y, P1_H = 188, 328   # 188..516
P2_Y, P2_H = 528, 168   # 528..696
assert FRM_X % 4 == 0 and FRM_W % 4 == 0 and P1_Y % 4 == 0 and P1_H % 4 == 0
assert P2_Y % 4 == 0 and P2_H % 4 == 0

for fy, fh, tag, guard, gcol in [
    (P1_Y, P1_H, "PHASE 1", "[SKS Proxy: 0 Pods·EBC<0]", WARN),
    (P2_Y, P2_H, "PHASE 2", "[SKS Serve: want>0·EBC>=0]", ACC),
]:
    d.o.append(
        f'<rect x="{FRM_X}" y="{fy}" width="{FRM_W}" height="{fh}" rx="4" '
        f'fill="{INK}" fill-opacity="0.03" stroke="{RULE}" stroke-width="1.0"/>'
    )
    d.o.append(
        f'<rect x="{FRM_X}" y="{fy}" width="64" height="18" rx="2" '
        f'fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>'
    )
    d.t(FRM_X + 32, fy + 12, tag, 9, MUTED, MONO, "middle", 600)
    d.t(LX["ing"] + 16, fy + 16, guard, 11, gcol, MONO, "start", 600)

# 3. Activation bars (w=8) — 경계·분할선과 겹치지 않게 분절
ACTS = [
    ("ing", 220, 504),
    ("act", 228, 504),
    ("kpa", 268, 348),
    ("qp",  336, 504),
    ("app", 368, 504),
    ("kpa", 556, 584),
    ("ing", 564, 684),
    ("qp",  596, 684),
    ("app", 628, 684),
]
for k, y1, y2 in ACTS:
    d.o.append(
        f'<rect x="{LX[k] - 4}" y="{y1}" width="8" height="{y2 - y1}" '
        f'fill="{INK}" fill-opacity="0.08" stroke="{MUTED}" stroke-width="0.8"/>'
    )

# Trigger chip (y=152..176, P1_Y=188 과 12px 이격)
d.o.append(
    f'<rect x="20" y="152" width="176" height="24" rx="12" '
    f'fill="{WARN}18" stroke="{WARN}" stroke-width="1.0"/>'
)
d.t(108, 168, "시작: 첫 HTTP (0 파드)", 13, WARN, KR, "middle", 600)


def draw_seg(a, b, y, col, mk, dash=None, sw=1.5):
    x1, x2 = LX[a], LX[b]
    dir_s = 1 if x2 > x1 else -1
    sx = x1 + 6 * dir_s
    ex = x2 - 8 * dir_s
    d.path(f"M {sx} {y} L {ex} {y}", col, sw, m=mk, dash=dash)


def msg(a, b, y, top_txt, sub_txt, col, mk, label_x=None, dash=None, sw=1.5):
    draw_seg(a, b, y, col, mk, dash=dash, sw=sw)
    mx = label_x if label_x is not None else (LX[a] + LX[b]) // 2
    tf = KR if has_kr(top_txt) else MONO
    ts = 13 if has_kr(top_txt) else 11
    d.t(mx, y - 9, top_txt, ts, col, tf, "middle", 600)
    if sub_txt:
        sf = KR if has_kr(sub_txt) else MONO
        ss = 13 if has_kr(sub_txt) else 11
        d.t(mx, y + 17, sub_txt, ss, MUTED, sf, "middle")


# Phase 1: SKS Proxy (0 -> 1 Cold Start)
# Gap centers: ing..act=206, act..qp=402, qp..app=598, app..kpa=794
msg("ing", "act", 240, "1 Proxy 전달", "Public EP = Activator", WARN, "warn", label_x=206)
msg("act", "kpa", 284, "2 Stat · Poke", "WS 전송 · 메모리 홀딩", WARN, "open-warn", label_x=402, dash="5 3")
msg("kpa", "qp",  336, "3 Deployment 0→1", "K8s API 파드 생성", INFO, "info", label_x=794, dash="5 3")
msg("qp",  "app", 376, "4 앱 50ms 프로빙", "Readiness 통과", INFO, "info", label_x=598)
msg("act", "qp",  416, "5 200ms 프로빙·전달", "keep-alive · Throttler", INFO, "info", label_x=402)
msg("qp",  "app", 452, "6 앱 처리", "동시성 한도 확인", INFO, "info", label_x=598)

# 7: Chained response relay (User App -> queue-proxy -> Activator -> Ingress)
for a, b in [("app", "qp"), ("qp", "act"), ("act", "ing")]:
    draw_seg(a, b, 496, OK, "ok", dash="5 3", sw=1.5)
d.t(206, 496 - 9, "7 200 OK 중계", 13, OK, KR, "middle", 600)
d.t(402, 496 - 9, "QP·Activator 경유", 13, MUTED, KR, "middle")

# Phase 2: SKS Serve (Direct routing bypassing Activator)
msg("kpa", "ing", 576, "8 SKS Serve 전환", "Public EP = Pod IP", INFO, "info", label_x=794, dash="5 3")
msg("ing", "qp",  616, "9 직행 요청", "Activator 우회", ACC, "acc", label_x=206, sw=2.0)
msg("qp",  "app", 648, "10 앱 처리", None, INFO, "info", label_x=598)

# 11: Chained direct response (User App -> queue-proxy -> Ingress)
for a, b in [("app", "qp"), ("qp", "ing")]:
    draw_seg(a, b, 676, OK, "ok", dash="5 3", sw=1.5)
d.t(206, 676 - 9, "11 200 OK 직행", 13, OK, KR, "middle", 600)
d.t(598, 676 - 9, "queue-proxy 경유", 13, MUTED, KR, "middle")

# 4. Actor header boxes (Activator 는 WARN 테두리, 주황 ACC 는 Serve 직행 Focal 1곳 전용)
for (k, nm, sub), x in zip(ACTORS, XS):
    bx = x - LANE_W // 2
    stroke = WARN if k == "act" else RULE
    sw = 1.3 if k == "act" else 1.0
    d.box(bx, Y_ACTOR, LANE_W, LANE_H, PAPER2, stroke, sw, 6)
    d.t(x, Y_ACTOR + 19, nm, 13 if has_kr(nm) else 12, WARN if k == "act" else INK, KR if has_kr(nm) else MONO, "middle", 600)
    d.t(x, Y_ACTOR + 36, sub, 11, MUTED, MONO, "middle")

# 5. Legend
LEG_Y = 732
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("Proxy 버퍼·Poke", WARN),
        ("제어·프로빙·처리", INFO),
        ("Serve 직행(우회·Focal)", ACC),
        ("정상 응답(200 OK)", OK),
    ],
)

out = ASSETS / "01-02.zero-to-one-activator-seq.svg"
d.save(str(out))
print(f"wrote {out.name}")

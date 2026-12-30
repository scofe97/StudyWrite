#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""Envoy 뼈대 스팬과 Spring Boot Micrometer Tracing 헤더 전파 경계 시퀀스 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


W, H = 1000, 720
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "SEQUENCE · ENVOY PROXY SPANS & APP HEADER PROPAGATION",
    "Envoy 프록시 스팬 생성과 애플리케이션 헤더 전파 경계",
    "Ingress Gateway 에서 시작된 POST /orders 요청이 Order Envoy 를 거쳐 Order Spring Boot App 에 전달되고, "
    "내부 JDBC 자식 스팬(c3)이 동일 trace_id(4bf9) 아래 생성된 뒤 ALT 분기로 갈린다. "
    "상단 전파 경로(4a, 5a)는 W3C 전파기가 traceparent(클라이언트 스팬 d4)를, remote-fields 가 x-request-id 를 유지해 "
    "Product Envoy 스팬(e5)이 OTLP Collector 에 동일 trace 4bf9 로 통합되는 과정을 보인다(Order Envoy 아웃바운드 홉은 생략, 각 홉 스팬도 개별 전송). "
    "하단 누락 경로(4b, 5b)는 앱이 traceparent 와 x-request-id 를 전파하지 않아 생략된 아웃바운드 홉부터 새 trace 9a1c 고아 루트 스팬(f6)이 생성되어 "
    "트레이스가 단절되는 과정을 대조한다.",
    lead="Envoy 는 인바운드·아웃바운드를 독립 처리하므로 앱이 traceparent(tp)와 x-request-id 를 이어야 합니다",
)

# 비동기 단방향 OTLP 스팬 전송용 open arrowhead 추가
for mk_id, col in (("open-ok", OK), ("open-bad", BAD)):
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="{mk_id}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
        f'<polyline points="0 0, 8 4, 0 8" fill="none" stroke="{col}" stroke-width="1.3"/>'
        f"</marker>",
    )

# 5 참여자 레인 좌표 (4의 배수 격자, 간격 196px)
ACTORS = [
    ("gw", "Ingress GW", "Envoy"),
    ("oe", "Order Envoy", "Sidecar"),
    ("oa", "Order App", "Spring Boot"),
    ("pe", "Product Envoy", "Sidecar"),
    ("oc", "OTLP Collector", ":4317 gRPC"),
]
LANE_W = 148
LANE_H = 44
Y_ACTOR = 96
XS = [108, 304, 500, 696, 892]
LX = {k: x for (k, _, _), x in zip(ACTORS, XS)}
Y_RAIL_TOP = Y_ACTOR + LANE_H + 4   # 144
Y_RAIL_BOT = 620

# 1. Lifelines (dashed)
for k in LX:
    d.line(LX[k], Y_RAIL_TOP, LX[k], Y_RAIL_BOT, RULE, 1.0, "3 5")

# 2. Combined fragment frame: ALT (participating lifelines: oa, pe, oc)
#    ALT 좌변을 oa 왼쪽 64px(436)로 두어 ALT 탭(436..480)이 oa 활성 막대(496..504)와 16px 떨어지게 한다.
ALT_X = LX["oa"] - 64            # 436
ALT_Y = 352
ALT_W = (LX["oc"] + 64) - ALT_X  # 520 (436..956)
ALT_H = 256                      # 352..608
ALT_DIV = 480
assert ALT_X % 4 == 0 and ALT_Y % 4 == 0 and ALT_W % 4 == 0 and ALT_H % 4 == 0

d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_Y}" width="{ALT_W}" height="{ALT_H}" rx="4" '
    f'fill="{INK}" fill-opacity="0.03" stroke="{RULE}" stroke-width="1.0"/>'
)
# ALT tab (eyebrow mono) — x=436..480 (oa 활성 막대 x=496 과 16px 이격)
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_Y}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(ALT_X + 22, ALT_Y + 12, "ALT", 9, MUTED, MONO, "middle", 600)
# Guard 1 & Guard 2 — oa 활성 막대(504) 오른쪽 12px(516)에 배치해 선·상자 닿음 방지
d.t(LX["oa"] + 16, ALT_Y + 16, "[propagated: W3C + req-id]", 10, OK, MONO, "start", 600)
d.line(ALT_X + 8, ALT_DIV, ALT_X + ALT_W - 8, ALT_DIV, RULE, 1.0, "4 3")
d.t(LX["oa"] + 16, ALT_DIV + 18, "[dropped: app omits headers]", 10, BAD, MONO, "start", 600)

# 3. Activation bars (w=8) — 각 구간 경계(트리거 칩·ALT 외곽선·분할선)와 겹치지 않게 분절
ACTS = [
    ("gw", 188, 232),
    ("oe", 204, 292),
    ("oa", 260, 340),
    ("oa", 392, 464),
    ("pe", 404, 468),
    ("oc", 436, 472),
    ("oa", 516, 588),
    ("pe", 528, 592),
    ("oc", 560, 596),
]
for k, y1, y2 in ACTS:
    d.o.append(
        f'<rect x="{LX[k] - 4}" y="{y1}" width="8" height="{y2 - y1}" '
        f'fill="{INK}" fill-opacity="0.08" stroke="{MUTED}" stroke-width="0.8"/>'
    )

# Trigger chip (y=152..176, gw 활성 막대 y=188 과 12px 이격)
d.o.append(
    f'<rect x="20" y="152" width="176" height="24" rx="12" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.0"/>'
)
d.t(108, 168, "시작: POST /orders", 13, INFO, KR, "middle", 600)


def msg(a, b, y, top_txt, sub_txt, col, mk, dash=None, sw=1.5):
    x1, x2 = LX[a], LX[b]
    dir_s = 1 if x2 > x1 else -1
    sx = x1 + 6 * dir_s
    ex = x2 - 8 * dir_s
    d.path(f"M {sx} {y} L {ex} {y}", col, sw, m=mk, dash=dash)
    mx = (x1 + x2) // 2
    tf = KR if has_kr(top_txt) else MONO
    ts = 13 if has_kr(top_txt) else 11
    sf = KR if has_kr(sub_txt) else MONO
    ss = 13 if has_kr(sub_txt) else 11
    d.t(mx, y - 10, top_txt, ts, col, tf, "middle", 600)
    if sub_txt:
        d.t(mx, y + 19, sub_txt, ss, MUTED, sf, "middle")


# Step 1: GW -> Order Envoy
msg("gw", "oe", 216, "1 tp: 00-4bf9..-a1-01", "x-request-id: req-7f", INFO, "info")

# Step 2: Order Envoy -> Order App
msg("oe", "oa", 272, "2 tp: 00-4bf9..-b2-01", "인바운드 헤더 전달", INFO, "info")

# Step 3: Order App internal JDBC child span (self-loop right into gap 500..696)
y3 = 316
ox = LX["oa"]
d.path(f"M {ox + 4} {y3 - 8} L {ox + 28} {y3 - 8} L {ox + 28} {y3 + 8} L {ox + 6} {y3 + 8}", INFO, 1.4, m="info")
d.t(ox + 36, y3 - 2, "3 내부 JDBC 스팬 c3", 13, INFO, KR, "start", 600)
d.t(ox + 36, y3 + 15, "trace:4bf9 · parent:b2", 11, MUTED, MONO, "start")

# Step 4a (Focal ACC): Order App -> Product Envoy with propagated headers
msg("oa", "pe", 412, "4a tp: 00-4bf9..-d4-01", "req-7f 유지 (클라이언트 d4)", ACC, "acc", sw=2.0)

# Step 5a (OK async open arrow): Product Envoy -> OTLP Collector
msg("pe", "oc", 448, "5a 스팬 e5 (4bf9)", "단일 트레이스 통합", OK, "open-ok", dash="5 3", sw=1.5)

# Step 4b (BAD): Order App -> Product Envoy without headers
msg("oa", "pe", 536, "4b 헤더 누락", "tp·req-id 없음", BAD, "bad", sw=1.5)

# Step 5b (BAD async open arrow): Product Envoy -> OTLP Collector
msg("pe", "oc", 572, "5b 스팬 f6 (9a1c)", "고아 루트 단절", BAD, "open-bad", dash="5 3", sw=1.5)

# 4. Actor header boxes
for (k, nm, sub), x in zip(ACTORS, XS):
    bx = x - LANE_W // 2
    stroke = ACC if k == "oa" else RULE
    sw = 1.3 if k == "oa" else 1.0
    d.box(bx, Y_ACTOR, LANE_W, LANE_H, PAPER2, stroke, sw, 6)
    d.t(x, Y_ACTOR + 19, nm, 13 if has_kr(nm) else 12, ACC if k == "oa" else INK, KR if has_kr(nm) else MONO, "middle", 600)
    d.t(x, Y_ACTOR + 36, sub, 11, MUTED, MONO, "middle")

# 5. Canvas omission/transmission note (lifeline 하단 620, legend 구분선 668 사이 24px 여유)
d.t(
    20,
    644,
    "참고: tp = traceparent · Order App→Product Envoy 아웃바운드 Order Envoy 생략 · 1~3번 스팬도 Collector 개별 전송",
    13,
    MUTED,
    KR,
    "start",
)

# 6. Legend
LEG_Y = 668
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("공통 인바운드·내부 스팬", INFO),
        ("앱 헤더 전파(핵심 경계)", ACC),
        ("동일 trace 통합 수집", OK),
        ("미전파 고아 스팬 단절", BAD),
    ],
)

out = ASSETS / "06-02.trace-header-propagation-seq.svg"
d.save(str(out))
print(f"wrote {out.name}")

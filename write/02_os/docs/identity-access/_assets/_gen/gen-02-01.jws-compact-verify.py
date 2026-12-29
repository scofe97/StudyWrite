#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 7515(JWS §3.1·§4.1·§5.2·§7.1), RFC 7517(JWK §4.5·§5), RFC 7519(JWT §4.1), RFC 8725(JWT BCP §2.1·§3.1·§3.8·§3.9·§3.11)
# 타입 스펙: type-data-flow
"""JWS Compact 3구간(Header.Payload.Sig)이 고정 alg 확인, kid JWKS 공개키 조회, 서명 검증, 클레임 판정 순으로 통과·거부되는 파이프라인.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 984, 580
LABEL_W = 76
STEP_W = 172
RIGHT_PAD = 48
N_STEPS = 5
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 44
Y_LANES = Y_START + HEADER_H  # 140
LANE_H = 124
NODE_W = 144
NODE_H = 84
NODE_PAD = (LANE_H - NODE_H) // 2  # 20
Y_END = Y_LANES + N_LANES * LANE_H  # 512
LEG_Y = 532
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(
    W,
    H,
    "DATA FLOW · JWS COMPACT VERIFICATION",
    "JWS Compact 3구간 서명·클레임 검증 파이프라인",
    "Base64URL로 인코딩된 JWS Compact 토큰(Header.Payload.Signature)이 검증기에 들어와 "
    "1단계 고정 알고리즘 허용 목록(ES256) 확인, 2단계 kid(k2026-01) 기반 JWKS 공개키 매칭, "
    "3단계 ASCII(Header.Payload) 서명 검증, 4단계 iss·aud·typ·exp±60s 클레임 판정을 거쳐 통과하거나 "
    "알고리즘 혼동(alg=none·HS256)·서명 불일치·만료/aud 오용 시 즉시 401로 거부되는 파이프라인.",
    lead="검증자는 헤더 alg 를 신뢰하지 않고 고정 허용 목록·JWKS 키 조회·서명·클레임(exp±leeway) 순으로 거부하거나 통과시킵니다",
)

# 1. 단계 헤더 (01..05, 02 ALG GATE 가 유일한 Focal)
steps = [
    ("01", "PARSE", False),
    ("02", "ALG GATE", True),
    ("03", "KEY", False),
    ("04", "VERIFY", False),
    ("05", "CLAIMS", False),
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

# 2. 레인 배경·구분선·라벨 (x1=16 으로 legend 구분선 x1=12 와 명확히 분리)
lanes = [
    ("토큰·키", "INPUT", INFO),
    ("검증기", "VERIFY", OK),
    ("거부", "REJECT", BAD),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    d.t(LABEL_W // 2 + 4, ly + 48, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 4, ly + 72, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 그림 (z-order 규칙, 직각 경로만 사용)
x00, y00, w00, h00 = node_rect(0, 0)
x02, y02, w02, h02 = node_rect(0, 2)
x11, y11, w11, h11 = node_rect(1, 1)
x12, y12, w12, h12 = node_rect(1, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x14, y14, w14, h14 = node_rect(1, 4)
x21, y21, w21, h21 = node_rect(2, 1)
x23, y23, w23, h23 = node_rect(2, 3)
x24, y24, w24, h24 = node_rect(2, 4)

# 1 (Focal cross-lane arrow): (0,0) JWS 입력 -> (1,1) 고정 alg 확인
d.arrow([(x00 + w00, lane_cy(0)), (step_cx(1), lane_cy(0)), (step_cx(1), y11)], ACC, "acc", 1.8)
d.o.append(f'<rect x="{step_cx(1) - 44}" y="{lane_cy(0) - 34}" width="88" height="20" rx="4" fill="{PAPER}"/>')
d.t(step_cx(1), lane_cy(0) - 20, "1 H.P.S", 11, ACC, MONO, "middle", 600)

# JWKS -> (1,2) 공개키 제공 (trigger dashed)
d.arrow([(step_cx(2), y02 + h02), (step_cx(2), y12)], INFO, "info", 1.3, "4 3")

# 2a: (1,1) -> (1,2)
d.arrow([(x11 + w11, lane_cy(1)), (x12, lane_cy(1))], INFO, "info", 1.5)
d.t((x11 + w11 + x12) // 2, lane_cy(1) - 14, "2a", 11, INFO, MONO, "middle", 600)

# 2b (reject): (1,1) -> (2,1) — 레인 구분선(y=388)과 상자 상단(y=408) 사이(y=403)에 배치
d.arrow([(step_cx(1), y11 + h11), (step_cx(1), y21)], BAD, "bad", 1.4, "4 3")
d.t(step_cx(1) + 14, y21 - 5, "2b", 11, BAD, MONO, "start", 600)

# 3: (1,2) -> (1,3)
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], INFO, "info", 1.5)
d.t((x12 + w12 + x13) // 2, lane_cy(1) - 14, "3", 11, INFO, MONO, "middle", 600)

# 4a: (1,3) -> (1,4)
d.arrow([(x13 + w13, lane_cy(1)), (x14, lane_cy(1))], OK, "ok", 1.5)
d.t((x13 + w13 + x14) // 2, lane_cy(1) - 14, "4a", 11, OK, MONO, "middle", 600)

# 4b (reject): (1,3) -> (2,3)
d.arrow([(step_cx(3), y13 + h13), (step_cx(3), y23)], BAD, "bad", 1.4, "4 3")
d.t(step_cx(3) + 14, y23 - 5, "4b", 11, BAD, MONO, "start", 600)

# 5b (reject): (1,4) -> (2,4)
d.arrow([(step_cx(4), y14 + h14), (step_cx(4), y24)], BAD, "bad", 1.4, "4 3")
d.t(step_cx(4) + 14, y24 - 5, "5b", 11, BAD, MONO, "start", 600)

# 4. 노드 정의 (빈 셀은 그리지 않음, 라벨 글자 예산 300자 이내)
nodes = [
    # Lane 0: Input / JWKS
    (0, 0, "시작: JWS", "H.P.S (B64URL)", "kid=k2026-01", False, INFO),
    (0, 2, "JWKS 캐시", "kid=k2026-01", "P-256 공개키", False, INFO),
    # Lane 1: Verifier pipeline
    (1, 1, "고정 alg 확인", "허용: ES256", "헤더 불신", True, ACC),
    (1, 2, "공개키 조회", "kid 매칭", "kty·use", False, INFO),
    (1, 3, "서명 검증", "ASCII(H.P)", "ES256", False, INFO),
    (1, 4, "클레임 판정", "iss·aud·typ", "exp±60s", False, OK),
    # Lane 2: Rejections
    (2, 1, "401 alg 거부", "none·HS256", "혼동 차단", False, BAD),
    (2, 3, "401 서명 실패", "변조·불일치", "즉시 거부", False, BAD),
    (2, 4, "401 클레임", "aud 오용", "exp 만료", False, BAD),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="12", sw=1.1)
        t_col = BAD
    elif col == OK:
        d.tone(x, y, w, h, OK, r=6, op="12", sw=1.1)
        t_col = OK
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.0, r=6)
        t_col = INK

    d.t(cx, y + 24, title, 13 if has_kr(title) else 11, t_col, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 48, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 70, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("입력 · 키 조회", INFO),
        ("고정 alg 관문 (Focal)", ACC),
        ("검증 통과", OK),
        ("401 즉시 거부", BAD),
    ],
)

out = ASSETS / "02-01.jws-compact-verify.svg"
d.save(str(out))
print(f"wrote {out.name}")

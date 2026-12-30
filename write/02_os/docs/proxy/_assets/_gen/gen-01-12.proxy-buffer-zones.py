#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""리버스 프록시 4개 버퍼 구간과 초과 시 상태 코드 데이터 흐름.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 600
LABEL_W = 124
N_STEPS = 4
STEP_W = 204
RIGHT_PAD = 20
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 44
Y_LANES = Y_START + HEADER_H  # 140
N_LANES = 3
LANE_H = 132
NODE_W = 156
NODE_H = 80
NODE_PAD = (LANE_H - NODE_H) // 2  # 26
Y_END = Y_LANES + N_LANES * LANE_H  # 536
LEG_Y = 552
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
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
    "PROXY · 01-12 · BUFFER ZONES",
    "프록시 버퍼 네 자리와 초과 시 상태 코드",
    "클라이언트, Nginx 워커 메모리·디스크, 업스트림 세 레인에서 요청 헤더(414·494→400), 요청 본문(413·디스크 스필), "
    "업스트림 응답 헤더(proxy_buffer_size 4k/8k 초과 502), 응답 본문(proxy_buffers 8×4k/8k·디스크 스필) "
    "네 구간의 데이터 흐름과 반환 분기를 보여 준다.",
    lead="시작: 클라이언트 요청과 업스트림 응답이 네 버퍼를 지날 때 방향과 한도에 따라 400·413·502·스필이 갈립니다.",
)

# 1. 단계 헤더 (01..04, 03 RESP HEADER 가 유일한 Focal)
steps = [
    ("01", "REQ HEADER", False),
    ("02", "REQ BODY", False),
    ("03", "RESP HEADER", True),
    ("04", "RESP BODY", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}28" if focal else f"{INK}14"
    d.o.append(
        f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
        f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>'
    )
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 33, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경 및 라벨
lanes = [
    ("클라이언트", "CLIENT", INFO),
    ("Nginx 워커", "NGINX", ACC),
    ("업스트림", "UPSTREAM", WARN),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 52, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 74, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)


def h_label(x, y, txt, c):
    sz = 13 if is_kr(txt) else 11
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, "middle", 600)


def v_label(x, y, txt, c, anchor="start"):
    sz = 13 if is_kr(txt) else 11
    d.t(x, y, txt, sz, c, KR if is_kr(txt) else MONO, anchor, 600)


# 3. 직각 화살표 (z-order: 노드보다 먼저 그림)
x00, y00, w00, h00 = node_rect(0, 0)
x10, y10, w10, h10 = node_rect(1, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x11, y11, w11, h11 = node_rect(1, 1)
x21, y21, w21, h21 = node_rect(2, 1)
x22, y22, w22, h22 = node_rect(2, 2)
x12, y12, w12, h12 = node_rect(1, 2)
x02, y02, w02, h02 = node_rect(0, 2)
x13, y13, w13, h13 = node_rect(1, 3)
x03, y03, w03, h03 = node_rect(0, 3)

# 1: Client -> Nginx Req Header (왼쪽)
d.arrow([(step_cx(0) - 24, y00 + h00), (step_cx(0) - 24, y10)], INFO, "info", 1.5)
# 1a (BAD): Req Header overflow -> Client 414/400 (오른쪽)
d.arrow([(step_cx(0) + 24, y10), (step_cx(0) + 24, y00 + h00)], BAD, "bad", 1.3, "4 3")
# 2: Nginx Req Header -> Nginx Req Body
d.arrow([(x10 + w10, lane_cy(1)), (x11, lane_cy(1))], INFO, "info", 1.5)
# 2a (BAD): Req Body > 1m -> Client 413
d.arrow([(step_cx(1), y11), (step_cx(1), y01 + h01)], BAD, "bad", 1.3, "4 3")
# 3: Nginx Req Body -> Upstream
d.arrow([(step_cx(1), y11 + h11), (step_cx(1), y21)], INFO, "info", 1.5)
# 4: Upstream Process -> Upstream Resp Header
d.arrow([(x21 + w21, lane_cy(2)), (x22, lane_cy(2))], WARN, "warn", 1.5)
# 5 (FOCAL): Upstream Resp Header -> Nginx proxy_buffer_size
d.arrow([(step_cx(2), y22), (step_cx(2), y12 + h12)], ACC, "acc", 1.8)
# 5a (BAD): Nginx proxy_buffer_size overflow -> Client 502
d.arrow([(step_cx(2), y12), (step_cx(2), y02 + h02)], BAD, "bad", 1.5, "4 3")
# 6 (OK): Nginx proxy_buffer_size pass -> Nginx proxy_buffers
d.arrow([(x12 + w12, lane_cy(1)), (x13, lane_cy(1))], OK, "ok", 1.5)
# 7 (OK): Nginx proxy_buffers -> Client 200
d.arrow([(step_cx(3), y13), (step_cx(3), y03 + h03)], OK, "ok", 1.5)

# 4. 노드 정의 (lane, step, title, l1, l2, focal, col)
nodes = [
    (0, 0, "시작: HTTP 요청", "Cookie · 대용량 본문", "요청 송신", False, INFO),
    (1, 0, "요청 헤더 버퍼", "1k → 4×8k", "초과 494→400", False, WARN),
    (0, 1, "413 응답 반환", "본문 한도 초과", "업스트림 미전달", False, BAD),
    (1, 1, "요청 본문 버퍼", "8k/16k · max 1m", "디스크 스필 · 413", False, INFO),
    (2, 1, "업스트림 처리", "HTTP WAS", "응답 생성", False, INFO),
    (2, 2, "응답 헤더 송신", "Set-Cookie 12 KiB", "예: 다중 인증 쿠키", False, WARN),
    (1, 2, "proxy_buffer_size", "기본 4k/8k 첫 조각", "초과 → 502", True, ACC),
    (0, 2, "502 Bad Gateway", "too big header", "본문 미전달", False, BAD),
    (1, 3, "proxy_buffers", "8×4k/8k 슬롯", "초과 디스크 스필", False, OK),
    (0, 3, "200 응답 수신", "헤더·본문 정상", "전달 완료", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="22", sw=1.8)
        t_col = ACC
    elif col == BAD:
        d.tone(x, y, w, h, BAD, r=6, op="14", sw=1.2)
        t_col = BAD
    else:
        d.box(x, y, w, h, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = OK if col == OK else (WARN if col == WARN else INK)

    t_sz = 13 if is_kr(title) else 12
    d.t(cx, y + 23, title, t_sz, t_col, KR if is_kr(title) else MONO, "middle", 600)

    s1_sz = 13 if is_kr(l1) else 11
    d.t(cx, y + 46, l1, s1_sz, INK if focal else MUTED, KR if is_kr(l1) else MONO, "middle")

    s2_sz = 13 if is_kr(l2) else 11
    s2_c = BAD if (col == BAD or focal) else MUTED
    d.t(cx, y + 66, l2, s2_sz, s2_c, KR if is_kr(l2) else MONO, "middle")

# 5. 화살표 번호 라벨 (노드·선에서 충분히 이격)
v_label(step_cx(0) - 32, y00 + h00 + 20, "1 요청", INFO, anchor="end")
v_label(step_cx(0) + 32, y00 + h00 + 20, "1a 414·400", BAD, anchor="start")
h_label((x10 + w10 + x11) // 2, lane_cy(1) - 10, "2", INFO)
v_label(step_cx(1) + 10, y01 + h01 + 20, "2a >1m", BAD)
v_label(step_cx(1) + 10, y11 + h11 + 20, "3 전달", INFO)
h_label((x21 + w21 + x22) // 2, lane_cy(2) - 10, "4", WARN)
v_label(step_cx(2) + 10, y22 - 8, "5 헤더", ACC)
v_label(step_cx(2) + 10, y02 + h02 + 20, "5a >한도", BAD)
h_label((x12 + w12 + x13) // 2, lane_cy(1) - 10, "6", OK)
h_label((x12 + w12 + x13) // 2, lane_cy(1) + 20, "≤한도", OK)
v_label(step_cx(3) + 10, y03 + h03 + 20, "7 응답", OK)

# 6. 범례 (본문에 쓰인 5색 전부 선언)
d.legend(
    LEG_Y,
    [
        ("요청 흐름", INFO),
        ("헤더 경계", WARN),
        ("응답 헤더(Focal)", ACC),
        ("오류 반환", BAD),
        ("본문·정상 전달", OK),
    ],
)

out_path = ASSETS / "01-12.proxy-buffer-zones.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")

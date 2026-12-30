#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
# 패턴: Stage framework with semantic slots (실행 조치 | 보존·결과 | 금지 행동)
"""침해 의심 파드 발견 직후 삭제 없이 진행하는 초동 보존·격리 4단계 절차와 금지 행동 대비.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (3의미슬롯 레인 × 4단계, W=960, 4px 그리드)
W = 960
LABEL_W = 104
STEP_W = 208
RIGHT_PAD = 24
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

TRIGGER_Y = 92
HEADER_Y = 136
HEADER_H = 52
LANE_Y0 = HEADER_Y + HEADER_H  # 188
LANE_H = 104
NODE_W = 160
NODE_H = 72
LANE_Y_END = LANE_Y0 + N_LANES * LANE_H  # 500
LEGEND_Y = LANE_Y_END + 24  # 524
H = LEGEND_Y + 48  # 572
assert W % 4 == 0 and H % 4 == 0 and H - (LEGEND_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return LANE_Y0 + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    x = step_cx(j) - NODE_W // 2
    y = LANE_Y0 + k * LANE_H + (LANE_H - NODE_H) // 2
    return x, y, NODE_W, NODE_H


d = D(
    W,
    H,
    "PROCESS · NON-DESTRUCTIVE CONTAINMENT & PRESERVATION",
    "침해 의심 파드 무삭제 초동 격리·증거 보존 4단계",
    "침해 파드 확정 직후 삭제 없이 진행하는 4단계 절차와 금지 행동 대비. "
    "1단계 빈 Ingress·Egress NetworkPolicy 선적용과 kubectl cordon, "
    "2단계 라벨 분리(app- 제거, quarantine=true 로 RS·Service 이탈 및 정책 매칭 — 허용 합산·기존 세션 별도 확인), "
    "3단계 휘발성 동결(/checkpoint, nsenter ss), 4단계 로그·etcd 스냅샷 SHA-256 봉인·통보 순으로 "
    "진행하며 각 단계의 금지 행동(drain, delete pod, kubectl exec, 노드 재부팅)을 하단 행에서 대조한다.",
    lead=None,
)
d.t(12, 74, "삭제와 재부팅을 막고 정책 선적용·cordon → 라벨 분리 → 휘발성 동결 → 해시 봉인 순으로 보존합니다", 13, MUTED, KR, "start")

# 시작 요청 트리거 배지 (col 0 상단, 01 단계 헤더로 직결)
c0x = step_cx(0)
d.box(c0x - 80, TRIGGER_Y, 160, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(c0x, TRIGGER_Y + 17, "시작: 침해 파드 확정", 13, INFO, KR, "middle", 600)
d.arrow([(c0x, TRIGGER_Y + 24), (c0x, HEADER_Y)], INFO, "info", 1.4)

STEPS = [
    ("01", "정책 · cordon", False),
    ("02", "라벨 분리", True),
    ("03", "휘발성 동결", False),
    ("04", "증적 봉인", False),
]

LANES = [
    ("ACTION", "실행 조치", INFO),
    ("EFFECT", "보존 · 결과", OK),
    ("FORBID", "금지 행동", BAD),
]

# 레인 배경·구분선·라벨
for k, (code, name, col) in enumerate(LANES):
    ly = LANE_Y0 + k * LANE_H
    if k == 2:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" '
            f'height="{LANE_H}" fill="{BAD}0C"/>'
        )
        d.line(12, ly, W - RIGHT_PAD, ly, BAD, 0.9, dash="4 3")
    else:
        if k == 0:
            d.o.append(
                f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" '
                f'height="{LANE_H}" fill="{INK}05"/>'
            )
        d.line(12, ly, W - RIGHT_PAD, ly, RULE, 0.8)
    cy = ly + LANE_H // 2
    d.t(LABEL_W // 2 + 6, cy - 6, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 6, cy + 14, name, 13, BAD if k == 2 else INK, KR, "middle", 600)

d.line(12, LANE_Y_END, W - RIGHT_PAD, LANE_Y_END, RULE, 0.8)
d.line(LABEL_W, HEADER_Y, LABEL_W, LANE_Y_END, RULE, 0.8)

# 단계 헤더 (02 라벨 분리가 유일한 Focal)
for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}24" if focal else PAPER2
    stroke = ACC if focal else RULE
    d.box(cx - 20, HEADER_Y + 2, 40, 18, fill, stroke, sw=1.1 if focal else 0.8, r=9)
    d.t(cx, HEADER_Y + 15, num, 11, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 38, lab, 13, c, KR, "middle", 600 if focal else 400)

# 화살표 (z-order: 노드보다 먼저 그림, 직각 경로 전용, 교차 0)
handoffs = [
    (0, 1, INFO, "info", 1.5),
    (1, 2, INFO, "info", 1.5),
    (2, 3, INFO, "info", 1.5),
]
cy0 = lane_cy(0)
for src, dst, col, mk, sw in handoffs:
    xs, _, ws, _ = node_rect(0, src)
    xd, _, _, _ = node_rect(0, dst)
    d.arrow([(xs + ws, cy0), (xd - 2, cy0)], col, mk, sw)

# 각 단계 ACTION -> EFFECT 세로 점선 화살표 (길이 30px)
for j in range(N_STEPS):
    cx = step_cx(j)
    _, y0, _, h0 = node_rect(0, j)
    _, y1, _, _ = node_rect(1, j)
    d.arrow([(cx, y0 + h0), (cx, y1 - 2)], MUTED, "ar", 1.2, dash="4 3")

# 노드 정의 (3의미슬롯 × 4단계 — ACTION(INFO+ACC) / EFFECT(OK+WARN) / FORBID(BAD) 역할별 색 분리)
NODES = [
    # Row 0: ACTION
    (0, 0, "1 정책 · cordon", ("빈 Ingress·Egress", "kubectl cordon"), "info"),
    (0, 1, "2 라벨 분리", ("app- 제거", "quarantine=true"), "focal"),
    (0, 2, "3 휘발성 동결", ("/checkpoint", "nsenter · ss"), "info"),
    (0, 3, "4 증적 봉인", ("로그 · etcd 스냅샷", "sha256sum · 통보"), "info"),
    # Row 1: EFFECT
    (1, 0, "차폐 정책 선적용", ("노드 신규 배치 차단",), "ok"),
    (1, 1, "RS 이탈 · 정책 매칭", ("정상 대체 파드 생성", "합산 · 세션 확인"), "warn"),
    (1, 2, "휘발성 증거 보존", ("메모리 · 소켓 유지",), "ok"),
    (1, 3, "무결성 · 통보", ("해시 확정 · 읽기 전용",), "ok"),
    # Row 2: FORBID (화살표 진입 없음 — 각 단계에서 금지하는 파괴 행동)
    (2, 0, "drain 금지", ("파드 축출 · 종료",), "bad"),
    (2, 1, "delete pod 금지", ("휘발성 증거 소실",), "bad"),
    (2, 2, "exec 금지", ("현장 변조 · 노출",), "bad"),
    (2, 3, "재부팅 금지", ("디스크 · 로그 덮임",), "bad"),
]

STATE_STYLE = {
    "info": (INFO, "12", 1.0, INK),
    "focal": (ACC, "18", 1.6, ACC),
    "warn": (WARN, "12", 1.0, WARN),
    "ok": (OK, "12", 1.0, OK),
    "bad": (BAD, "14", 1.1, BAD),
}

for k, j, title, lines, st in NODES:
    nx, ny, nw, nh = node_rect(k, j)
    cx = nx + nw // 2
    col, op, sw, t_col = STATE_STYLE[st]
    d.o.append(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{PAPER}"/>')
    d.tone(nx, ny, nw, nh, col, r=6, op=op, sw=sw)

    ft = KR if has_kr(title) else MONO
    if len(lines) == 2:
        d.t(cx, ny + 22, title, 13 if ft == KR else 12, t_col, ft, "middle", 600)
        for txt, ty in zip(lines, (ny + 42, ny + 60)):
            fam = KR if has_kr(txt) else MONO
            sz = 13 if fam == KR else 11
            fill = INK if st == "focal" else MUTED
            d.t(cx, ty, txt, sz, fill, fam, "middle", 400)
    else:
        d.t(cx, ny + 28, title, 13 if ft == KR else 12, t_col, ft, "middle", 600)
        txt = lines[0]
        fam = KR if has_kr(txt) else MONO
        d.t(cx, ny + 52, txt, 13 if fam == KR else 11, MUTED, fam, "middle", 400)

# 범례 (한글 13px, 아래 여유 24px)
d.line(12, LEGEND_Y, W - RIGHT_PAD, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 24, "LEGEND", 8, SOFT, MONO, "start")
lx = 88
for lab, c in (
    ("실행 조치", INFO),
    ("라벨 분리(핵심)", ACC),
    ("보존 · 결과", OK),
    ("조건부 점검", WARN),
    ("금지 행동", BAD),
):
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 13}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 24, lab, 13, MUTED, KR, "start")
    lx += 44 + sum(13 if has_kr(ch) else 8 for ch in lab)

out = ASSETS / "05-03.pod-quarantine-preservation.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")

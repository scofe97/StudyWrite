#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 사용자 패스프레이즈(Slot 0·Slot 1)가 Argon2id KDF와 LUKS2 헤더 키 슬롯을 거쳐 단일 512비트 볼륨 키(커널 키링 적재, 단일 focal)를 복원하고, dm-crypt(aes-xts-plain64)로 데이터 영역을 암·복호화하는 흐름과 luksChangeKey가 빈 슬롯에 먼저 기록한 뒤 옛 슬롯을 지우는(볼륨 키 불변) 경계를 보이는 데이터 흐름도.
"""LUKS2 다중 키 슬롯 래핑·단일 볼륨 키·dm-crypt 암·복호화 데이터 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class DataFlow13(D):
    """한글 13px 가독성과 Data Flow 파라미터 격자를 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (공식 기반, 모든 좌표·간격 4의 배수) ──────────────────────
W, H = 960, 540
LABEL_W = 136
STEP_W = 196
RIGHT_PAD = 40
N_STEPS = 4
N_LANES = 3
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 48
Y_LANES = Y_START + HEADER_H  # 144
LANE_H = 112
NODE_W = 156
NODE_H = 64
NODE_PAD = (LANE_H - NODE_H) // 2  # 24
Y_END = Y_LANES + N_LANES * LANE_H  # 480
LEG_Y = 500
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = DataFlow13(
    W,
    H,
    "DATA FLOW · 04-01 §1",
    "LUKS2 다중 키 슬롯과 단일 볼륨 키 흐름",
    "사용자 패스프레이즈(Slot 0, Slot 1)가 Argon2id KDF로 LUKS2 헤더 키 슬롯을 복호화해 단일 512비트 볼륨 키를 커널 키링에 적재하고, dm-crypt(aes-xts-plain64)가 데이터 영역을 암·복호화하는 흐름과 luksChangeKey가 빈 슬롯에 먼저 기록한 뒤 옛 슬롯을 지우는(볼륨 키 불변) 지점을 보이는 데이터 흐름도.",
    lead="시작: 암호 변경은 빈 슬롯에 새로 감싼 뒤 옛 슬롯을 지우며, 볼륨 키는 유지됩니다",
)

# 1. 단계 헤더 (01..04, 03 VOLUME KEY 가 유일한 Focal)
steps = [
    ("01", "INPUT", False),
    ("02", "KDF · SLOT", False),
    ("03", "KEYRING", True),
    ("04", "DM-CRYPT", False),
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
    d.t(cx, Y_START + 34, lab, 11, ACC if focal else MUTED, MONO, "middle", 600)

# 2. 레인 배경·구분선·라벨 (구분선 sw=0.9로 범례선 0.8과 분리)
lanes = [
    ("운영자 A", "SLOT 0", INFO),
    ("교체 · 복구", "SLOT 1", WARN),
    ("커널 변환", "KERNEL", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - RIGHT_PAD}" height="{LANE_H}" '
            f'fill="{PAPER2}" opacity="0.55"/>'
        )
    d.line(16, ly, W - RIGHT_PAD, ly, RULE, 0.9)
    d.t(LABEL_W // 2 + 4, ly + 44, code, 11, col, MONO, "middle", 600)
    d.t(LABEL_W // 2 + 4, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - RIGHT_PAD, Y_END, RULE, 0.9)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.9)

# 3. 직각 화살표 (z-order: 노드 사각형보다 먼저 그림)
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x10, y10, w10, h10 = node_rect(1, 0)
x11, y11, w11, h11 = node_rect(1, 1)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)

# 1: Slot 0 입력 -> Argon2id·Slot 0
d.arrow([(x00 + w00, lane_cy(0)), (x01 - 2, lane_cy(0))], INFO, "info", 1.5)
d.t((x00 + w00 + x01) // 2, lane_cy(0) - 12, "1", 11, INFO, MONO, "middle", 700)

# 2: luksChangeKey -> Slot 1 빈 슬롯 기록 후 구 슬롯 삭제 (dashed WARN)
d.arrow([(x10 + w10, lane_cy(1)), (x11 - 2, lane_cy(1))], WARN, "warn", 1.5, dash="4 3")
d.t((x10 + w10 + x11) // 2, lane_cy(1) - 12, "2", 11, WARN, MONO, "middle", 700)

# 3 (Focal arrow): Slot 0 -> 단일 볼륨 키 (우측 출발 → 수직 하강 → 상단 진입)
d.arrow([(x01 + w01, lane_cy(0)), (step_cx(2), lane_cy(0)), (step_cx(2), y22 - 2)], ACC, "acc", 1.6)
mx3 = (x01 + w01 + step_cx(2)) // 2
d.o.append(f'<rect x="{mx3 - 56}" y="{lane_cy(0) - 34}" width="112" height="22" rx="4" fill="{PAPER}"/>')
d.t(mx3, lane_cy(0) - 18, "3 볼륨 키 복원", 13, ACC, KR, "middle", 600)

# 3b (Slot 1 -> 단일 볼륨 키 좌측 진입, 볼륨 키 불변 fan-in)
d.arrow([(x11 + w11, lane_cy(1)), (x22 - 20, lane_cy(1)), (x22 - 20, lane_cy(2)), (x22 - 2, lane_cy(2))], WARN, "warn", 1.5)

# 4: 단일 볼륨 키 -> dm-crypt (수평)
d.arrow([(x22 + w22, lane_cy(2)), (x23 - 2, lane_cy(2))], OK, "ok", 1.5)
d.t((x22 + w22 + x23) // 2, lane_cy(2) - 12, "4", 11, OK, MONO, "middle", 700)

# 4. 노드 배치 (빈 셀은 그리지 않음)
nodes = [
    (0, 0, "시작: 암호 A", "Slot 0 입력", False, INFO),
    (0, 1, "Argon2id · S0", "키 슬롯 0 복호", False, INFO),
    (1, 0, "암호 B 변경", "luksChangeKey", False, WARN),
    (1, 1, "Argon2id · S1", "빈 슬롯 기록 후 교체", False, WARN),
    (2, 2, "단일 볼륨 키", "512b · 커널 키링", True, ACC),
    (2, 3, "aes-xts-plain64", "데이터 암·복호화", False, OK),
]

for k, j, title, sub, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
        tc = ACC
    else:
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.1)
        tc = INK if col == INFO else col
    tf = KR if _has_kr(title) else MONO
    sf = KR if _has_kr(sub) else MONO
    d.t(cx, y + 26, title, 13 if tf == KR else 12, tc, tf, "middle", 600)
    d.t(cx, y + 48, sub, 13 if sf == KR else 12, INK if focal else MUTED, sf, "middle", 400)

# 5. 범례 (하단 여유 16px 이상 확보)
d.legend(
    LEG_Y,
    [
        ("Slot 0 기본 복호", INFO),
        ("Slot 1 교체 · 복구", WARN),
        ("단일 볼륨 키 (강조)", ACC),
        ("데이터 영역 암·복호", OK),
    ],
)

out = d.save("04-01.luks2-keyslot-wrapping.svg")
print("saved:", out)

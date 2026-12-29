#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: NISTIR 8105 Table 1 (Shor·Grover), FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), RFC 10024 (X25519MLKEM768)
# 타입 스펙: type-dp-security-matrix
"""암호 패밀리(대칭 AES · 해시 SHA-2/3 · RSA · ECDH/ECDSA/EdDSA · ML-KEM/ML-DSA)별 고전·Grover·Shor·HNDL 위협과 대응 표준 행렬."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class MatrixD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 지원하는 보안 행렬 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 36


# ── Parametric grid (§2 formulas, 5 roles × 5 components) ──────────────────
LEFT_PAD = 12
COMP_COL_W = 196
COMP_ROLE_GAP = 12
ROLE_COL_W = 136
ROLE_COL_GAP = 12
RIGHT_PAD = 24
N_ROLES = 5
N_COMPS = 5

W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD  # 972
HEADER_Y = 96
HEADER_H = 48
ROW_Y0 = 156
ROW_H = 44
ROW_STRIDE = 52
ROWS_BOT = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H  # 408
LEG_Y = ROWS_BOT + 20  # 428
H = LEG_Y + 44  # 472

assert W == 972 and H == 472
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)  # 220, 368, 516, 664, 812


def role_cx(j):
    return role_x(j) + ROLE_COL_W // 2  # 288, 436, 584, 732, 880


def row_y(k):
    return ROW_Y0 + k * ROW_STRIDE  # 156, 208, 260, 312, 364


d = MatrixD(
    W,
    H,
    "POST-QUANTUM CRYPTOGRAPHY · THREAT AND MIGRATION MATRIX",
    "암호 패밀리별 양자 위협과 대응 표준 행렬",
    "대칭 AES, 해시 SHA-2/3, RSA, ECDH·ECDSA·EdDSA, ML-KEM·ML-DSA 다섯 암호 패밀리에 대해 "
    "고전 공격, Grover 양자 탐색, Shor 양자 알고리즘, HNDL(저장 후 복호화) 시급성, 대응 표준을 행렬로 대조한다. "
    "ECDH·ECDSA 행의 HNDL 셀을 초점으로 표시해, 지금 수집된 암호문이 미래에 풀리는 키 합의 전환이 "
    "서명 전환보다 먼저 시급함을 드러낸다.",
    lead="Shor 가 공개키 암호를 깨고 HNDL 은 오늘 녹화된 통신을 노리므로, 키 합의(KEM) 하이브리드 전환이 가장 시급합니다",
)

# ── Header row ──────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 21, "암호 패밀리", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 39, "알고리즘 군", 13, MUTED, KR, "middle")

COLS = [
    ("고전 공격", "Classical"),
    ("Grover 양자", "탐색 가속"),
    ("Shor 양자", "소인수·이산대수"),
    ("HNDL 시급", "저장 후 복호화"),
    ("대응 표준", "NIST·IETF"),
]
for j, (nm, sub) in enumerate(COLS):
    rx = role_x(j)
    cx = role_cx(j)
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 1.0, r=6)
    d.t(cx, HEADER_Y + 21, nm, 13, INK, KR, "middle", 600)
    sfam = KR if has_kr(sub) else MONO
    ssz = 13 if has_kr(sub) else 11
    d.t(cx, HEADER_Y + 39, sub, ssz, MUTED, sfam, "middle")

# ── Rows (5 cryptographic families) ────────────────────────────────────────
ROWS = [
    ("대칭 · AES", "블록"),
    ("해시 · SHA-2/3", "지문"),
    ("RSA", "소인수분해"),
    ("ECDH·ECDSA", "EdDSA"),
    ("ML-KEM·ML-DSA", "SLH"),
]

# Each cell: (text, color_token, focal_sub_or_None)
CELLS = [
    [("안전", OK, None), ("강도 절반", WARN, None), ("안전", OK, None), ("키 상향", INFO, None), ("AES-256", OK, None)],
    [("안전", OK, None), ("강도 절반", WARN, None), ("안전", OK, None), ("—", INFO, None), ("SHA-256+", OK, None)],
    [("3072b↑", INFO, None), ("—", INFO, None), ("붕괴", BAD, None), ("RSA 키교환 위험", WARN, None), ("FIPS 203·204", INFO, None)],
    [("256b↑", INFO, None), ("—", INFO, None), ("붕괴", BAD, None), ("키합의 최우선", ACC, "X25519MLKEM768"), ("FIPS 203·204", INFO, None)],
    [("안전", OK, None), ("설계 반영", OK, None), ("내성", OK, None), ("방어", OK, None), ("FIPS 203–205", OK, None)],
]

for k, (nm, hint) in enumerate(ROWS):
    y = row_y(k)
    d.box(LEFT_PAD, y, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, r=4)
    nfam = KR if has_kr(nm) else MONO
    nsz = 13 if has_kr(nm) else 12
    d.t(LEFT_PAD + 10, y + 27, nm, nsz, INK, nfam, "start", 600)
    hfam = KR if has_kr(hint) else MONO
    hsz = 13 if has_kr(hint) else 11
    d.t(LEFT_PAD + COMP_COL_W - 10, y + 27, hint, hsz, MUTED, hfam, "end")

    for j, (val, col, fsub) in enumerate(CELLS[k]):
        rx = role_x(j)
        cx = role_cx(j)
        if fsub:
            d.tone(rx, y, ROLE_COL_W, ROW_H, ACC, r=4, op="1A", sw=1.6)
            d.t(cx, y + 19, val, 13, ACC, KR, "middle", 600)
            d.t(cx, y + 36, fsub, 11, INK, MONO, "middle")
        else:
            d.tone(rx, y, ROLE_COL_W, ROW_H, col, r=4, op="12", sw=0.9)
            vfam = KR if has_kr(val) else MONO
            vsz = 13 if has_kr(val) else 11
            vcol = col if col in (BAD, WARN, OK) else INK
            d.t(cx, y + 27, val, vsz, vcol, vfam, "middle", 600 if col == BAD else 400)

# ── Legend ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("안전 · 내성", OK),
        ("강도 반감 · 주의", WARN),
        ("Shor 붕괴", BAD),
        ("규격 · 조건", INFO),
        ("즉시 전환 (초점)", ACC),
    ],
)

d.save("01-08.pqc-threat-matrix.svg")

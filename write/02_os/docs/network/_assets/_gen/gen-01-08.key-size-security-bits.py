#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: NIST SP 800-57 Part 1 Rev. 5 Table 2 (128b: AES-128 · ECC 256b · RSA 3072b), RFC 8032 §5.1 (Ed25519 32B/64B), RFC 8017 §8 (RSA-3072 384B)
# 타입 스펙: type-bar
"""128비트 보안 강도 달성에 필요한 키 크기(AES 128b · ECC 256b · RSA 3072b)와 공개키·서명 바이트 크기 가로 막대 비교."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class BarD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 지원하는 막대 차트 렌더러."""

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


W, H = 920, 520
LEG_Y = 476
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

PLOT_X = 188
PLOT_W = 608  # x = 188..796, leaves 124px on right for value labels

d = BarD(
    W,
    H,
    "NIST SP 800-57 · 128-BIT SECURITY KEY AND SIGNATURE SIZE",
    "128비트 보안 강도의 키 길이와 서명 크기 비교",
    "상단은 NIST SP 800-57 Part 1 Rev. 5 Table 2 기준 128비트 보안 강도에 필요한 키 길이로 "
    "AES-128(128비트), ECC·Ed25519(256비트), RSA·DH(3072비트)를 0부터 선형 축으로 비교한다. "
    "하단은 같은 128비트급에서 Ed25519(공개키 32B · 서명 64B), ECDSA P-256(압축 공개키 33B · raw 서명 64B), "
    "RSA-3072(모듈러스 384B · 서명 384B)의 바이트 크기를 대조한다.",
    lead="같은 128비트 보안을 얻으려면 RSA 는 타원곡선의 12배 키(3072b)와 6배 서명(384B)이 필요합니다",
)

# ── Panel A: 128-bit security key length (bits, 0..3200 linear) ─────────────
d.t(12, 108, "키 길이 (비트 · 128비트 보안)", 13, INK, KR, "start", 600)

PA_TOP, PA_BOT = 120, 232
MAX_BITS = 3200.0
for tick in (0, 1024, 2048, 3072):
    tx = PLOT_X + round(tick / MAX_BITS * PLOT_W)
    sw = 1.0 if tick == 0 else 0.8
    col = f"{INK}40" if tick == 0 else f"{INK}14"
    d.line(tx, PA_TOP, tx, PA_BOT, col, sw)
    lbl = f"{tick}b" if tick == 3072 else str(tick)
    d.t(tx, PA_BOT + 16, lbl, 11, MUTED, MONO, "middle")

KEY_BARS = [
    ("AES-128", 128, "128b", OK, False),
    ("ECC·Ed25519", 256, "256b", OK, False),
    ("RSA·DH", 3072, "3072b (12×)", ACC, True),
]
for i, (name, val, vtxt, col, focal) in enumerate(KEY_BARS):
    by = 128 + i * 36
    bw = round(val / MAX_BITS * PLOT_W)
    d.t(PLOT_X - 12, by + 16, name, 12, ACC if focal else INK, MONO, "end", 600 if focal else 400)
    d.o.append(f'<rect x="{PLOT_X}" y="{by}" width="{bw}" height="22" rx="3" fill="{PAPER}"/>')
    d.tone(PLOT_X, by, bw, 22, col, r=3, op="20" if focal else "16", sw=1.5 if focal else 1.0)
    d.t(PLOT_X + bw + 10, by + 16, vtxt, 11, col, MONO, "start", 600 if focal else 400)

# ── Divider between Panel A and Panel B ────────────────────────────────────
d.line(12, 268, W - 48, 268, RULE, 0.8, "4 4")

# ── Panel B: Public key vs Signature size (bytes, 0..400 linear) ───────────
d.t(12, 296, "공개키 · 서명 크기 (바이트 · 128비트급)", 13, INK, KR, "start", 600)

PB_TOP, PB_BOT = 308, 436
MAX_BYTES = 400.0
for tick in (0, 100, 200, 300, 400):
    tx = PLOT_X + round(tick / MAX_BYTES * PLOT_W)
    sw = 1.0 if tick == 0 else 0.8
    col = f"{INK}40" if tick == 0 else f"{INK}14"
    d.line(tx, PB_TOP, tx, PB_BOT, col, sw)
    lbl = f"{tick}B" if tick == 400 else str(tick)
    d.t(tx, PB_BOT + 16, lbl, 11, MUTED, MONO, "middle")

BYTE_GROUPS = [
    ("Ed25519", 32, 64),
    ("ECDSA P-256", 33, 64),
    ("RSA-3072", 384, 384),
]
for i, (name, pk_b, sig_b) in enumerate(BYTE_GROUPS):
    gy = 314 + i * 42
    d.t(PLOT_X - 12, gy + 20, name, 12, INK, MONO, "end", 600)
    # Public key bar (top)
    w_pk = round(pk_b / MAX_BYTES * PLOT_W)
    d.o.append(f'<rect x="{PLOT_X}" y="{gy}" width="{w_pk}" height="14" rx="2" fill="{PAPER}"/>')
    d.tone(PLOT_X, gy, w_pk, 14, INFO, r=2, op="1C", sw=1.0)
    d.t(PLOT_X + w_pk + 10, gy + 11, f"pk {pk_b}B", 11, INFO, MONO, "start")
    # Signature bar (bottom)
    w_sig = round(sig_b / MAX_BYTES * PLOT_W)
    d.o.append(f'<rect x="{PLOT_X}" y="{gy + 18}" width="{w_sig}" height="14" rx="2" fill="{PAPER}"/>')
    d.tone(PLOT_X, gy + 18, w_sig, 14, WARN, r=2, op="1C", sw=1.0)
    d.t(PLOT_X + w_sig + 10, gy + 29, f"sig {sig_b}B", 11, WARN, MONO, "start")

# ── Legend ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("짧은 키 (AES · ECC)", OK),
        ("RSA 3072b (초점)", ACC),
        ("공개키 크기", INFO),
        ("서명 크기", WARN),
    ],
)

d.save("01-08.key-size-security-bits.svg")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-packet-structure
"""05-04. IP-in-IP vs VXLAN vs Geneve 바이트 폭·32bit 비트 구조 비교."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 13px 한글 리드와 범례 간격을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 24, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 13}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 24, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw

    def cell(
        self,
        x,
        y,
        w,
        h,
        name,
        sub,
        stroke=MUTED,
        fill=PAPER2,
        tc=INK,
        dash=None,
        sw=1.0,
        ns=13,
        ss=11,
        nfont=None,
    ):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="0" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds}/>'
        )
        cx = x + w / 2
        nf = nfont if nfont else (MONO if all(ord(c) < 128 for c in name) else KR)
        if sub:
            self.t(cx, y + h / 2 - 3, name, ns, tc, nf, "middle", 600)
            self.t(cx, y + h / 2 + 14, sub, ss, MUTED, MONO if all(ord(c) < 128 for c in sub) else KR, "middle")
        else:
            self.t(cx, y + h / 2 + 5, name, ns, tc, nf, "middle", 600)


W, H = 960, 816
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "VIRTUALIZATION · 05-04 · PACKET STRUCTURE",
    "IP-in-IP·VXLAN·Geneve 캡슐화 바이트·비트 비교",
    "상단은 IPv4 언더레이 기준 세 터널 프로토콜의 와이어 바이트 폭을 동일 축척으로 정렬 비교한다. 외부 Ethernet 14B는 L2 헤더라 L3 MTU 산정에서 제외된다. IP-in-IP는 외부 IPv4 20B(p=4)만 더해 L3 +20B이고, VXLAN은 외부 IPv4 20B(p=17)·UDP 8B(4789, Linux 기본 8472)·VXLAN 8B 고정·내부 Ethernet 14B로 L3 +50B 고정이다. Geneve는 UDP 6081·기본 8B에 4바이트 배수 가변 TLV 옵션(최대 252B=63×4, 예시 폭 12B 점선)을 더해 L3 +50B+TLV이다. 하단은 32비트/행 고정 축척으로 VXLAN(RFC 7348, Flags bit4=I 0x08, Reserved, VNI)과 Geneve 기본 헤더(RFC 8926, Ver, Opt Len, O 제어, C 필수, Reserved, Protocol Type, VNI) 및 4B TLV 옵션 헤더(Option Class, C 필수, Type, R 24-26/3b, Length 27-31/5b)를 대조한다.",
    lead="외부 Eth 14B는 L3 MTU 제외 · 하단은 32bit/행 고정 비트 축척(RFC 7348·RFC 8926)",
)

# ── 상단: 와이어 바이트 폭 비례 비교 (1B = 9px, x0 = 148, 0..88B -> 148..940) ──
X0 = 148
B = 9
d.t(12, 108, "바이트 폭 (IPv4 · Eth 14B 제외)", 13, INK, KR, "start", 600)

# 바이트 눈금자 (0..80B, 10B 간격)
RULER_Y = 140
d.line(X0, RULER_Y, X0 + 88 * B, RULER_Y, RULE, 1.0)
for bv in range(0, 81, 10):
    rx = X0 + bv * B
    d.line(rx, RULER_Y - 4, rx, RULER_Y + 4, MUTED, 0.9)
    d.t(rx, RULER_Y - 8, f"{bv}B", 11, MUTED, MONO, "middle")

# Row 1: IP-in-IP (+20B)
y1, rh = 152, 48
d.t(136, y1 + 20, "IP-in-IP", 13, OK, MONO, "end", 600)
d.t(136, y1 + 36, "L3 +20B", 12, OK, MONO, "end")
d.cell(X0, y1, 14 * B, rh, "외부 Eth", "14B", MUTED, PAPER2, MUTED, dash="3 2")
d.cell(X0 + 14 * B, y1, 20 * B, rh, "외부 IPv4", "20B p=4", OK, f"{OK}16", OK, sw=1.2)
d.cell(X0 + 34 * B, y1, 54 * B, rh, "내부 IP (Eth 없음)", "", RULE, PAPER2, MUTED, dash="4 3")

# Row 2: VXLAN (+50B)
y2 = 216
d.t(136, y2 + 20, "VXLAN", 13, INFO, MONO, "end", 600)
d.t(136, y2 + 36, "L3 +50B", 12, INFO, MONO, "end")
d.cell(X0, y2, 14 * B, rh, "외부 Eth", "14B", MUTED, PAPER2, MUTED, dash="3 2")
d.cell(X0 + 14 * B, y2, 20 * B, rh, "외부 IPv4", "20B p=17", INFO, f"{INFO}14", INK)
d.cell(X0 + 34 * B, y2, 8 * B, rh, "UDP", "8B:4789", INFO, f"{INFO}18", INFO, ns=12)
d.cell(X0 + 42 * B, y2, 8 * B, rh, "VXLAN", "8B 고정", INFO, f"{INFO}22", INFO, sw=1.3, ns=12, ss=13)
d.cell(X0 + 50 * B, y2, 14 * B, rh, "내부 Eth", "14B", MUTED, f"{INK}10", INK, sw=1.0)
d.cell(X0 + 64 * B, y2, 24 * B, rh, "내부 IP", "", RULE, PAPER2, MUTED, dash="4 3")

# VXLAN UDP 포트 보충 주석 (Row 2 바로 아래 밀착, 13px KR)
d.t(X0 + 34 * B, y2 + rh + 20, "↑ Linux 기본 8472", 13, INFO, KR, "start")

# Row 3: Geneve (+50B + TLV) — Row 2 주석과 여유 확보
y3 = 316
d.t(136, y3 + 20, "Geneve", 13, ACC, MONO, "end", 600)
d.t(136, y3 + 36, "L3 +50B+TLV", 11, ACC, MONO, "end")
d.cell(X0, y3, 14 * B, rh, "외부 Eth", "14B", MUTED, PAPER2, MUTED, dash="3 2")
d.cell(X0 + 14 * B, y3, 20 * B, rh, "외부 IPv4", "20B p=17", INFO, f"{INFO}14", INK)
d.cell(X0 + 34 * B, y3, 8 * B, rh, "UDP", "8B:6081", INFO, f"{INFO}18", INFO, ns=12)
d.cell(X0 + 42 * B, y3, 8 * B, rh, "Geneve", "8B 기본", ACC, f"{ACC}18", ACC, sw=1.3, ns=12, ss=13)
d.cell(X0 + 50 * B, y3, 12 * B, rh, "TLV 예시", "12B·4×N", ACC, f"{ACC}24", ACC, dash="4 2", sw=1.5)
d.cell(X0 + 62 * B, y3, 14 * B, rh, "내부 Eth", "14B", MUTED, f"{INK}10", INK, sw=1.0)
d.cell(X0 + 76 * B, y3, 12 * B, rh, "내부 IP", "", RULE, PAPER2, MUTED, dash="4 3")

# Geneve TLV 최대 폭 주석 (13px KR)
d.t(X0 + 50 * B + 6 * B, y3 + rh + 20, "최대 252B (63×4)", 13, ACC, KR, "middle")

# 구분선
d.line(12, 404, W - 24, 404, RULE, 0.9)

# ── 하단: 32비트/행 헤더 비트 구조 비교 (1b = 24px, x0 = 148, 0..32b -> 148..916) ──
S = 24
d.t(12, 432, "비트 구조 (32b/행)", 13, INK, KR, "start", 600)

BR_Y = 460
d.line(X0, BR_Y, X0 + 32 * S, BR_Y, RULE, 1.0)
for bit in (0, 2, 4, 8, 10, 16, 24, 32):
    bx = X0 + bit * S
    d.line(bx, BR_Y - 4, bx, BR_Y + 4, MUTED, 0.9)
    d.t(bx, BR_Y - 8, str(bit), 11, MUTED, MONO, "middle")

BH = 42
# VXLAN Row 0 (0-31b)
vy0 = 472
d.t(136, vy0 + 18, "VXLAN", 12, INFO, MONO, "end", 600)
d.t(136, vy0 + 33, "0", 11, MUTED, MONO, "end")
d.cell(X0, vy0, 8 * S, BH, "Flags (bit4=I)", "0–7/8b(0x08)", INFO, f"{INFO}18", INFO, ns=12)
d.cell(X0 + 8 * S, vy0, 24 * S, BH, "Reserved", "8–31/24b", RULE, PAPER2, MUTED, ns=12)

# VXLAN Row 1 (32-63b)
vy1 = vy0 + BH
d.t(136, vy1 + 25, "32", 11, MUTED, MONO, "end")
d.cell(X0, vy1, 24 * S, BH, "VNI", "32–55/24b", INFO, f"{INFO}22", INFO, sw=1.2, ns=12)
d.cell(X0 + 24 * S, vy1, 8 * S, BH, "Reserved", "56–63/8b", RULE, PAPER2, MUTED, ns=12)

# Geneve Base Row 0 (0-31b) — Focal 1곳: Opt Len (2-7b)
gy0 = 572
d.t(136, gy0 + 18, "Geneve", 12, ACC, MONO, "end", 600)
d.t(136, gy0 + 33, "0", 11, MUTED, MONO, "end")
d.cell(X0, gy0, 2 * S, BH, "Ver", "2b", RULE, PAPER2, MUTED, ns=12)
d.cell(X0 + 2 * S, gy0, 6 * S, BH, "Opt Len", "2–7/6b", ACC, f"{ACC}24", ACC, sw=1.6, ns=12)
d.cell(X0 + 8 * S, gy0, 1 * S, BH, "O", "", INFO, f"{INFO}14", INFO, ns=12, nfont=KR)
d.cell(X0 + 9 * S, gy0, 1 * S, BH, "C", "", WARN, f"{WARN}18", WARN, ns=12, nfont=KR)
d.cell(X0 + 10 * S, gy0, 6 * S, BH, "Reserved", "10–15/6b", RULE, PAPER2, MUTED, ns=12)
d.cell(X0 + 16 * S, gy0, 16 * S, BH, "Protocol Type", "16–31/16b", INFO, f"{INFO}16", INK, ns=12)

# Geneve Base Row 1 (32-63b)
gy1 = gy0 + BH
d.t(136, gy1 + 25, "32", 11, MUTED, MONO, "end")
d.cell(X0, gy1, 24 * S, BH, "VNI", "32–55/24b", INFO, f"{INFO}22", INFO, sw=1.2, ns=12)
d.cell(X0 + 24 * S, gy1, 8 * S, BH, "Reserved", "56–63/8b", RULE, PAPER2, MUTED, ns=12)

# O·C 비트 식별 보조 표기 (O vs 0 모호성 제거)
d.t(X0, gy1 + BH + 19, "b8 O: 제어(OAM) · b9 C: 필수", 13, MUTED, KR, "start")

# Geneve TLV Option Header (4B = 32b)
ty0 = 692
d.t(136, ty0 + 18, "TLV 헤더", 13, ACC, KR, "end", 600)
d.t(136, ty0 + 33, "0", 11, MUTED, MONO, "end")
d.cell(X0, ty0, 16 * S, BH, "Option Class", "0–15/16b", ACC, f"{ACC}14", ACC, ns=12)
d.cell(X0 + 16 * S, ty0, 1 * S, BH, "C", "", WARN, f"{WARN}18", WARN, ns=12, nfont=KR)
d.cell(X0 + 17 * S, ty0, 7 * S, BH, "Type", "17–23/7b", ACC, f"{ACC}14", ACC, ns=12)
d.cell(X0 + 24 * S, ty0, 3 * S, BH, "R", "24–26/3b", RULE, PAPER2, MUTED, ns=12, ss=11)
d.cell(X0 + 27 * S, ty0, 5 * S, BH, "Length", "27–31/5b", ACC, f"{ACC}18", ACC, ns=12)

# 범례 (하단 여유 28px >= 16px — 색 4종 역할 엄격 분리)
d.legend(
    756,
    [
        ("IP-in-IP (+20B)", OK),
        ("외부 UDP·VNI·O", INFO),
        ("C 플래그 (폐기)", WARN),
        ("Geneve TLV(초점)", ACC),
    ],
)

out = d.save(os.path.join(HERE, "..", "05-04.tunnel-encap-compare.svg"))
print("wrote:", out)

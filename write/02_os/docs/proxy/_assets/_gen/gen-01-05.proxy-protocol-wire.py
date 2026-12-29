#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-packet-structure
"""01-05 PROXY protocol v1(ASCII) 및 v2(바이너리 28B) + TLS ClientHello 와이어 구조.

근거: HAProxy 2.8 PROXY protocol spec §2.1(v1)·§2.2(v2), RFC 8446 §5.1(TLSPlaintext).
선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 680
LEG_Y = 628
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "PROXY · 01-05 · PACKET-STRUCTURE · V1 & V2",
    "PROXY protocol v1·v2 헤더와 TLS ClientHello 와이어 배치",
    "TCP 스트림 앞단에 붙는 PROXY protocol v1(ASCII 48B)과 v2(64비트/8바이트 고정 폭 기준 28B: 12B 시그니처, "
    "ver_cmd 0x21, fam 0x11, len 0x000C, IPv4 주소와 포트) 직후에 원본 TLS ClientHello(0x16 0x03 0x01)가 이어지는 배치입니다.",
    lead="프록시가 TCP 스트림 첫머리에 주입한 v1(텍스트) 또는 v2(바이너리 28B) 뒤에 원본 TLS ClientHello(0x16)가 바로 이어집니다.",
)

# 64비트(8바이트) 행 기준 좌표: 1비트 = 12px, 1바이트 = 96px, 행 폭 = 768px (x=144..912)
X0 = 144
BITS_PER_ROW = 64
S = 12
ROW_W = BITS_PER_ROW * S  # 768
ROW_H = 68

# ==============================================================================
# TOP STRIP: PROXY protocol v1 (variable-length US-ASCII, 48B here, max 107B)
# ==============================================================================
VY = 104
VH = 56
d.t(X0 - 16, VY + 24, "v1 (48B)", 12, INFO, MONO, "end", 600)
d.t(X0 - 16, VY + 46, "ASCII 줄", 13, MUTED, KR, "end")

# v1 header segment (528px) + contiguous TLS ClientHello segment (240px) = 768px
d.o.append(f'<rect x="{X0}" y="{VY}" width="528" height="{VH}" fill="{INFO}12" stroke="{INFO}" stroke-width="1.2"/>')
d.t(X0 + 264, VY + 24, "PROXY TCP4 198.51.100.10 203.0.113.5 54321 443\\r\\n", 11, INK, MONO, "middle", 600)
d.t(X0 + 264, VY + 44, "v1 텍스트 48B · 최대 107B", 13, INFO, KR, "middle")

d.o.append(f'<rect x="{X0 + 528}" y="{VY}" width="240" height="{VH}" fill="{OK}12" stroke="{OK}" stroke-width="1.2"/>')
d.t(X0 + 648, VY + 24, "0x16 03 01 …", 12, OK, MONO, "middle", 600)
d.t(X0 + 648, VY + 44, "TLS ClientHello", 12, INK, MONO, "middle")

# Separator between v1 strip and v2 bit-grid
d.line(12, 180, 948, 180, RULE, 0.9)

# ==============================================================================
# MAIN GRID: PROXY protocol v2 (64b/row fixed bit scale) + TLS ClientHello
# ==============================================================================
RULER_Y = 232
d.t(X0, 204, "V2 BIT BOUNDARY · 64b (8B) / ROW", 11, MUTED, MONO, "start")
d.o.append('<g data-packet-axis="64" data-packet-source="HAProxy PROXY protocol v2 + RFC 8446">')
d.o.append(
    f'<line data-packet-baseline="true" x1="{X0}" y1="{RULER_Y}" '
    f'x2="{X0 + ROW_W}" y2="{RULER_Y}" stroke="{MUTED}" stroke-width="1.4"/>'
)
for b in range(0, BITS_PER_ROW + 1, 8):
    tx = X0 + b * S
    d.o.append(f'<g data-bit-boundary="{b}">')
    d.o.append(f'<line x1="{tx}" y1="{RULER_Y - 6}" x2="{tx}" y2="{RULER_Y + 6}" stroke="{MUTED}" stroke-width="1.2"/>')
    d.t(tx, RULER_Y - 12, str(b), 11, MUTED, MONO, "middle")
    d.o.append("</g>")
d.o.append("</g>")


def draw_row(y, row_id, base_bit, row_tag, row_sub, fields):
    d.o.append(f'<g data-packet-row="{row_id}">')
    d.o.append(
        f'<text data-packet-row-label="true" x="{X0 - 16}" y="{y + 26}" text-anchor="end" '
        f'font-family="{MONO}" font-size="12" font-weight="600" fill="{INK}">{row_tag}</text>'
    )
    d.t(X0 - 16, y + 48, row_sub, 13, MUTED, KR, "end")
    acc_bits = 0
    for fid, name, val, rel_off, wid, col, focal in fields:
        assert rel_off == acc_bits, (row_id, fid, rel_off, acc_bits)
        acc_bits += wid
        abs_off = base_bit + rel_off
        fx = X0 + rel_off * S
        fw = wid * S
        fill = f"{ACC}14" if focal else (f"{col}12" if col in (INFO, OK, WARN) else PAPER2)
        stroke = ACC if focal else (col or RULE)
        sw = 1.6 if focal else (1.2 if col else 1.0)
        nc = ACC if focal else (col or INK)
        d.o.append(
            f'<g data-packet-field="{fid}" data-field-name="{name}" '
            f'data-bit-offset="{abs_off}" data-bit-width="{wid}">'
        )
        d.o.append(f'<rect x="{fx}" y="{y}" width="{fw}" height="{ROW_H}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        cx = fx + fw / 2
        d.o.append(
            f'<text data-packet-label="name" x="{cx}" y="{y + 22}" text-anchor="middle" '
            f'font-family="{KR if is_kr(name) else MONO}" font-size="{13 if is_kr(name) else 12}" '
            f'font-weight="600" fill="{nc}">{name}</text>'
        )
        vfam = KR if is_kr(val) else MONO
        d.t(cx, y + 41, val, 13 if is_kr(val) else 11, INK if focal or col else MUTED, vfam, "middle")
        rng = f"{abs_off}–{abs_off + wid - 1}"
        d.o.append(
            f'<text data-packet-label="range" x="{cx}" y="{y + 58}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" fill="{MUTED}">{rng}</text>'
        )
        d.o.append("</g>")
    assert acc_bits == BITS_PER_ROW, (row_id, acc_bits)
    d.o.append("</g>")


# Row 0: bytes 0..7 (bits 0..63) — v2 12B signature part 1 (8B)
Y0 = 252
draw_row(Y0, "0", 0, "0b", "v2 서명 앞", [
    ("sig_hi", "sig[0..7] (8B)", "0D 0A 0D 0A 00 0D 0A 51", 0, 64, ACC, True),
])

# Row 1: bytes 8..15 (bits 64..127) — v2 signature part 2 (4B) + ver_cmd + fam + len
Y1 = Y0 + ROW_H + 16  # 336
draw_row(Y1, "64", 64, "64b", "서명·메타", [
    ("sig_lo", "sig[8..11] (4B)", "55 49 54 0A (UIT\\n)", 0, 32, ACC, True),
    ("ver_cmd", "ver|cmd", "0x21", 32, 8, WARN, False),
    ("fam", "fam", "0x11", 40, 8, WARN, False),
    ("len", "len (16b)", "0x000C (12B)", 48, 16, INFO, False),
])

# Row 2: bytes 16..23 (bits 128..191) — IPv4 src_addr + dst_addr
Y2 = Y1 + ROW_H + 16  # 420
draw_row(Y2, "128", 128, "128b", "IPv4 주소", [
    ("src_addr", "src_addr", "198.51.100.10", 0, 32, INFO, False),
    ("dst_addr", "dst_addr", "203.0.113.5", 32, 32, INFO, False),
])

# Row 3: bytes 24..31 (bits 192..255) — ports (4B) + TLS ClientHello start (byte 28 = bit 224)
Y3 = Y2 + ROW_H + 16  # 504
draw_row(Y3, "192", 192, "192b", "포트·TLS", [
    ("src_port", "src_port", "54321", 0, 16, INFO, False),
    ("dst_port", "dst_port", "443", 16, 16, INFO, False),
    ("tls_type", "TLS", "0x16", 32, 8, OK, False),
    ("tls_ver", "legacy_ver", "0x0301", 40, 16, OK, False),
    ("tls_len", "len[hi]", "uint16 hi", 56, 8, OK, False),
])

# Source & total bit caption
SRC_Y = Y3 + ROW_H + 28  # 600
d.o.append(
    f'<text data-packet-source-label="true" x="{X0}" y="{SRC_Y}" font-family="{MONO}" '
    f'font-size="11" fill="{MUTED}">HAProxy PROXY protocol §2.1·§2.2 · v2 IPv4 28B (224b) + TLS 0x16</text>'
)

d.legend(
    LEG_Y,
    [
        ("v2 12B 고정 서명 (focal)", ACC),
        ("ver/cmd · fam", WARN),
        ("길이 · 주소 · 포트", INFO),
        ("TLS ClientHello", OK),
    ],
)

out_path = ASSETS / "01-05.proxy-protocol-wire.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")

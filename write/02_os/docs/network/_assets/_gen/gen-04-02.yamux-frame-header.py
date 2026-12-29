#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: HashiCorp yamux spec (spec.md), hashicorp/yamux const.go (12B Big-Endian header, Flags bitmask)
# 타입 스펙: type-packet-structure
"""yamux 12바이트(96비트) 고정 헤더와 16비트 Flags 비트 배치를 32비트 행 스케일로 표현한다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 12바이트 헤더 필드 길이 검증 (HashiCorp yamux spec.md)
FIELDS_BITS = (8, 8, 16, 32, 32)
assert sum(FIELDS_BITS) == 96 and sum(FIELDS_BITS) // 8 == 12


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class PacketD(D):
    """dd.py 무수정으로 13px 한글 lead·legend와 packet-structure 계약을 지원하는 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        self.o[0] = self.o[0].replace(
            'role="img"',
            'role="img" data-diagram-type="packet-structure"',
        )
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


W, H = 960, 568
LEG_Y = 524
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

X0 = 96
PX_PER_BIT = 26  # 32 * 26 = 832 -> X_END = 928
X_END = X0 + 32 * PX_PER_BIT
assert X_END == 928

d = PacketD(
    W,
    H,
    "YAMUX SPEC · 12-BYTE BIG-ENDIAN HEADER",
    "yamux 12바이트 프레임 헤더와 Flags 비트 배치",
    "HashiCorp yamux의 12바이트(96비트) 고정 헤더는 네트워크 바이트 순서(Big-Endian)로 "
    "Version(0–7, 1B), Type(8–15, 1B), Flags(16–31, 2B), StreamID(32–63, 4B), Length(64–95, 4B)를 배치한다. "
    "Flags 하위 4비트는 비트 28 RST(0x8), 29 FIN(0x4), 30 ACK(0x2), 31 SYN(0x1)을 나타낸다.",
    lead="모든 필드는 Big-Endian 32비트 행으로 정렬되며 하위 4비트가 스트림 상태(SYN·ACK·FIN·RST)를 제어합니다",
)

# 1. Bit-boundary ruler (0..32, exclusive upper bound 32)
RULER_Y = 120
d.o.append('<g data-packet-axis="32" data-packet-source="HashiCorp yamux spec.md">')
d.o.append(
    f'<line data-packet-baseline="true" x1="{X0}" y1="{RULER_Y}" x2="{X_END}" y2="{RULER_Y}" '
    f'stroke="{MUTED}" stroke-width="1.4"/>'
)
for b in (0, 8, 16, 24, 32):
    bx = X0 + b * PX_PER_BIT
    d.o.append(f'<g data-bit-boundary="{b}">')
    d.line(bx, RULER_Y - 6, bx, RULER_Y + 6, MUTED, 1.4)
    d.t(bx, RULER_Y - 14, str(b), 12, MUTED, MONO, "middle")
    d.o.append("</g>")
d.o.append("</g>")


def draw_field(fid, name, offset, width, row_offset, y, h, range_txt, sub_txt, color, focal=False):
    fx = X0 + (offset - row_offset) * PX_PER_BIT
    fw = width * PX_PER_BIT
    sw = 1.5 if focal else 1.1
    op = "16" if focal else "10"
    d.o.append(
        f'<g data-packet-field="{fid}" data-field-name="{name}" '
        f'data-bit-offset="{offset}" data-bit-width="{width}">'
    )
    d.o.append(
        f'<rect x="{fx}" y="{y}" width="{fw}" height="{h}" '
        f'fill="{color}{op}" stroke="{color}" stroke-width="{sw}"/>'
    )
    cx = fx + fw / 2
    d.o.append(
        f'<text data-packet-label="name" x="{cx}" y="{y + 24}" text-anchor="middle" '
        f'font-family="{MONO}" font-size="14" font-weight="600" fill="{color if focal else INK}">{name}</text>'
    )
    d.o.append(
        f'<text data-packet-label="range" x="{cx}" y="{y + 42}" text-anchor="middle" '
        f'font-family="{MONO}" font-size="11" fill="{MUTED}">{range_txt}</text>'
    )
    if sub_txt:
        fam = KR if any("가" <= ch <= "힣" for ch in sub_txt) else MONO
        sz = 13 if fam == KR else 11
        d.t(cx, y + 62, sub_txt, sz, color if focal else MUTED, fam, "middle")
    d.o.append("</g>")


# 2. Row 0 (bits 0..31, y=136, h=72)
R0_Y, R0_H = 136, 72
d.o.append('<g data-packet-row="0">')
d.o.append(
    f'<text data-packet-row-label="true" x="76" y="{R0_Y + 40}" text-anchor="end" '
    f'font-family="{MONO}" font-size="12" fill="{MUTED}">0</text>'
)
draw_field("version", "Version", 0, 8, 0, R0_Y, R0_H, "0–7 / 8b (1B)", "0x00", INFO)
draw_field("type", "Type", 8, 8, 0, R0_Y, R0_H, "8–15 / 8b (1B)", "0x0..0x3", INFO)
draw_field("flags", "Flags", 16, 16, 0, R0_Y, R0_H, "16–31 / 16b (2B)", "스트림 제어", ACC, focal=True)
d.o.append("</g>")

# 3. Row 1 (bits 32..63, y=212, h=72)
R1_Y, R1_H = 212, 72
d.o.append('<g data-packet-row="32">')
d.o.append(
    f'<text data-packet-row-label="true" x="76" y="{R1_Y + 40}" text-anchor="end" '
    f'font-family="{MONO}" font-size="12" fill="{MUTED}">32</text>'
)
draw_field("stream_id", "StreamID", 32, 32, 32, R1_Y, R1_H, "32–63 / 32b (4B)", "0=세션 · 홀수=클라 · 짝수=서버", INFO)
d.o.append("</g>")

# 4. Row 2 (bits 64..95, y=288, h=72)
R2_Y, R2_H = 288, 72
d.o.append('<g data-packet-row="64">')
d.o.append(
    f'<text data-packet-row-label="true" x="76" y="{R2_Y + 40}" text-anchor="end" '
    f'font-family="{MONO}" font-size="12" fill="{MUTED}">64</text>'
)
draw_field("length", "Length", 64, 32, 64, R2_Y, R2_H, "64–95 / 32b (4B)", "Data=크기 · WinUpd=증분", INFO)
d.o.append("</g>")

# 5. Flags 16-bit detail band (y=404, h=64; 16 bits * 52px = 832px)
d.t(X0, 392, "Flags 16b 상세 (Big-Endian)", 13, ACC, KR, "start", 600)
FY, FH = 404, 64
B16 = 52  # 16 * 52 = 832

d.o.append(
    f'<rect x="{X0}" y="{FY}" width="{12 * B16}" height="{FH}" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(X0 + 6 * B16, FY + 28, "Reserved (0)", 13, MUTED, MONO, "middle", 600)
d.t(X0 + 6 * B16, FY + 48, "16–27 / 12b", 11, MUTED, MONO, "middle")

flag_bits = [
    (12, "RST", "0x8", BAD),
    (13, "FIN", "0x4", WARN),
    (14, "ACK", "0x2", OK),
    (15, "SYN", "0x1", OK),
]
for idx, fname, fhex, col in flag_bits:
    fx = X0 + idx * B16
    d.o.append(
        f'<rect x="{fx}" y="{FY}" width="{B16}" height="{FH}" '
        f'fill="{col}18" stroke="{col}" stroke-width="1.2"/>'
    )
    d.t(fx + B16 / 2, FY + 28, fname, 12, col, MONO, "middle", 600)
    d.t(fx + B16 / 2, FY + 48, fhex, 11, MUTED, MONO, "middle")

# Source label (packet-structure contract)
d.o.append(
    f'<text data-packet-source-label="true" x="{X0}" y="496" text-anchor="start" '
    f'font-family="{MONO}" font-size="11" fill="{MUTED}">HashiCorp yamux spec.md · 96 bits (12B)</text>'
)

# Legend
d.legend(
    LEG_Y,
    [
        ("헤더 필드", INFO),
        ("Flags (초점)", ACC),
        ("개설 · 수락", OK),
        ("절반 종료", WARN),
        ("강제 리셋", BAD),
    ],
)

d.save("04-02.yamux-frame-header.svg")

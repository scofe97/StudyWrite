#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 9000 §5.1·§8.1·§8.2·§9.2·§9.3·§9.5·§19.15·§19.17·§19.18 (Connection Migration, NEW_CONNECTION_ID, PATH_CHALLENGE/RESPONSE)
# 타입 스펙: type-sequence
"""단말이 Wi-Fi에서 LTE로 전환할 때 예비 CID와 PATH_CHALLENGE/PATH_RESPONSE 검증으로 QUIC 연결을 유지하는 시퀀스."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class QuicSeq(Seq):
    """dd.py 무수정으로 13px 한글 스택·activation bar·legend를 지원하는 시퀀스 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(self, names, y0=100, lane_w=216):
        self.LX = {}
        n = len(names)
        span = (self.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if is_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 40, sub, 11, MUTED, MONO)
        self.lane_top = y0 + 48
        return self.LX

    def activation(self, a, y1, y2, fill_c=INK, stroke_c=MUTED):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{fill_c}14" stroke="{stroke_c}" stroke-width="0.8"/>'
        )

    def msg_at(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d_dir} {y} L {x2 - 10 * d_dir} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        fam = KR if is_kr(label) else MONO
        sz = 13 if is_kr(label) else 11
        self.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if is_kr(sub) else MONO
            ssz = 12 if is_kr(sub) else 11
            self.t(mx, y + 18, sub, ssz, MUTED, sfam)

    def state_box(self, a, txt, y, c, focal=False):
        x = self.LX[a]
        kr = is_kr(txt)
        sz = 13 if kr else 11
        w = int(text_w(txt, sz)) + 24
        sw = 1.5 if focal else 1.1
        op = "18" if focal else "14"
        self.o.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - 14}" width="{w:.1f}" height="28" rx="4" '
            f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if kr else MONO, "middle", 600 if focal else 400)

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


W, H = 920, 636
LEG_Y = 592
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = QuicSeq(
    W,
    H,
    "RFC 9000 · QUIC CONNECTION MIGRATION",
    "Wi-Fi에서 LTE로 전환할 때 QUIC 경로 검증 시퀀스",
    "단말 Wi-Fi(198.51.100.10:51234)가 QUIC 서버(192.0.2.50:443)와 DCID=0x1b20으로 통신 중 "
    "예비 CID 0x4a7f를 발급받는다. LTE(203.0.113.45:60120)로 전환한 뒤 동일 연결의 예비 DCID=0x4a7f로 "
    "패킷을 보내고, 서버의 PATH_CHALLENGE(8B)에 PATH_RESPONSE로 응답해 핸드셰이크 없이 경로를 확정한다.",
    lead="IP·포트가 바뀌어도 서버가 미리 발급한 같은 연결의 CID와 PATH_CHALLENGE 검증으로 세션을 이어 갑니다",
)

# 시작 트리거
d.t(16, 100, "시작: Wi-Fi → LTE 전환", 13, INFO, KR, "start", 600)

# 3 참여자 레인 (x = 132, 460, 788 — 모두 4의 배수)
d.lanes(
    [
        ("단말 Wi-Fi", "198.51.100.10:51234"),
        ("단말 LTE", "203.0.113.45:60120"),
        ("QUIC 서버", "192.0.2.50:443"),
    ],
    y0=116,
    lane_w=216,
)

RAIL_BOT = 576
# 라이프라인: 상태 박스를 관통하지 않도록 구간 분리
d.line(d.LX["단말 Wi-Fi"], d.lane_top + 6, d.LX["단말 Wi-Fi"], 284, RULE, 1.0, "3 6")
d.line(d.LX["단말 LTE"], d.lane_top + 6, d.LX["단말 LTE"], 284, RULE, 1.0, "3 6")
d.line(d.LX["단말 LTE"], 324, d.LX["단말 LTE"], RAIL_BOT, RULE, 1.0, "3 6")
d.line(d.LX["QUIC 서버"], d.lane_top + 6, d.LX["QUIC 서버"], 372, RULE, 1.0, "3 6")
d.line(d.LX["QUIC 서버"], 412, d.LX["QUIC 서버"], RAIL_BOT, RULE, 1.0, "3 6")

# Activation bars
d.activation("QUIC 서버", 192, 260)
d.activation("QUIC 서버", 336, 360, fill_c=ACC, stroke_c=ACC)
d.activation("단말 LTE", 436, 512)
d.activation("QUIC 서버", 496, 568, fill_c=OK, stroke_c=OK)

# 1. 기존 Wi-Fi 1-RTT 통신
d.msg_at(
    "단말 Wi-Fi",
    "QUIC 서버",
    "1. STREAM · DCID=0x1b20",
    200,
    c=INFO,
    mk="info",
    sub="기존 세션",
    lx=296,
)

# 2. 서버 예비 CID 발급 (RFC 9000 §9.5 능동 전환 시 CID 교체 대비)
d.msg_at(
    "QUIC 서버",
    "단말 Wi-Fi",
    "2. NEW_CONNECTION_ID",
    252,
    c=INFO,
    mk="info",
    dash="4 3",
    sub="예비 0x4a7f",
    lx=296,
)

# LTE 전환 상태
d.state_box("단말 LTE", "LTE 전환 · 새 IP:포트", 304, WARN)

# 3. LTE에서 동일 세션의 예비 DCID=0x4a7f로 첫 1-RTT 패킷 전송 (FOCAL 1곳)
d.msg_at(
    "단말 LTE",
    "QUIC 서버",
    "3. STREAM · DCID=0x4a7f",
    348,
    c=ACC,
    mk="acc",
    sub="동일 연결 · 새 CID",
)

# 서버 미검증 경로 상태 (RFC 9000 §8.1·§9.3.1)
d.state_box("QUIC 서버", "미검증 · 3배 전송 제한", 392, WARN)

# 4. 서버 -> LTE: PATH_CHALLENGE (8B 엔트로피, 데이터그램 1200B 이상)
d.msg_at(
    "QUIC 서버",
    "단말 LTE",
    "4. PATH_CHALLENGE",
    448,
    c=WARN,
    mk="warn",
    sub="8B · 데이터그램 ≥1200B",
)

# 5. LTE -> 서버: PATH_RESPONSE (dashed return + filled arrowhead)
d.msg_at(
    "단말 LTE",
    "QUIC 서버",
    "5. PATH_RESPONSE",
    504,
    c=OK,
    mk="ok",
    dash="4 3",
    sub="8B 에코",
)

# 6. 경로 확정 및 전송 재개
d.msg_at(
    "QUIC 서버",
    "단말 LTE",
    "6. 경로 확정 · 전송 제한 해제",
    560,
    c=OK,
    mk="ok",
    dash="4 3",
)

# Legend
d.legend(
    LEG_Y,
    [
        ("기존 Wi-Fi 세션", INFO),
        ("CID 전환 (초점)", ACC),
        ("경로 검증 대기", WARN),
        ("경로 확정 · 재개", OK),
    ],
)

d.save("04-02.quic-connection-migration.svg")

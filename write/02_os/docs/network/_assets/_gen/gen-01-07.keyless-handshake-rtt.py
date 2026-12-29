#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 8446 §2·§4.4.3 (RFC 9846 §2·§4.5.2), Cloudflare Keyless SSL 기술 글 (동기 원격 서명 +1 RTT 및 세션 재개 완화)
# 타입 스펙: type-sequence
"""클라이언트·TLS 종단자·원격 서명 서버 간 Keyless TLS 1.3 핸드셰이크와 원격 서명 +1 RTT 왕복 순서를 보인다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class SeqFlow(Seq):
    """dd.py 무수정으로 한글 스택·13px 크기·OPT 프레임·활성화 바를 지원하는 시퀀스 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(self, names, centers, y0=96, lane_w=224):
        self.LX = {}
        for (nm, sub), x in zip(names, centers):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 52, PAPER2, RULE, 1.0)
            self.t(x, y0 + 22, nm, 14, INK, KR, "middle", 600)
            self.t(x, y0 + 42, sub, 13 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 52
        return self.LX

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}0F" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def pill(self, a, txt, y, c):
        x = self.LX[a]
        kr = has_kr(txt)
        sz = 13 if kr else 11
        w = int(text_w(txt, sz)) + 24
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 13}" width="{w}" height="26" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if kr else MONO, "middle", 600)

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        kr = has_kr(label)
        self.t(mx, y - 10, label, 13 if kr else 11, c, KR if kr else MONO, "middle", 600)
        if sub:
            skr = has_kr(sub)
            self.t(mx, y + 18, sub, 13 if skr else 11, MUTED, KR if skr else MONO)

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


W, H = 960, 756
LEG_Y = 708
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = SeqFlow(
    W,
    H,
    "KEYLESS TLS 1.3 · REMOTE SIGNING HANDSHAKE (+1 RTT)",
    "Keyless TLS 1.3 핸드셰이크와 원격 서명 왕복",
    "클라이언트가 ClientHello(key_share)를 보내면(1) TLS 종단자가 ECDHE 공유 비밀과 Transcript-Hash를 계산한다(2). "
    "신규 핸드셰이크에서는 OPT 구간에서 종단자가 원격 서명 서버로 서명을 요청하고(3) 개인키로 서명한 CertificateVerify를 "
    "돌려받아(+1 RTT, 4) ServerHello·CertificateVerify·Finished를 응답한다(5). 클라이언트가 서명을 검증하고 "
    "Client Finished를 보낸 뒤(6) 양단만 활성화된 세션 키로 암호화 통신을 시작한다(7).",
    lead="신규 핸드셰이크마다 종단자와 서명 서버 사이에 동기 왕복(+1 RTT)이 더해지며, 서명 서버는 세션 키를 갖지 못합니다",
)

CENTERS = (160, 480, 800)
d.lanes(
    [
        ("클라이언트", "Client"),
        ("TLS 종단자", "ECDHE 비밀 보유"),
        ("원격 서명 서버", "인증서 개인키 보유"),
    ],
    CENTERS,
    y0=96,
    lane_w=224,
)
d.rails(692)

# 시작 트리거
d.t(320, 168, "시작: TLS 1.3 연결", 13, INFO, KR, "middle", 600)

# 1. ClientHello
d.msg(
    "클라이언트",
    "TLS 종단자",
    "1 ClientHello",
    208,
    INFO,
    "info",
    sub="key_share · SNI",
)

# 2. Local ECDHE + Transcript-Hash (pill, no overlapping act)
d.pill("TLS 종단자", "2 ECDHE·Hash 산출", 256, INFO)

# OPT frame: Remote signing (+1 RTT on full handshake)
FX, FY, FW, FH = 440, 288, 404, 168
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "OPT", 8, MUTED, MONO, "middle", 600)
d.t(FX + 52, FY + 38, "[신규 연결 · +1 RTT]", 13, WARN, KR, "start", 600)

# 3. Remote sign request
d.msg(
    "TLS 종단자",
    "원격 서명 서버",
    "3 원격 서명 요청",
    360,
    WARN,
    "warn",
    sub="Transcript-Hash",
)
d.act("원격 서명 서버", 360, 424)

# 4. FOCAL: CertificateVerify signature return
d.msg(
    "원격 서명 서버",
    "TLS 종단자",
    "4 CertificateVerify",
    424,
    ACC,
    "acc",
    dash="4 3",
    sub="개인키 서명 반환",
)

# 5. ServerHello + CertificateVerify + Finished
d.msg(
    "TLS 종단자",
    "클라이언트",
    "5 ServerHello·서명",
    496,
    OK,
    "ok",
    dash="4 3",
    sub="Finished 포함",
)

# 6. Client Finished
d.msg(
    "클라이언트",
    "TLS 종단자",
    "6 Client Finished",
    556,
    OK,
    "ok",
    sub="서명 검증 완료",
)

# 상태 pills (act 와 완전 분리)
d.pill("클라이언트", "세션 키 활성", 608, OK)
d.pill("TLS 종단자", "세션 키 활성", 608, OK)
d.pill("원격 서명 서버", "세션 키 없음", 608, BAD)

# 7. Application Data
d.msg(
    "클라이언트",
    "TLS 종단자",
    "7 Application Data",
    664,
    OK,
    "ok",
    sub="세션 키 암호화",
)

d.legend(
    LEG_Y,
    [
        ("평문 협상 · 계산", INFO),
        ("원격 서명 (+1 RTT)", WARN),
        ("서명 반환 (초점)", ACC),
        ("세션 암호화", OK),
        ("세션 키 없음", BAD),
    ],
)

d.save("01-07.keyless-handshake-rtt.svg")

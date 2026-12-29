#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 8555 §7.4·§8.1·§8.4(DNS-01 TXT SHA-256 base64url), RFC 8659 §3(CAA), Let's Encrypt Multi-Perspective Validation
# 타입 스펙: type-sequence
"""ACME 클라이언트·공인 CA·권한 DNS 서버 간 DNS-01 와일드카드 인증서 발급 시퀀스."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class SeqFlow(Seq):
    """dd.py 무수정으로 한글 스택·13px 크기·LOOP 프레임·활성화 바를 지원하는 시퀀스 렌더러."""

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
        w = int(text_w(txt, sz)) + 20
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 11}" width="{w}" height="22" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(x, y + 4, txt, sz, c, KR if kr else MONO, "middle", 600)

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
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


W, H = 960, 768
LEG_Y = 720
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = SeqFlow(
    W,
    H,
    "RFC 8555 §8.4 · DNS-01 VALIDATION SEQUENCE",
    "DNS-01 와일드카드 인증서 발급 시퀀스",
    "ACME 클라이언트가 공인 CA에 *.example.com 주문을 요청하고(1) dns-01 토큰을 받는다(2). "
    "클라이언트는 keyAuthorization의 SHA-256 base64url 값을 _acme-challenge.example.com TXT 레코드로 "
    "권한 DNS 서버에 등록하고(3) CA에 검증 준비를 통지한다(4). 공인 CA는 다중 시점에서 TXT와 CAA 레코드를 "
    "조회해(5) 일치 응답을 확인한 뒤(6) 주문을 ready로 전환한다. 클라이언트가 CSR로 finalize를 요청하면(7) "
    "CA가 *.example.com 인증서를 발급한다(8).",
    lead="클라이언트가 _acme-challenge TXT를 등록하면 공인 CA가 다중 시점에서 조회·검증 후 발급합니다",
)

CENTERS = (160, 480, 800)
d.lanes(
    [
        ("ACME 클라이언트", "JWS 계정 키"),
        ("공인 CA (ACME)", "다중 시점 검증"),
        ("권한 DNS 서버", "example.com 존"),
    ],
    CENTERS,
    y0=96,
    lane_w=224,
)
d.rails(700)

# 시작 트리거
d.t(16, 172, "시작: 와일드카드 주문", 13, INFO, KR, "start", 600)

# 1. Order 요청
d.msg("ACME 클라이언트", "공인 CA (ACME)", "1 newOrder", 204, INFO, "info", sub="*.example.com")

# 2. 토큰 수신
d.msg("공인 CA (ACME)", "ACME 클라이언트", "2 dns-01 token", 268, INFO, "info", dash="4 3")

# 3. TXT 등록 (CA 유휴 구간을 가로지름, 라벨은 480..800 빈 구간에 배치)
d.msg(
    "ACME 클라이언트",
    "권한 DNS 서버",
    "3 TXT 등록",
    320,
    WARN,
    "warn",
    sub="_acme-challenge",
    lx=640,
)

# 4. 검증 준비 통지
d.msg("ACME 클라이언트", "공인 CA (ACME)", "4 검증 준비 통지", 376, INFO, "info", sub="POST chall {}")

# LOOP 프레임: CA <-> 권한 DNS 다중 시점 검증 (클라이언트 제외, 가드 라벨이 CA 생명선 왼쪽에 안착)
FX, FY, FW, FH = 344, 412, 540, 120
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="48" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 24, FY + 12, "LOOP", 8, MUTED, MONO, "middle", 600)
d.t(FX + 12, FY + 36, "[다중 시점 검증]", 13, WARN, KR, "start", 600)

d.act("공인 CA (ACME)", 464, 524)
d.msg("공인 CA (ACME)", "권한 DNS 서버", "5 TXT · CAA 조회", 476, WARN, "warn")
d.msg("권한 DNS 서버", "공인 CA (ACME)", "6 SHA-256 일치", 516, OK, "ok", dash="4 3")

# Order ready 상태 pill (act 구간과 완전 분리)
d.pill("공인 CA (ACME)", "order: ready", 564, OK)

# 7. CSR Finalize & 8. 인증서 발급 (FOCAL 1곳)
d.act("공인 CA (ACME)", 604, 672)
d.msg("ACME 클라이언트", "공인 CA (ACME)", "7 finalize (CSR)", 612, INFO, "info")
d.msg("공인 CA (ACME)", "ACME 클라이언트", "8 인증서 발급", 664, ACC, "acc", sub="*.example.com")

d.legend(
    LEG_Y,
    [
        ("ACME 제어 요청", INFO),
        ("DNS 등록 · 조회", WARN),
        ("검증 통과 · ready", OK),
        ("최종 발급 (초점)", ACC),
    ],
)

d.save("01-06.dns01-validation-flow.svg")

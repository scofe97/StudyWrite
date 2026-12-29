#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 8446 §4.4.3·§7.1 (RFC 9846 §4.5.2·§7.1) CertificateVerify 서명과 ECDHE·HKDF 세션 키 분리
# 타입 스펙: type-architecture
"""클라이언트·TLS 종단자·원격 서명 키 서버 3개 존에서 ECDHE 세션 키와 CertificateVerify 장기 서명 키의 물리적 분리 경계를 보인다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


def zone_w(txt, sz):
    return sum(
        sz * 0.88 if "가" <= ch <= "힣" else (sz * 0.30 if ch in " .·:/-()" else sz * 0.56)
        for ch in str(txt)
    )


class ArchD(D):
    """dd.py 무수정으로 zone·13px 한글 lead·legend를 지원하는 아키텍처 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def zone(self, x, y, w, h, label, size=13, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = has_kr(label)
        tw = int(zone_w(label, size)) + 16
        self.o.append(
            f'<rect x="{x + 12}" y="{y - int(size * 0.75)}" width="{tw}" '
            f'height="{int(size * 1.5)}" fill="{PAPER}"/>'
        )
        self.t(x + 20, y + int(size * 0.35), label, size, c, KR if kr else MONO, "start", 600)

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


W, H = 960, 480
LEG_Y = 436
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "KEYLESS TLS · SIGNING KEY VS SESSION KEY BOUNDARY",
    "서명 키와 세션 키의 물리적 소유 경계",
    "클라이언트, TLS 종단자, 원격 서명 키 서버 세 구역으로 나뉜다. "
    "상단에서 클라이언트와 TLS 종단자만 ECDHE key_share를 교환(1)해 HKDF 세션 키로 암호문을 주고받는다(5). "
    "원격 서명 키 서버는 ECDHE 비밀키가 없어 세션 키에 접근할 수 없다. "
    "하단에서 TLS 종단자가 Transcript-Hash를 보내면(2) 키 서버가 장기 인증서 개인키로 CertificateVerify 서명을 반환(3)하고 "
    "종단자가 클라이언트에 전달(4)해 CA 공개키로 검증한다.",
    lead="TLS 1.3은 세션 암호화(ECDHE·HKDF)와 신원 서명(CertificateVerify)을 분리해 키 서버가 평문을 풀지 못하게 합니다",
)

# 시작 트리거
d.t(16, 100, "시작: ClientHello", 13, INFO, KR, "start", 600)

# 1. 3개 신뢰 존 구획 (z-order: zones first)
ZY, ZH = 124, 288
d.zone(16, ZY, 224, ZH, "클라이언트", size=13, c=MUTED)
d.zone(344, ZY, 264, ZH, "TLS 종단자", size=13, c=MUTED)
d.zone(712, ZY, 232, ZH, "원격 서명 키 서버", size=13, c=MUTED)

# 2. 직각 화살표 (z-order: arrows before boxes)
# 1: key_share 교환 (Client -> Terminator)
d.arrow([(292, 184), (360, 184)], INFO, "info", 1.5)
d.arrow([(292, 184), (224, 184)], INFO, "info", 1.5)
d.t(292, 170, "1 key_share 교환", 13, INFO, KR, "middle", 700)

# 5: 세션 키 암호화 통신 (Terminator -> Client)
d.arrow([(292, 216), (224, 216)], OK, "ok", 1.5)
d.arrow([(292, 216), (360, 216)], OK, "ok", 1.5)
d.t(292, 238, "5 세션 암호문", 13, OK, KR, "middle", 600)

# 종단자 내부 연결: ECDHE -> Transcript-Hash
d.arrow([(476, 236), (476, 296)], MUTED, "ar", 1.2)
d.t(486, 270, "핸드셰이크 메시지 누적", 13, MUTED, KR, "start")

# 2: Transcript-Hash 전송 (Terminator -> Key Server)
d.arrow([(592, 316), (728, 316)], WARN, "warn", 1.5)
d.t(660, 302, "2 Hash 전송", 13, WARN, KR, "middle", 600)

# 3: CertificateVerify 서명 반환 (Key Server -> Terminator, dashed return)
d.arrow([(728, 352), (592, 352)], ACC, "acc", 1.6, dash="4 3")
d.t(660, 374, "3 서명 반환", 13, ACC, KR, "middle", 600)

# 4: CertificateVerify 전달 (Terminator -> Client, dashed return)
d.arrow([(360, 336), (224, 336)], INFO, "info", 1.5, dash="4 3")
d.t(292, 322, "4 CertVerify", 12, INFO, MONO, "middle", 700)

# 3. 노드 상자 (z-order: boxes on top)
# 상단 행: 세션 키 (y=160, h=76)
d.tone(32, 160, 192, 76, OK, r=6, op="12", sw=1.2)
d.t(128, 188, "ECDHE 임시 키", 13, OK, KR, "middle", 600)
d.t(128, 214, "key_share → HKDF", 11, INK, MONO, "middle")

d.tone(360, 160, 232, 76, OK, r=6, op="12", sw=1.2)
d.t(476, 188, "ECDHE · 세션 키", 13, OK, KR, "middle", 600)
d.t(476, 214, "key_share → HKDF", 11, INK, MONO, "middle")

d.tone(728, 160, 200, 76, BAD, r=6, op="10", sw=1.1)
d.t(828, 188, "세션 키 접근 불가", 13, BAD, KR, "middle", 600)
d.t(828, 214, "ECDHE 비밀 없음", 13, MUTED, KR, "middle")

# 하단 행: 신원 서명 (y=296, h=76)
d.tone(32, 296, 192, 76, INFO, r=6, op="12", sw=1.1)
d.t(128, 324, "서명 검증", 13, INFO, KR, "middle", 600)
d.t(128, 350, "인증서 공개키", 13, MUTED, KR, "middle")

d.tone(360, 296, 232, 76, WARN, r=6, op="12", sw=1.2)
d.t(476, 324, "트랜스크립트 해시", 13, WARN, KR, "middle", 600)
d.t(476, 350, "Transcript-Hash", 11, INK, MONO, "middle")

# FOCAL 1곳: 장기 인증서 개인키
d.tone(728, 296, 200, 76, ACC, r=6, op="1C", sw=1.6)
d.t(828, 324, "장기 인증서 개인키", 13, ACC, KR, "middle", 600)
d.t(828, 350, "CertificateVerify", 11, INK, MONO, "middle")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("공개 교환 · 검증", INFO),
        ("세션 키 영역", OK),
        ("서명 입력 해시", WARN),
        ("세션 키 미보유", BAD),
        ("장기 서명 키 (초점)", ACC),
    ],
)

d.save("01-07.keyless-sign-vs-session.svg")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 5280 §4.2.1.3(Key Usage)·§4.2.1.9(Basic Constraints pathlen:0)·§4.2.1.10(Name Constraints)·§6.1.4(l)-(m), OpenSSL 3.6.4 실측(error 25)
# 타입 스펙: type-architecture
"""오프라인 Root CA, pathlen:0 온라인 Intermediate CA, 서버 리프와 차단되는 3계층 하위 CA 위조 경로의 신뢰 경계를 보인다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class ArchD(D):
    """dd.py 무수정으로 구획(내부 헤더)·13px 한글 lead·legend를 지원하는 아키텍처 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def zone(self, x, y, w, h, label, size=13, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 16, y + 22, label, size, c, KR, "start", 600)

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


W, H = 960, 520
LEG_Y = 472
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "RFC 5280 · TWO-TIER PRIVATE CA HIERARCHY",
    "2계층 사설 CA 신뢰 경계와 pathlen:0 차단",
    "오프라인 Root CA 존, 온라인 Intermediate CA 존, 발급 대상 존 세 구역으로 나뉜다. "
    "Root CA는 공개 인증서 root.crt를 OS·JVM 신뢰 저장소에 1장 배포하고(1), "
    "Intermediate CA에 CA:TRUE, pathlen:0과 permitted;DNS:.internal 제약을 걸어 서명한다(2). "
    "Intermediate CA는 CA:FALSE 서버 리프 인증서(app.internal, serverAuth)를 발급한다(3a). "
    "3계층 하위 CA를 위조해 리프에 서명하려는 경로는 검증 시 pathlen:0 초과(error 25)로 차단된다(3b). "
    "중간 CA가 침해되어도 중간 CA만 폐기·재발급하고 Root 신뢰 저장소는 유지한다(4).",
    lead="오프라인 Root CA가 pathlen:0을 걸어 중간 CA의 3계층 하위 CA 위임을 검증 단계에서 차단합니다",
)

# 시작 트리거
d.t(16, 100, "시작: 사설 2계층 PKI 구축", 13, INFO, KR, "start", 600)

# 1. 3개 신뢰 존 구획 (z-order: zones first; 16px+ header gap before first node)
ZY, ZH = 116, 332
d.zone(16, ZY, 224, ZH, "오프라인 Root CA 존", size=13, c=INFO)
d.zone(348, ZY, 240, ZH, "온라인 Intermediate CA 존", size=13, c=ACC)
d.zone(696, ZY, 248, ZH, "발급 대상 · 검증 결과 존", size=13, c=MUTED)

# 2. 직각 화살표 (z-order: arrows before boxes)
# 1: Root CA -> OS·JVM 신뢰 저장소 (수직, 길이 60px, 존 내부 좌측 정렬로 테두리 여유 확보)
d.arrow([(104, 272), (104, 332)], INFO, "info", 1.5)
d.t(118, 306, "1 root.crt", 13, INFO, MONO, "start", 600)

# 2: Root CA -> Intermediate CA (수평, 길이 140px; 존 사이 240..348 = 108px)
d.arrow([(224, 212), (364, 212)], INFO, "info", 1.5)
d.t(294, 196, "2 pathlen:0", 13, INFO, MONO, "middle", 600)

# 3a: Intermediate CA -> 서버 리프 (수평, 길이 140px)
d.arrow([(572, 196), (712, 196)], OK, "ok", 1.5)
d.t(642, 180, "3a 리프 발급", 13, OK, KR, "middle", 600)

# 3b: Intermediate CA -> 3계층 하위 CA 차단 (직각 꺾임, 점선)
d.arrow([(572, 248), (608, 248), (608, 380), (712, 380)], BAD, "bad", 1.5, dash="4 3")
d.t(652, 364, "3b X 차단", 13, BAD, KR, "middle", 700)

# 4: Intermediate CA -> 침해 시 격리 교체 (수직, 길이 60px, 점선)
d.arrow([(444, 272), (444, 332)], WARN, "warn", 1.4, dash="4 3")
d.t(458, 306, "4 폐기 · 교체", 13, WARN, KR, "start", 600)

# 3. 노드 상자 (z-order: boxes on top)
# Zone 1 상단: Root CA
d.tone(32, 160, 192, 112, INFO, r=6, op="12", sw=1.2)
d.t(128, 186, "Root CA (신뢰 앵커)", 13, INFO, KR, "middle", 600)
d.t(128, 210, "CA:TRUE · 10년", 13, INK, KR, "middle")
d.t(128, 232, "keyCertSign · cRLSign", 11, MUTED, MONO, "middle")
d.t(128, 256, "네트워크 격리 보관", 13, MUTED, KR, "middle")

# Zone 1 하단: OS·JVM 신뢰 저장소
d.tone(32, 332, 192, 96, INFO, r=6, op="10", sw=1.1)
d.t(128, 360, "OS · JVM 신뢰 저장소", 13, INK, KR, "middle", 600)
d.t(128, 386, "root.crt 1장 고정", 13, INFO, KR, "middle")
d.t(128, 410, "하위 교체 시 유지", 13, MUTED, KR, "middle")

# Zone 2 상단 (FOCAL 1곳): Intermediate CA
d.tone(364, 160, 208, 112, ACC, r=6, op="1A", sw=1.6)
d.t(468, 186, "Intermediate CA", 14, ACC, MONO, "middle", 700)
d.t(468, 210, "CA:TRUE, pathlen:0", 11, ACC, MONO, "middle", 600)
d.t(468, 232, "permitted;DNS:.internal", 11, INK, MONO, "middle")
d.t(468, 254, "keyCertSign · cRLSign", 11, MUTED, MONO, "middle")

# Zone 2 하단: 침해 격리
d.tone(364, 332, 208, 96, WARN, r=6, op="12", sw=1.2)
d.t(468, 360, "침해 시 폭발 반경", 13, WARN, KR, "middle", 600)
d.t(468, 386, "중간 CA만 폐기 · 재발급", 13, INK, KR, "middle")
d.t(468, 410, "전사 PC 재배포 불필요", 13, MUTED, KR, "middle")

# Zone 3 상단: 정상 서버 리프
d.tone(712, 160, 216, 112, OK, r=6, op="12", sw=1.2)
d.t(820, 186, "서버 리프 (app.crt)", 13, OK, KR, "middle", 600)
d.t(820, 210, "CA:FALSE · serverAuth", 11, INK, MONO, "middle")
d.t(820, 232, "SAN=DNS:app.internal", 11, MUTED, MONO, "middle")
d.t(820, 254, "digitalSignature", 11, MUTED, MONO, "middle")

# Zone 3 하단: 차단되는 3계층 하위 CA
d.tone(712, 332, 216, 96, BAD, r=6, op="14", sw=1.3)
d.t(820, 360, "3계층 하위 CA (차단)", 13, BAD, KR, "middle", 600)
d.t(820, 386, "Sub-CA → rogue.crt", 11, INK, MONO, "middle")
d.t(820, 410, "error 25 pathlen 초과", 13, BAD, KR, "middle", 600)

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("오프라인 Root · 신뢰", INFO),
        ("중간 CA 제약 (초점)", ACC),
        ("정상 리프 발급", OK),
        ("침해 격리 교체", WARN),
        ("pathlen:0 위반 차단", BAD),
    ],
)

d.save("01-09.two-tier-ca-hierarchy.svg")
print("ok 01-09.two-tier-ca-hierarchy.svg")

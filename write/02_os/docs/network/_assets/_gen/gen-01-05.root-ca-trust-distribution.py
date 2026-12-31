#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 5280, Microsoft AD GPO, Apple MDM, Mozilla ImportEnterpriseRoots, RHEL update-ca-trust, Debian update-ca-certificates, Oracle JDK 21 keytool/JSSE, Netty SslContextBuilder
# 타입 스펙: type-architecture
"""사내 Root CA 공개 인증서 1장(ca.crt)이 PC·브라우저, Linux 호스트 OS, 컨테이너·JVM 런타임으로 분기 배포되는 구조와 호스트 미전파·WebClient 자체 SslContext 경계를 보인다."""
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
        self.t(x + 16, y + 20, label, size, c, KR, "start", 600)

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


W, H = 960, 628
LEG_Y = 584
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "PRIVATE ROOT CA · TRUST STORE DISTRIBUTION",
    "사내 Root CA 분기 배포와 신뢰 경계",
    "사내 Root CA 공개 인증서 ca.crt 한 장이 세 갈래 신뢰 영역으로 배포되는 구조다. "
    "1번 경로는 Windows AD GPO와 macOS MDM으로 OS 신뢰 저장소에 배포되어 Chrome·Edge·Safari에 연동되고, "
    "Firefox 자체 NSS는 ImportEnterpriseRoots 정책을 켜야 함께 신뢰한다(1b). "
    "2번 경로는 Linux 호스트 OS에서 update-ca-trust 또는 update-ca-certificates로 시스템 번들을 갱신해 curl·openssl이 공유한다(2b). "
    "호스트 OS 번들은 컨테이너로 자동 전파되지 않는다. "
    "3번 경로는 컨테이너 이미지 빌드(Dockerfile keytool -importcert)나 -Djavax.net.ssl.trustStore로 JVM cacerts에 직접 반영하며, "
    "같은 JVM 안에서도 WebClient가 Netty 자체 SslContext(trustManager)를 따로 쓰면 경로가 분리되어 PKIX 오류가 난다(3b).",
    lead="ca.crt 1장을 배포해도 OS·Firefox·컨테이너·JVM 내부 경로마다 신뢰 저장소가 갈라집니다",
)

# 시작 트리거
d.t(16, 100, "시작: ca.crt 1장 분기 배포", 13, INFO, KR, "start", 600)

# 1. 3개 평면 신뢰 존 구획 (z-order: zones first, >=16px header gap)
d.zone(264, 116, 680, 128, "PC · 브라우저 신뢰 영역", size=13, c=OK)
d.zone(264, 260, 680, 124, "Linux 호스트 OS 영역", size=13, c=INFO)
d.zone(264, 432, 680, 136, "컨테이너 · JVM 런타임 영역", size=13, c=ACC)

# 2. 직각 화살표 (z-order: arrows before boxes)
# 1: Root CA -> PC OS 신뢰 저장소
d.arrow([(196, 296), (224, 296), (224, 194), (280, 194)], OK, "ok", 1.5)
d.t(244, 184, "1", 13, OK, MONO, "middle", 700)

# 1b: PC OS -> Firefox NSS (정책 조건부)
d.arrow([(556, 194), (652, 194)], WARN, "warn", 1.5, dash="4 3")
d.t(604, 182, "1b 정책 연동", 13, WARN, KR, "middle", 600)

# 2: Root CA -> Linux 호스트 OS 번들 (직선 수평 84px)
d.arrow([(196, 336), (280, 336)], INFO, "info", 1.5)
d.t(244, 326, "2", 13, INFO, MONO, "middle", 700)

# 2b: Linux OS 번들 -> curl·openssl (직선 수평 96px)
d.arrow([(556, 336), (652, 336)], INFO, "info", 1.5)
d.t(604, 324, "2b 번들 공유", 13, INFO, KR, "middle", 600)

# 호스트 OS -> 컨테이너·JVM 미전파 경계 (수직 점선 100px; x=512 로 Zone 3 헤더 회피)
d.arrow([(512, 372), (512, 472)], BAD, "bad", 1.5, dash="4 3")
d.t(524, 414, "X 호스트 OS 미전파", 13, BAD, KR, "start", 700)

# 3: Root CA -> 컨테이너·JVM cacerts (FOCAL 경로)
d.arrow([(196, 376), (224, 376), (224, 514), (280, 514)], ACC, "acc", 1.6)
d.t(244, 504, "3", 13, ACC, MONO, "middle", 700)

# 3b: JVM 기본 cacerts -> WebClient 자체 SslContext 미참조 (수평 점선 96px)
d.arrow([(556, 514), (652, 514)], BAD, "bad", 1.5, dash="4 3")
d.t(604, 502, "3b 미참조", 13, BAD, KR, "middle", 600)

# 3. 노드 상자 (z-order: boxes on top)
# 좌측 출발 노드: 사내 Root CA
d.tone(16, 268, 180, 136, INFO, r=6, op="14", sw=1.3)
d.t(106, 298, "사내 Root CA", 14, INFO, KR, "middle", 700)
d.t(106, 324, "ca.crt (공개 인증서)", 13, INK, KR, "middle")
d.t(106, 352, "ca.key 오프라인 보관", 13, MUTED, KR, "middle")
d.t(106, 378, "전사 1장 고정 배포", 13, MUTED, KR, "middle")

# Zone 1 좌: PC OS 신뢰 저장소
d.tone(280, 156, 276, 76, OK, r=6, op="12", sw=1.2)
d.t(418, 178, "OS 신뢰 저장소", 13, OK, KR, "middle", 600)
d.t(418, 200, "AD GPO · macOS MDM", 11, INK, MONO, "middle")
d.t(418, 220, "Chrome · Edge · Safari 연동", 13, MUTED, KR, "middle")

# Zone 1 우: Firefox NSS
d.tone(652, 156, 276, 76, WARN, r=6, op="12", sw=1.2)
d.t(790, 178, "Firefox 자체 NSS", 13, WARN, KR, "middle", 600)
d.t(790, 200, "ImportEnterpriseRoots", 11, INK, MONO, "middle")
d.t(790, 220, "정책 미설정 시 경고 유지", 13, MUTED, KR, "middle")

# Zone 2 좌: Linux 호스트 OS CA 번들
d.tone(280, 300, 276, 72, INFO, r=6, op="12", sw=1.2)
d.t(418, 322, "호스트 OS CA 번들", 13, INFO, KR, "middle", 600)
d.t(418, 344, "update-ca-trust", 11, INK, MONO, "middle")
d.t(418, 362, "update-ca-certificates", 11, MUTED, MONO, "middle")

# Zone 2 우: 시스템 라이브러리 CLI
d.tone(652, 300, 276, 72, INFO, r=6, op="10", sw=1.1)
d.t(790, 322, "시스템 라이브러리 CLI", 13, INK, KR, "middle", 600)
d.t(790, 344, "curl · openssl", 11, INFO, MONO, "middle")
d.t(790, 364, "호스트 OS 번들 자동 참조", 13, MUTED, KR, "middle")

# Zone 3 좌 (FOCAL 1곳): 컨테이너 · JVM cacerts
d.tone(280, 472, 276, 84, ACC, r=6, op="1A", sw=1.6)
d.t(418, 496, "컨테이너 · JVM cacerts", 13, ACC, KR, "middle", 700)
d.t(418, 520, "Dockerfile: keytool -importcert", 11, INK, MONO, "middle")
d.t(418, 542, "-Djavax.net.ssl.trustStore", 11, MUTED, MONO, "middle")

# Zone 3 우: WebClient 자체 SslContext 우회 주의
d.tone(652, 472, 276, 84, BAD, r=6, op="14", sw=1.3)
d.t(790, 496, "WebClient 자체 SslContext", 13, BAD, KR, "middle", 600)
d.t(790, 520, "Netty SslContext · trustManager", 11, INK, MONO, "middle")
d.t(790, 542, "CA 누락 시 이 호출만 PKIX 실패", 13, BAD, KR, "middle", 600)

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("Root CA · Linux OS", INFO),
        ("PC OS 자동 연동", OK),
        ("정책 조건부 연동", WARN),
        ("JVM·이미지 내장 (초점)", ACC),
        ("미전파 · 경로 분리", BAD),
    ],
)

d.save("01-05.root-ca-trust-distribution.svg")
print("ok 01-05.root-ca-trust-distribution.svg")

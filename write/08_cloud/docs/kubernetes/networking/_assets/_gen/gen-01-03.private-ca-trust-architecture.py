#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 오프라인 Root CA, cert-manager 네임스페이스(Intermediate CA Secret·ClusterIssuer·trust-manager Bundle), 워크로드 네임스페이스(개인키 포함 TLS Secret 대 공개 ca.crt 전용 ConfigMap)의 신뢰 경계 분리 아키텍처.
"""폐쇄망 Private CA Issuer 및 trust-manager 신뢰 전파 아키텍처 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 568
LEGEND_Y = 516
assert H - (LEGEND_Y + 24) >= 24

d = D(
    W,
    H,
    "CERT-MANAGER · PRIVATE CA & TRUST-MANAGER ARCHITECTURE",
    "폐쇄망 Private CA 서명과 trust-manager 신뢰 전파",
    "오프라인 Root CA 로 서명한 중간 CA Secret 을 cert-manager 네임스페이스에 격리하고, ClusterIssuer 가 워크로드 TLS Secret 을 발급하며 trust-manager Bundle 이 공개 ca.crt 만 워크로드 ConfigMap 으로 전파하는 신뢰 경계 분리 구조.",
    lead=None,
)
d.t(
    12,
    74,
    "서명용 중간 CA 개인키는 cert-manager 네임스페이스에 격리하고, 워크로드에는 공개 ca.crt 만 Bundle 로 전파한다",
    13,
    MUTED,
    KR,
    "start",
)


def draw_zone(x, y, w, h, label, size=13, c=MUTED):
    """dd.py 를 수정하지 않고 13px muted 영역 경계를 그린다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = sum((size * 0.96 if "가" <= ch <= "힣" else size * 0.62) for ch in str(label)) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.72}" width="{round(tw, 1)}" '
        f'height="{round(size * 1.44, 1)}" fill="{PAPER}"/>'
    )
    d.t(x + 20, y + round(size * 0.36, 1), label, size, c, KR if kr else MONO, "start", 600)


# 1) 3 flat trust-boundary zones (generous 92~104px gutters so arrow labels never touch zone borders)
Z_Y, Z_H = 112, 384
Z1_X, Z1_W = 20, 224
Z2_X, Z2_W = 336, 252
Z3_X, Z3_W = 692, 248

draw_zone(Z1_X, Z_Y, Z1_W, Z_H, "오프라인 · 외부 PKI", 13, MUTED)
draw_zone(Z2_X, Z_Y, Z2_W, Z_H, "ns: cert-manager (신뢰 원천)", 13, MUTED)
draw_zone(Z3_X, Z_Y, Z3_W, Z_H, "ns: app (워크로드)", 13, MUTED)

# Node boxes geometry (3 rows: y=156, 276, 396; h=80; vertical gap=40px)
R1_Y, R2_Y, R3_Y = 156, 276, 396
BH = 80

B1_X, B1_W = Z1_X + 16, Z1_W - 32  # 36, w=192 (right=228)
B2_X, B2_W = Z2_X + 16, Z2_W - 32  # 352, w=220 (right=572)
B3_X, B3_W = Z3_X + 16, Z3_W - 32  # 708, w=216 (right=924)

# Trigger label above Zone 1 top box
d.t(B1_X + B1_W // 2, R1_Y - 12, "시작: 사설 CA 부트스트랩", 13, WARN, KR, "middle", 600)

# 2) Arrows first (horizontal 122~134px, vertical 38px -> 38*4=152 >= 134)
# 1: Offline Root CA -> Secret corp-int-ca
d.arrow([(B1_X + B1_W, R1_Y + BH // 2), (B2_X - 2, R1_Y + BH // 2)], WARN, "warn", 1.5)
d.t((Z1_X + Z1_W + Z2_X) // 2, R1_Y + BH // 2 - 12, "1 중간 CA", 13, WARN, KR, "middle", 600)

# 2: Secret corp-int-ca -> ClusterIssuer corp-ca (vertical down)
d.arrow([(B2_X + B2_W // 2, R1_Y + BH), (B2_X + B2_W // 2, R2_Y - 2)], ACC, "acc", 1.6)
d.t(B2_X + B2_W // 2 + 10, R1_Y + BH + 24, "2 키·체인 참조", 13, ACC, KR, "start", 600)

# 3a: Certificate app-tls -> Secret app-tls (vertical down)
d.arrow([(B3_X + B3_W // 2, R1_Y + BH), (B3_X + B3_W // 2, R2_Y - 2)], INFO, "info", 1.5)
d.t(B3_X + B3_W // 2 + 10, R1_Y + BH + 24, "3a 발급 선언", 13, INFO, KR, "start", 600)

# 3b: ClusterIssuer corp-ca -> Secret app-tls (horizontal)
d.arrow([(B2_X + B2_W, R2_Y + BH // 2), (B3_X - 2, R2_Y + BH // 2)], INFO, "info", 1.5)
d.t((Z2_X + Z2_W + Z3_X) // 2, R2_Y + BH // 2 - 12, "3b 리프 서명", 13, INFO, KR, "middle", 600)

# 4a: Root public ca.crt -> trust-manager Bundle (horizontal)
d.arrow([(B1_X + B1_W, R3_Y + BH // 2), (B2_X - 2, R3_Y + BH // 2)], OK, "ok", 1.5)
d.t((Z1_X + Z1_W + Z2_X) // 2, R3_Y + BH // 2 - 12, "4a 공개 CA", 13, OK, KR, "middle", 600)

# 4b: trust-manager Bundle -> ConfigMap corp-ca-bundle (horizontal)
d.arrow([(B2_X + B2_W, R3_Y + BH // 2), (B3_X - 2, R3_Y + BH // 2)], OK, "ok", 1.5)
d.t((Z2_X + Z2_W + Z3_X) // 2, R3_Y + BH // 2 - 12, "4b CA 전파", 13, OK, KR, "middle", 600)


# 3) Node boxes
def draw_card(x, y, w, h, col, l1, l2, l3, focal=False):
    cx = x + w // 2
    d.box(x, y, w, h, PAPER, col if focal else RULE, 0.8, r=8)
    d.tone(x, y, w, h, col, r=8, op="18" if focal else "12", sw=1.6 if focal else 1.2)
    f1 = KR if any("가" <= ch <= "힣" for ch in l1) else MONO
    s1 = 13 if f1 == KR else 12
    d.t(cx, y + 24, l1, s1, col, f1, "middle", 600)
    f2 = KR if any("가" <= ch <= "힣" for ch in l2) else MONO
    s2 = 13 if f2 == KR else 11.5
    d.t(cx, y + 46, l2, s2, INK, f2, "middle")
    f3 = KR if any("가" <= ch <= "힣" for ch in l3) else MONO
    s3 = 13 if f3 == KR else 11.5
    d.t(cx, y + 66, l3, s3, MUTED, f3, "middle")


# Zone 1 nodes
draw_card(B1_X, R1_Y, B1_W, BH, WARN, "오프라인 Root CA", "root-ca.key 외부 격리", "pathlen:0 중간 CA 서명")
draw_card(B1_X, R3_Y, B1_W, BH, OK, "Root 공개 ca.crt", "개인키 미포함 PEM", "전사 신뢰 앵커 원천")

# Zone 2 nodes
draw_card(B2_X, R1_Y, B2_W, BH, ACC, "Secret: corp-int-ca", "tls.crt 체인 · tls.key", "IsCA: true · 서명 키 격리", focal=True)
draw_card(B2_X, R2_Y, B2_W, BH, INFO, "ClusterIssuer: corp-ca", "spec.ca.secretName", "클러스터 범위 · 키는 이 ns")
draw_card(B2_X, R3_Y, B2_W, BH, OK, "trust-manager Bundle", "sources: ca.crt 만 참조", "클러스터 범위 · ns 선택")

# Zone 3 nodes
draw_card(B3_X, R1_Y, B3_W, BH, INFO, "Certificate: app-tls", "issuerRef: corp-ca", "duration · renewBefore")
draw_card(B3_X, R2_Y, B3_W, BH, WARN, "Secret: app-tls", "tls.crt · tls.key · ca.crt", "개인키 포함 · 프록시용")
draw_card(B3_X, R3_Y, B3_W, BH, OK, "ConfigMap: corp-ca-bundle", "ca-certificates.crt", "공개 ca.crt 만 마운트")

# 4) Legend (13px KR)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("중간 CA 키 격리 (핵심)", ACC),
    ("개인키 보유 영역", WARN),
    ("CRD 서명 · 발급", INFO),
    ("공개 ca.crt 전파", OK),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 44 + int(sum(13 if "가" <= ch <= "힣" else 8 for ch in lab))

out = os.path.join(ASSETS, "01-03.private-ca-trust-architecture.svg")
d.save(out)
print("wrote", out, W, H)

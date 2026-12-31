#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Kubernetes 컨트롤 플레인 PKI 신뢰 경계와 TLS 인증서 제시 흐름 (화살표 의미 통일 · etcd CA 서명선 · kubelet 미검증 전제).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 664
assert W % 4 == 0 and H % 4 == 0


class ArchDoc(D):
    """폭 960 기준 한글 13px(1.35%) 이상을 유지하도록 lead 와 legend 를 오버라이드한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c, dashed in items:
            dash_attr = ' stroke-dasharray="3 2"' if dashed else ""
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"{dash_attr}/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


d = ArchDoc(
    W,
    H,
    "ARCHITECTURE · KUBERNETES PKI TRUST BOUNDARIES",
    "PKI 신뢰 경계와 컴포넌트 간 TLS 인증서 제시 흐름",
    "클라이언트, 컨트롤 플레인(/etc/kubernetes/pki), 워커 노드 세 신뢰 경계에서 "
    "모든 실선 화살표(1~5)는 인증서 제시 방향을 나타낸다. 서버 인증서 제시가 클라이언트 인증서 제시보다 먼저 일어나며, "
    "etcd/ca.crt 는 etcd 서버와 API 서버 etcd 클라이언트를 함께 서명하고, "
    "API 서버는 기본 설정에서 kubelet 서빙 인증서를 검증하지 않음을 보여 준다.",
    lead="실선(1~5)은 인증서 제시(서버 확인 선행), 점선은 CA 서명입니다 (kubelet 서빙은 기본 미검증)",
)

# 시작 요청 트리거 배지 (존 위 16px 여유)
d.box(16, 88, 192, 24, PAPER2, INFO, sw=1.1, r=12)
d.t(112, 105, "시작: kubectl 요청", 13, INFO, KR, "middle", 600)

# ── 1. 신뢰 경계 존 3개 (z-order: zones 먼저) ────────────────────────────────
d.zone(16, 132, 168, 228, "클라이언트", 13, MUTED)
d.zone(280, 132, 368, 460, "컨트롤 플레인 (PKI)", 13, MUTED)
d.zone(756, 132, 188, 228, "워커 노드", 13, MUTED)

# ── 2. 직교 화살표 (z-order: arrows 는 박스 뒤) ───────────────────────────────
# [실선 INFO 통일] 인증서 제시 (보유자 -> 검증자, RFC 8446 서버 확인 선행)
# 1: kube-apiserver -> kubectl (apiserver.crt 서버 인증서 제시)
d.arrow([(296, 204), (176, 204)], INFO, "info", 1.5)
# 2: kubectl -> kube-apiserver (admin.conf 클라이언트 인증서 제시)
d.arrow([(172, 260), (292, 260)], INFO, "info", 1.5)

# 3: etcd -> kube-apiserver (etcd/server.crt 서버 인증서 제시)
d.arrow([(544, 368), (544, 300)], INFO, "info", 1.5)
# 4: kube-apiserver -> etcd (apiserver-etcd-client.crt 클라이언트 인증서 제시)
d.arrow([(508, 296), (508, 364)], INFO, "info", 1.5)

# 5: kube-apiserver -> kubelet (apiserver-kubelet-client.crt 클라이언트 인증서 제시)
d.arrow([(560, 232), (764, 232)], INFO, "info", 1.5)

# [점선] CA 서명(발급) 관계 — 실선(인증서 제시)과 시각적으로 분리
# ca.crt -> kube-apiserver (apiserver.crt·kubelet 클라 서명)
d.arrow([(316, 504), (316, 300)], WARN, "warn", 1.3, dash="4 3")
# ca.crt -> kubectl (admin.conf 서명, ㄷ자 직교 우회)
d.arrow([(296, 540), (100, 540), (100, 296)], WARN, "warn", 1.3, dash="4 3")
# etcd/ca.crt -> kube-apiserver (apiserver-etcd-client 서명, 직교 우회)
d.arrow([(508, 504), (508, 472), (404, 472), (404, 300)], OK, "ok", 1.3, dash="4 3")
# etcd/ca.crt -> etcd (etcd/server.crt 서명)
d.arrow([(616, 504), (616, 440)], OK, "ok", 1.3, dash="4 3")

# ── 3. 노드 박스 ────────────────────────────────────────────────────────────
# Zone 1: 관리자 kubectl
d.box(28, 180, 144, 112, PAPER2, INFO, sw=1.1, r=6)
d.t(100, 210, "관리자 kubectl", 13, INK, KR, "middle", 600)
d.t(100, 236, "admin.conf", 12, INFO, MONO, "middle", 600)
d.t(100, 262, "클라이언트 인증서", 13, MUTED, KR)

# Zone 2: kube-apiserver (FOCAL 1곳: ACC)
d.tone(296, 180, 264, 116, ACC, r=6, op="14", sw=1.5)
d.t(428, 204, "kube-apiserver (6443)", 13, ACC, MONO, "middle", 700)
d.t(428, 228, "서버: apiserver.crt", 13, INK, KR)
d.t(428, 252, "apiserver-etcd-client.crt", 11, MUTED, MONO)
d.t(428, 274, "apiserver-kubelet-client.crt", 11, MUTED, MONO)

# Zone 2: etcd
d.tone(492, 368, 144, 68, OK, r=6, op="12", sw=1.1)
d.t(564, 396, "etcd (2379)", 13, OK, MONO, "middle", 600)
d.t(564, 420, "etcd/server.crt", 11, MUTED, MONO)

# Zone 2 하단: ca.crt (클러스터 루트 CA)
d.tone(296, 504, 164, 72, WARN, r=6, op="12", sw=1.1)
d.t(378, 532, "ca.crt (루트 CA)", 13, WARN, KR, "middle", 600)
d.t(378, 556, "10년 · API·클라 서명", 13, MUTED, KR)

# Zone 2 하단: etcd/ca.crt (etcd 전용 CA)
d.tone(492, 504, 144, 72, OK, r=6, op="12", sw=1.1)
d.t(564, 532, "etcd/ca.crt", 12, OK, MONO, "middle", 600)
d.t(564, 556, "10년 · etcd 전용", 13, MUTED, KR)

# Zone 3: kubelet
d.box(768, 180, 164, 116, PAPER2, BAD, sw=1.2, r=6)
d.t(850, 204, "kubelet (10250)", 12, INK, MONO, "middle", 600)
d.t(850, 228, "서빙 기본 미검증", 13, BAD, KR, "middle", 600)
d.t(850, 254, "검증 조건: CA 서명", 13, MUTED, KR)
d.t(850, 276, "서빙 인증서 + CA 플래그", 13, MUTED, KR)

# ── 4. 번호·경로 라벨 (선·박스 변에서 충분히 이격) ────────────────────────────
# 1·2: Zone1↔Zone2 통로 (x=184..280, center=232)
d.t(232, 190, "1 서버 제시", 13, INFO, KR, "middle", 600)
d.t(232, 280, "2 클라 제시", 13, INFO, KR, "middle", 600)

# 3·4: kube-apiserver ↔ etcd (x=508 좌측, x=544 우측)
d.t(496, 336, "4 클라 제시", 13, INFO, KR, "end", 600)
d.t(556, 336, "3 서버 제시", 13, INFO, KR, "start", 600)

# 5: Zone2↔Zone3 통로 (x=648..756, center=702, 폭 108px)
d.t(702, 216, "5 클라 제시", 13, INFO, KR, "middle", 600)
d.t(702, 252, "서빙 미검증", 13, BAD, KR, "middle", 600)

# CA 서명 라벨 (점선 전용, 여유 공간 배치)
d.t(328, 400, "ca.crt 서명", 13, WARN, KR, "start", 600)
d.t(198, 528, "admin.conf 서명", 13, WARN, KR, "middle", 600)
d.t(416, 460, "etcd 클라 서명", 13, OK, KR, "start", 600)
d.t(604, 476, "서버 서명", 13, OK, KR, "end", 600)

LEG_Y = 616
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("인증서 제시(실선)", INFO, False),
        ("API 서버(양쪽)", ACC, False),
        ("ca.crt 서명(점선)", WARN, True),
        ("etcd CA·서명(점선)", OK, True),
        ("서빙 미검증", BAD, False),
    ],
)

out = ASSETS / "01-01.pki-trust-chain.svg"
d.save(str(out))
print("wrote", out)

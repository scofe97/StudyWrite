#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""etcd mTLS·KMS v2 신뢰 경계와 워커 노드 2379 포트 차단 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 1000, 584
assert W % 4 == 0 and H % 4 == 0


class ArchDoc(D):
    """폭 1000 기준 한글 13px(1.30%) 이상을 유지하도록 lead 와 legend 를 오버라이드한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 24, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c, dashed in items:
            dash_attr = ' stroke-dasharray="3 2"' if dashed else ""
            self.o.append(
                f'<rect x="{x}" y="{y + 13}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"{dash_attr}/>'
            )
            self.t(x + 20, y + 24, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 36 + round(tw)


d = ArchDoc(
    W,
    H,
    "ARCHITECTURE · ETCD MTLS & KMS V2 TRUST BOUNDARY",
    "etcd mTLS·KMS v2 신뢰 경계와 포트 차단",
    "존 밖 kubectl·컨트롤러의 Secret 쓰기 요청이 컨트롤 플레인 kube-apiserver 로 들어오면, "
    "kube-apiserver 가 KMS v2 플러그인을 Status 1분 폴링으로 감시하고 기동·key_id 변경 시에만 "
    "외부 KMS 존으로 KEK 시드 래핑(A1·A2)을 왕복하며, 매 쓰기마다 로컬 KDF 로 DEK 를 파생해 "
    "etcd 2379 클라이언트 mTLS 와 2380 피어 mTLS(--peer-client-cert-auth)로 저장(B1~B3)하고 "
    "워커 노드 존의 2379 직접 접근을 차단하는 구조다.",
    lead="기동·KEK 변경 시 시드 래핑(A1·A2), 쓰기마다 로컬 KDF·mTLS 저장(B1~B3), 워커 2379 차단",
)

# ── 1. 신뢰 경계 존 3개 (z-order: zones 먼저, 4px grid) ────────────────────────
# 좌상단 kubectl·컨트롤러는 워커 노드 존 밖의 외부 쓰기 주체다.
# Zone 1: 워커 노드 존 x=16..176, y=340..504 (차단 대상 워커만 포함)
# Zone 2: 컨트롤 플레인 존 x=268..732, y=112..504 (w=464)
# Zone 3: 외부 KMS 존 x=836..988, y=112..504 (w=152)
d.zone(16, 340, 160, 164, "워커 노드 존", 13, MUTED)
d.zone(268, 112, 464, 392, "컨트롤 플레인 존", 13, MUTED)
d.zone(836, 112, 152, 392, "외부 KMS 존", 13, MUTED)

# ── 2. 직교 화살표 (z-order: arrows 는 박스 뒤, 대각선 0, 교차 0) ───────────────
# B1. 존 밖 kubectl·컨트롤러 -> kube-apiserver (:6443 TLS 쓰기 요청)
d.arrow([(164, 224), (276, 224)], INFO, "info", 1.5)

# Status 폴링: kube-apiserver -> KMS v2 플러그인 (1분 주기 key_id 변경 감지)
d.arrow([(412, 188), (412, 152), (596, 152), (596, 184)], INFO, "info", 1.3, dash="4 3")

# A1. kube-apiserver <-> KMS v2 플러그인 (기동·key_id 변경 시만 gRPC 시드 래핑, 기동·회전 전용 WARN 점선)
d.arrow([(440, 208), (548, 208)], WARN, "warn", 1.5, dash="4 3")
d.arrow([(552, 240), (444, 240)], WARN, "warn", 1.4, dash="4 3")

# A2. KMS v2 플러그인 <-> 원격 KMS / HSM (기동·회전 시 원격 TLS로 KEK 시드 래핑 왕복, WARN 점선)
d.arrow([(720, 208), (844, 208)], WARN, "warn", 1.5, dash="4 3")
d.arrow([(848, 240), (724, 240)], WARN, "warn", 1.4, dash="4 3")

# KEK 회전 정책 -> 원격 KMS (90일 회전으로 새 KEK 활성·key_id 변경)
d.arrow([(864, 380), (864, 268)], INFO, "info", 1.3, dash="4 3")

# B2. kube-apiserver -> etcd (매 쓰기 로컬 KDF로 DEK 파생, 2379 mTLS 저장)
d.arrow([(360, 264), (360, 360)], OK, "ok", 1.5)

# B3. etcd -> etcd 피어 (2380 피어 mTLS)
d.arrow([(440, 420), (548, 420)], INFO, "info", 1.5)

# 차단: 침해 워커 노드 -> etcd :2379 직접 접근 차단 (Zone 2 경계 x=268 앞 ✕)
d.path("M 164 420 L 256 420", BAD, 1.5, m=None, dash="4 3")
d.line(250, 414, 262, 426, BAD, 2.0)
d.line(250, 426, 262, 414, BAD, 2.0)

# ── 3. 노드 박스 (z-order: boxes 위, 모든 좌표 4의 배수) ──────────────────────
# 존 밖 쓰기 주체: kubectl · 컨트롤러 (x=20..164, w=144, cx=92)
d.box(20, 188, 144, 76, PAPER2, INFO, sw=1.1, r=6)
d.t(92, 218, "시작: Secret 쓰기", 13, INFO, KR, "middle", 600)
d.t(92, 244, "kubectl · 컨트롤러", 13, MUTED, KR)

# Zone 1: 워커 노드 존 (차단 시도만 포함, x=28..164, w=136, cx=96)
d.tone(28, 380, 136, 80, BAD, r=6, op="12", sw=1.2)
d.t(96, 412, "침해 워커 노드", 13, BAD, KR, "middle", 600)
d.t(96, 438, ":2379 직접 시도", 13, INK, KR)

# Zone 2: 컨트롤 플레인 존
# FOCAL 1곳: kube-apiserver (ACC) (x=280..440, w=160, cx=360)
d.tone(280, 188, 160, 76, ACC, r=6, op="14", sw=1.5)
d.t(360, 218, "kube-apiserver", 13, ACC, MONO, "middle", 700)
d.t(360, 244, "캐시 시드 · 로컬 KDF", 13, INK, KR)

# KMS v2 플러그인 (기동·회전 전용 WARN 테두리, x=552..720, w=168, cx=636)
d.box(552, 188, 168, 76, PAPER2, WARN, sw=1.2, r=6)
d.t(636, 218, "KMS v2 플러그인", 13, WARN, KR, "middle", 600)
d.t(636, 244, "unix://kms.sock", 11, INK, MONO)

# etcd 로컬 멤버 (매 쓰기 OK 테두리, x=280..440, w=160, cx=360, y=364..480, h=116)
d.box(280, 364, 160, 116, PAPER2, OK, sw=1.2, r=6)
d.t(360, 392, "etcd :2379", 13, OK, MONO, "middle", 700)
d.t(360, 416, "--client-cert-auth", 11, INK, MONO)
d.t(360, 438, "127.0.0.1 · 사설 IP", 13, MUTED, KR)
d.t(360, 462, "/registry/secrets/", 11, INFO, MONO)

# etcd 피어 (HA) (x=552..720, w=168, cx=636, y=380..460, h=80)
d.box(552, 380, 168, 80, PAPER2, INFO, sw=1.1, r=6)
d.t(636, 412, "etcd 피어 :2380", 13, INFO, KR, "middle", 600)
d.t(636, 438, "--peer-client-cert-auth", 11, INK, MONO)

# Zone 3: 외부 KMS 존 (x=848..976, w=128, cx=912)
# 원격 KMS · HSM (기동·회전 전용 WARN 테두리)
d.box(848, 188, 128, 76, PAPER2, WARN, sw=1.2, r=6)
d.t(912, 218, "원격 KMS · HSM", 13, WARN, KR, "middle", 600)
d.t(912, 244, "KEK 격리 보관", 13, INK, KR)

d.box(848, 380, 128, 80, PAPER2, INFO, sw=1.1, r=6)
d.t(912, 412, "KEK 회전 정책", 13, INFO, KR, "middle", 600)
d.t(912, 438, "90일 회전 권고", 13, MUTED, KR)

# ── 4. 번호·경로 라벨 (선·존 경계에서 충분히 이격) ────────────────────────────
# B1: Gap 1-2 (x=164..268, cx=216)
d.t(216, 212, "B1 쓰기 요청", 13, INFO, KR, "middle", 600)
d.t(216, 244, ":6443 TLS", 12, MUTED, MONO, "middle", 400)

# Status 폴링: Zone 2 상단 직교선 y=152 위 (cx=504, '컨트롤 플레인 존'과 이격)
d.t(504, 140, "Status 1분 폴링", 13, INFO, KR, "middle", 600)

# A1: Gap A-B (x=440..552, cx=496)
d.t(496, 196, "A1 gRPC 시드", 13, WARN, KR, "middle", 600)
d.t(496, 258, "래핑 시드 반환", 13, WARN, KR, "middle", 600)

# A2: Gap 2-3 (Zone 2 x=732..Zone 3 x=836, cx=784)
d.t(784, 196, "A2 원격 TLS", 13, WARN, KR, "middle", 600)
d.t(784, 258, "KEK로 시드 래핑", 13, WARN, KR, "middle", 600)

# KEK 회전: Zone 3 수직선 x=864 오른쪽 (start at x=876)
d.t(876, 316, "key_id 변경", 13, INFO, KR, "start", 400)
d.t(876, 338, "새 KEK 활성", 13, MUTED, KR, "start", 400)

# B2: 수직선 x=360 오른쪽 (start at x=372)
d.t(372, 296, "B2 로컬 KDF · DEK 파생", 13, OK, KR, "start", 600)
d.t(372, 318, "k8s:enc:kms:v2:", 12, OK, MONO, "start", 600)
d.t(372, 340, ":2379 mTLS · etcd/ca.crt", 11, MUTED, MONO, "start", 400)

# B3: Gap A-B 하단 (x=440..552, cx=496)
d.t(496, 408, "B3 :2380", 12, INFO, MONO, "middle", 700)
d.t(496, 440, "피어 mTLS", 13, MUTED, KR, "middle", 400)

# 차단: Gap 1-2 하단 (x=176..256, cx=216)
d.t(216, 406, "차단 :2379", 13, BAD, KR, "middle", 600)
d.t(216, 442, "방화벽·mTLS", 13, BAD, KR, "middle", 400)

LEG_Y = 532
assert H - LEG_Y == 52
d.legend(
    LEG_Y,
    [
        ("암호화 관문(초점)", ACC, False),
        ("매 쓰기 mTLS·KDF", OK, False),
        ("기동·회전 시드 래핑", WARN, True),
        ("요청·피어·회전", INFO, False),
        ("직접 접근 차단", BAD, True),
    ],
)

out = ASSETS / "04-01.etcd-mtls-kms-boundary.svg"
d.save(str(out))
print("wrote", out)

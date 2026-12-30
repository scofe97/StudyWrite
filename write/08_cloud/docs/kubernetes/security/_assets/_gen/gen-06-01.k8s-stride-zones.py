#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Kubernetes 3대 신뢰 경계 존(공급망·컨트롤 플레인·워커 노드/파드/네트워크)과 STRIDE 공격 경로.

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
        x = 84
        for lab, c, dashed in items:
            dash_attr = ' stroke-dasharray="3 2"' if dashed else ""
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"{dash_attr}/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 34 + round(tw)


d = ArchDoc(
    W,
    H,
    "ARCHITECTURE · KUBERNETES STRIDE TRUST BOUNDARIES",
    "쿠버네티스 신뢰 경계 3대 존과 STRIDE 공격 경로",
    "1절의 5대 신뢰 경계를 3대 존(공급망·외부 [1·5], 컨트롤 플레인 [2], 노드·파드·망 [3·4])으로 묶고 "
    "경계를 넘는 STRIDE 공격 경로(1 S 위장, 2 T 변조, 3 R 부인, 4a I IMDS 유출, 4b I 평문 Secret, "
    "5 D 서비스 거부, 6 E 권한 상승)를 보여 준다.",
    lead="점선 테두리는 3대 존(괄호는 1절의 5대 경계 번호), 화살표(1 S~6 E)는 경계를 넘는 공격 벡터입니다",
)

# ── 1. 신뢰 경계 존 3개 (z-order: zones 먼저, max 3 flat zones) ─────────────────
# Zone 1: x=16..204 (w=188) | Gap 1-2: 204..324 (w=120)
# Zone 2: x=324..616 (w=292) | Gap 2-3: 616..736 (w=120)
# Zone 3: x=736..944 (w=208)
d.zone(16, 164, 188, 420, "1. 공급망 · 외부", 13, MUTED)
d.t(110, 188, "(경계 1·5)", 13, MUTED, KR, "middle", 400)

d.zone(324, 164, 292, 420, "2. 컨트롤 플레인", 13, MUTED)
d.t(470, 188, "(경계 2)", 13, MUTED, KR, "middle", 400)

d.zone(736, 164, 208, 420, "3. 노드 · 파드", 13, MUTED)
d.t(840, 188, "(경계 3·4 · 동서망)", 13, MUTED, KR, "middle", 400)

# ── 2. 직교 화살표 (z-order: arrows 는 박스 뒤, 대각선 0개, 교차 0개) ────────────
# 시작 트리거 -> 외부 · CI/CD (고아 배지 해소)
d.arrow([(110, 492), (110, 428)], INFO, "info", 1.3)

# 2 T (Tampering): 레지스트리 우측 -> x=212 -> 상단 통로 y=132 -> kubelet 상단 (직접 침해: BAD 실선)
d.arrow([(192, 224), (212, 224), (212, 132), (840, 132), (840, 204)], BAD, "bad", 1.5)

# 5 D (DoS): 외부·CI/CD 우상단 -> Gap 1-2 (x=228) -> kube-apiserver 좌측 (I·D·R: WARN 점선)
d.arrow([(192, 360), (228, 360), (228, 244), (336, 244)], WARN, "warn", 1.5, dash="4 3")

# 3 R (Repudiation): 외부·CI/CD 우하단 -> Audit Log 앞에서 단절(감사 누락 ✕, WARN 점선)
d.path("M 192 408 L 244 408 L 244 512 L 316 512", WARN, 1.4, m=None, dash="4 3")
d.line(310, 506, 322, 518, WARN, 1.8)
d.line(310, 518, 322, 506, WARN, 1.8)

# 1 S (Spoofing): 침해 파드 좌측 -> Gap 2-3 (x=644) -> kube-apiserver 우측 (직접 침해: BAD 실선)
d.arrow([(748, 376), (644, 376), (644, 244), (604, 244)], BAD, "bad", 1.5)

# 6 E (Elevation): 침해 파드 상단 -> kubelet 하단 (직접 침해: BAD 실선)
d.arrow([(816, 344), (816, 284)], BAD, "bad", 1.5)

# 4a I (Information Disclosure): IMDS -> 침해 파드 방향 자격 유출 (I·D·R: WARN 점선)
d.arrow([(816, 480), (816, 428)], WARN, "warn", 1.5, dash="4 3")

# 컨트롤 플레인 내부 정상 저장선: kube-apiserver -> etcd (INFO 실선)
d.arrow([(432, 284), (432, 340)], INFO, "info", 1.3)

# 4b I (Information Disclosure): etcd -> kube-apiserver 방향 평문 Secret 유출 (I·D·R: WARN 점선)
d.arrow([(488, 344), (488, 288)], WARN, "warn", 1.5, dash="4 3")

# ── 3. 노드 박스 (9개: 시작 배지 포함, 한글 전부 13px KR -> 1.35% 충족) ─────────
# Zone 1: 공급망 · 외부
d.box(28, 208, 164, 72, PAPER2, WARN, sw=1.1, r=6)
d.t(110, 236, "이미지 레지스트리", 13, INK, KR, "middle", 600)
d.t(110, 260, "미서명 · :latest", 13, WARN, KR)

d.box(28, 344, 164, 80, PAPER2, INFO, sw=1.1, r=6)
d.t(110, 372, "외부 · CI/CD", 13, INK, KR, "middle", 600)
d.t(110, 396, "kubectl · 공유 계정", 13, MUTED, KR)

d.box(28, 492, 164, 28, PAPER2, INFO, sw=1.1, r=14)
d.t(110, 511, "시작: 외부·자격 침투", 13, INFO, KR, "middle", 600)

# Zone 2: 컨트롤 플레인
# FOCAL 1곳: kube-apiserver (ACC)
d.tone(340, 208, 260, 76, ACC, r=6, op="14", sw=1.5)
d.t(470, 236, "kube-apiserver (6443)", 13, ACC, MONO, "middle", 700)
d.t(470, 260, "인증 · 인가 · 어드미션", 13, INK, KR)

d.box(340, 344, 260, 76, PAPER2, INFO, sw=1.1, r=6)
d.t(470, 372, "etcd (2379)", 13, INFO, MONO, "middle", 600)
d.t(470, 396, "Secret · 상태 저장소", 13, MUTED, KR)

d.tone(340, 480, 260, 64, OK, r=6, op="10", sw=1.1)
d.t(470, 506, "Audit Log", 13, OK, MONO, "middle", 600)
d.t(470, 528, "감사 기록 · 추적 지점", 13, MUTED, KR)

# Zone 3: 노드 · 파드 · 망
d.box(748, 208, 184, 72, PAPER2, INFO, sw=1.1, r=6)
d.t(840, 236, "kubelet · 런타임", 13, INK, KR, "middle", 600)
d.t(840, 260, "10250 · containerd", 13, MUTED, MONO)

d.tone(748, 344, 184, 80, BAD, r=6, op="12", sw=1.2)
d.t(840, 372, "침해 파드 (진입점)", 13, BAD, KR, "middle", 600)
d.t(840, 396, "SA 토큰 · privileged", 13, INK, KR)

d.box(748, 480, 184, 64, PAPER2, WARN, sw=1.1, r=6)
d.t(840, 506, "IMDS · 호스트", 13, WARN, KR, "middle", 600)
d.t(840, 528, "169.254.169.254", 13, MUTED, MONO)

# ── 4. 번호·경로 라벨 (선·존 경계에서 충분히 이격) ────────────────────────────
# 2 T: 상단 통로 y=132 위 (center x=526)
d.t(526, 120, "2 T 미서명 이미지 변조", 13, BAD, KR, "middle", 600)

# 5 D: Gap 1-2 우측 여백 (x=240, 수직선 x=228 오른쪽)
d.t(240, 300, "5 D", 13, WARN, MONO, "start", 700)
d.t(240, 320, "API 폭주", 13, WARN, KR, "start", 600)

# 3 R: Gap 1-2 하단 수평선 y=512 위 (2줄, x=256..312, Zone 2 x=324 안쪽)
d.t(256, 468, "3 R", 13, WARN, MONO, "start", 700)
d.t(256, 488, "감사 누락", 13, WARN, KR, "start", 600)

# 1 S: Gap 2-3 우측 여백 (x=656, 수직선 x=644 오른쪽)
d.t(656, 300, "1 S", 13, BAD, MONO, "start", 700)
d.t(656, 320, "토큰 위장", 13, BAD, KR, "start", 600)

# 6 E: 수직선 x=816 오른쪽
d.t(828, 318, "6 E 노드 탈출", 13, BAD, KR, "start", 600)

# 4a I: 수직선 x=816 오른쪽
d.t(828, 458, "4a I IMDS 유출", 13, WARN, KR, "start", 600)

# 정상 상태 저장선: 수직선 x=432 왼쪽
d.t(420, 316, "상태 저장", 13, INFO, KR, "end", 600)

# 4b I: 수직선 x=488 오른쪽 (2줄 표기로 Zone 2 경계 x=616 안쪽 여유 확보)
d.t(500, 306, "4b I", 13, WARN, MONO, "start", 700)
d.t(500, 326, "평문 Secret", 13, WARN, KR, "start", 600)

LEG_Y = 616
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("제어면 초점", ACC, False),
        ("직접 침해(S·T·E)", BAD, False),
        ("유출·거부·부인(I·D·R)", WARN, True),
        ("감사 추적", OK, False),
        ("정상·진입", INFO, False),
    ],
)

out = ASSETS / "06-01.k8s-stride-zones.svg"
d.save(str(out))
print("wrote", out)

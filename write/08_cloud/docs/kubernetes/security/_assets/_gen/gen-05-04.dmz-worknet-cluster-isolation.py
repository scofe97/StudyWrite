#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""인터넷망(DMZ)·업무망 클러스터 완전 분리, 관리망(Bastion/IdP) 6443 Allowlist, 망연계 경계 아키텍처.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 980, 700
assert W % 4 == 0 and H % 4 == 0


class IsoArch(D):
    """폭 980 기준 한글 13px(1.33%) 이상을 유지하고, 화살표 회피용 우측 정렬 존 헤더를 지원한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def zone_pos(self, x, y, w, h, label, size=13, c=MUTED, align="left"):
        """점선 경계 박스 + 지정 정렬(left/right) 존 라벨(수직 화살표와 교차 방지)."""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        tw = sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(label)) + 16
        if align == "right":
            mx = x + w - tw - 10
            tx = mx + 8
        else:
            mx = x + 12
            tx = x + 20
        self.o.append(
            f'<rect x="{mx:.1f}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" '
            f'height="{size * 1.5:.1f}" fill="{PAPER}"/>'
        )
        self.t(tx, y + size * 0.35, label, size, c, KR, "start", 600)

    def cross_x(self, cx, cy, c=BAD):
        self.line(cx - 6, cy - 6, cx + 6, cy + 6, c, 2.0)
        self.line(cx - 6, cy + 6, cx + 6, cy - 6, c, 2.0)

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 76
        for lab, c, dashed in items:
            dash_attr = ' stroke-dasharray="3 2"' if dashed else ""
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.2"{dash_attr}/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 30 + round(tw)


d = IsoArch(
    W,
    H,
    "ARCHITECTURE · DMZ & WORKNET CLUSTER ISOLATION",
    "인터넷망(DMZ)·업무망 클러스터 분리와 망연계 경계",
    "외부 인터넷(0.0.0.0/0)에서는 DMZ 클러스터 443 Ingress 만 공개하고 6443 API 서버는 공인 차단하며, "
    "관리망(198.51.100.0/28) Bastion·IdP Allowlist 로만 각 클러스터 6443 에 접근한다. "
    "DMZ 와 업무망은 컨트롤 플레인·etcd·레지스트리를 완전 분리하고 승인된 망연계 중계로만 연동한다.",
    lead="대민 443 과 관리 6443 경로를 갈라두고 DMZ·업무망은 제어면·etcd·레지스트리를 완전히 분리합니다",
)

# ── 1. 4대 신뢰 존 (z-order: zones 먼저, 중심축 x=584 좌우 완전 대칭) ──────────
# Top Zone: 관리망 (x=204..964, y=104..196, 중심 x=584)
d.zone_pos(204, 104, 760, 92, "관리망 (Bastion · IdP · 198.51.100.0/28)", 13, INFO, align="left")

# Bottom 3 Zones (y=260..556, h=296; DMZ 240 · 간격 52 · 망연계 176 · 간격 52 · 업무망 240)
# DMZ 는 우측 정렬(3a x=268 회피), 업무망은 좌측 정렬(3b x=900 회피)로 수직선과 교차 방지
d.zone_pos(204, 260, 240, 296, "DMZ 클러스터", 13, MUTED, align="right")
d.zone_pos(496, 260, 176, 296, "망연계 경계", 13, ACC, align="left")
d.zone_pos(724, 260, 240, 296, "업무망 클러스터", 13, MUTED, align="left")

# ── 2. 직교 화살표 (z-order: arrows 는 박스 뒤, 대각선 0 · 교차 0) ───────────────
# 1 (BAD dashed + X): 외부 인터넷 -> DMZ API :6443 공인 차단 (y=316)
d.path("M 132 316 L 194 316", BAD, 1.5, m=None, dash="4 3")
d.cross_x(196, 316, BAD)

# 2 (OK solid): 외부 인터넷 -> DMZ Ingress :443 공개 (y=408)
d.arrow([(132, 408), (214, 408)], OK, "ok", 1.6)

# 3a·3b (INFO solid): 관리망 하단 정중앙 공통 분기점(x=584, y=224) -> 양쪽 API :6443 (Allowlist)
d.line(584, 196, 584, 224, INFO, 1.5)
d.o.append(f'<circle cx="584" cy="224" r="4" fill="{INFO}"/>')
d.arrow([(584, 224), (268, 224), (268, 286)], INFO, "info", 1.5)
d.arrow([(584, 224), (900, 224), (900, 286)], INFO, "info", 1.5)

# 4a (ACC solid): DMZ 웹 파드 -> 망연계 중계 (y=408)
d.arrow([(432, 408), (506, 408)], ACC, "acc", 1.6)

# 4b (ACC solid): 망연계 중계 -> 업무 파드 (y=408)
d.arrow([(660, 408), (734, 408)], ACC, "acc", 1.6)

# 5 (BAD dashed + X): DMZ etcd <-> 제어면 공유 금지 <-> 업무 etcd 대칭 차단 (y=316, 간격 정중앙 x=470·698)
d.path("M 432 316 L 462 316", BAD, 1.5, m=None, dash="4 3")
d.cross_x(470, 316, BAD)
d.path("M 478 316 L 508 316", BAD, 1.5, m=None, dash="4 3")

d.path("M 660 316 L 690 316", BAD, 1.5, m=None, dash="4 3")
d.cross_x(698, 316, BAD)
d.path("M 706 316 L 736 316", BAD, 1.5, m=None, dash="4 3")

# 6 (WARN dashed): 외부·CI 이미지 반입 -> 반입 스캔 -> 양측 독립 레지스트리
d.arrow([(584, 592), (584, 534)], WARN, "warn", 1.4, dash="4 3")
d.arrow([(508, 504), (434, 504)], WARN, "warn", 1.4, dash="4 3")
d.arrow([(660, 504), (734, 504)], WARN, "warn", 1.4, dash="4 3")

# ── 3. 노드 박스 (한글 전부 13px KR · 값 11-12px MONO) ─────────────────────────
# 외부 인터넷 (좌측, x=16..132, y=288..440)
d.box(16, 288, 116, 152, PAPER2, OK, sw=1.1, r=6)
d.t(74, 348, "외부 인터넷", 13, INK, KR, "middle", 600)
d.t(74, 370, "0.0.0.0/0", 11, MUTED, MONO)
d.t(74, 396, "시작: 외부", 13, OK, KR, "middle", 600)

# 관리망 내부 박스 2개 (x=584 기준 좌우 대칭)
d.box(220, 128, 324, 52, PAPER2, INFO, sw=1.1, r=6)
d.t(382, 150, "Bastion · IdP (OIDC)", 13, INK, KR, "middle", 600)
d.t(382, 170, "MFA · 단기 토큰 · 6443 전용", 13, INFO, KR)

d.box(624, 128, 324, 52, PAPER2, INFO, sw=1.1, r=6)
d.t(786, 150, "GitOps · Audit 수집", 13, INK, KR, "middle", 600)
d.t(786, 170, "PR 승인 · 중앙 감사", 13, MUTED, KR)

# DMZ 클러스터 내부 (외측 API :6443 x=216..320 · 내측 DMZ etcd x=328..432)
d.box(216, 288, 104, 56, PAPER2, BAD, sw=1.1, r=6)
d.t(268, 312, "API :6443", 12, INK, MONO, "middle", 600)
d.t(268, 332, "공인 차단", 13, BAD, KR)

d.box(328, 288, 104, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(380, 312, "DMZ etcd", 12, INK, MONO, "middle", 600)
d.t(380, 332, ":2379", 11, MUTED, MONO)

d.box(216, 376, 216, 64, PAPER2, OK, sw=1.1, r=6)
d.t(324, 402, "Ingress(:443) · 웹", 13, INK, KR, "middle", 600)
d.t(324, 426, "Egress 기본 차단", 13, WARN, KR)

d.box(216, 476, 216, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(324, 500, "DMZ 레지스트리", 13, INK, KR, "middle", 600)
d.t(324, 520, "독립 미러", 13, MUTED, KR)

# 망연계 경계 내부 (x=508..660, 중심 x=584)
d.tone(508, 288, 152, 56, BAD, r=6, op="12", sw=1.2)
d.t(584, 312, "제어면 공유 금지", 13, BAD, KR, "middle", 600)
d.t(584, 332, "L3·etcd 차단", 13, INK, KR)

# FOCAL 1곳: 망연계 중계 (ACC)
d.tone(508, 376, 152, 64, ACC, r=6, op="16", sw=1.5)
d.t(584, 402, "망연계 중계", 13, ACC, KR, "middle", 700)
d.t(584, 426, "지정 API만", 13, INK, KR)

d.box(508, 476, 152, 56, PAPER2, WARN, sw=1.1, r=6)
d.t(584, 500, "반입 스캔", 13, WARN, KR, "middle", 600)
d.t(584, 520, "서명·취약점", 13, MUTED, KR)

# 하단 반입 출발 노드 (x=488..680, 중심 x=584)
d.box(488, 592, 192, 36, PAPER2, WARN, sw=1.1, r=6)
d.t(584, 615, "외부 · CI 이미지 반입", 13, WARN, KR, "middle", 600)

# 업무망 클러스터 내부 (내측 업무 etcd x=736..840 · 외측 API :6443 x=848..952, DMZ 와 거울 대칭)
d.box(736, 288, 104, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(788, 312, "업무 etcd", 13, INK, KR, "middle", 600)
d.t(788, 332, ":2379", 11, MUTED, MONO)

d.box(848, 288, 104, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(900, 312, "API :6443", 12, INK, MONO, "middle", 600)
d.t(900, 332, "사설 전용", 13, INFO, KR)

d.box(736, 376, 216, 64, PAPER2, INFO, sw=1.1, r=6)
d.t(844, 402, "업무 API · 핵심 파드", 13, INK, KR, "middle", 600)
d.t(844, 426, "Egress 기본 차단", 13, WARN, KR)

d.box(736, 476, 216, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(844, 500, "업무 레지스트리", 13, INK, KR, "middle", 600)
d.t(844, 520, "독립 미러", 13, MUTED, KR)

# ── 4. 번호 라벨 (선·경계와 이격 확보) ─────────────────────────────────────────
d.t(164, 302, "1 :6443", 11, BAD, MONO, "middle", 700)
d.t(170, 394, "2 :443", 11, OK, MONO, "middle", 700)
d.t(424, 214, "3a Allowlist", 11, INFO, MONO, "middle", 700)
d.t(744, 214, "3b Allowlist", 11, INFO, MONO, "middle", 700)
d.t(470, 394, "4a", 11, ACC, MONO, "middle", 700)
d.t(698, 394, "4b", 11, ACC, MONO, "middle", 700)
d.t(470, 298, "5", 11, BAD, MONO, "middle", 700)
d.t(698, 298, "5", 11, BAD, MONO, "middle", 700)
d.t(596, 578, "6 반입", 13, WARN, KR, "start", 700)
d.t(470, 490, "6a", 11, WARN, MONO, "middle", 700)
d.t(698, 490, "6b", 11, WARN, MONO, "middle", 700)

LEG_Y = 652
assert H - LEG_Y == 48
d.legend(
    LEG_Y,
    [
        ("망연계 중계(초점)", ACC, False),
        ("대민 443 허용", OK, False),
        ("관리 6443·독립 저장", INFO, False),
        ("반입·Egress 통제", WARN, True),
        ("공인 6443·직통 차단", BAD, True),
    ],
)

out = ASSETS / "05-04.dmz-worknet-cluster-isolation.svg"
d.save(str(out))
print("wrote", out)

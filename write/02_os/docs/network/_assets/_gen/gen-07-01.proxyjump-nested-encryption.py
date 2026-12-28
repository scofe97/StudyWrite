#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: OpenBSD ssh(1) -J/-W/-A, ssh_config(5) ProxyJump/ForwardAgent, sshd_config(5) AllowAgentForwarding, OpenSSH ssh.c
# 타입 스펙: type-architecture
"""ProxyJump(-J / -W %h:%p) 2중 종단 암호화(A1~A3)와 ForwardAgent(-A) SSH_AUTH_SOCK 소켓 탈취 경로(B1~B4) 대비."""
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
        sz * 0.86 if "가" <= ch <= "힣" else (sz * 0.28 if ch in " .·:/-()" else sz * 0.52)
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
        tw = int(zone_w(label, size)) + 12
        self.o.append(
            f'<rect x="{x + 12}" y="{y - int(size * 0.75)}" width="{tw}" '
            f'height="{int(size * 1.5)}" fill="{PAPER}"/>'
        )
        self.t(x + 18, y + int(size * 0.35), label, size, c, KR, "start", 600)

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


W, H = 984, 668
LEG_Y = 624
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "PROXYJUMP (-J) E2EE VS FORWARDAGENT (-A) SOCKET HIJACK",
    "ProxyJump(-J) 중첩 암호화와 ForwardAgent(-A) 탈취 대비",
    "상단 ProxyJump(-J, A1~A3)는 로컬 PC(198.51.100.10)가 Bastion(10.10.1.10:22)에 바깥 SSH(A1)를 열고 "
    "Bastion sshd direct-tcpip(-W %h:%p)로 내부 노드(10.10.2.20:22)까지 바이트만 중계(A2)한다. 그 위로 로컬과 내부 노드 사이에 안쪽 종단 암호화(E2EE, A3)가 중첩돼 "
    "호스트 키 검증 전제 아래 Bastion은 평문과 개인키를 볼 수 없다. 하단 ForwardAgent(-A, B1~B4)는 Bastion에 SSH_AUTH_SOCK 유닉스 소켓을 열어(B1), "
    "Bastion root 공격자가 소켓에 접근(B2)해 로컬 ssh-agent에 대리 서명을 요청(B3)하고 로드된 키를 수락하는 내부 노드에 무단 로그인(B4)할 수 있다. "
    "주 방어는 로컬 클라이언트의 ForwardAgent no 유지와 ProxyJump 전환이다.",
    lead="ProxyJump 는 Bastion 위로 안쪽 SSH 를 중첩 암호화해 개인키를 로컬에 가두지만, ForwardAgent 는 소켓 탈취로 대리 서명을 허용합니다",
)

# ── Track A: ProxyJump (-J / -W %h:%p) ────────────────────────────────────
d.t(16, 104, "A. ProxyJump (-J) 중첩 암호화 (A1~A3)", 13, OK, KR, "start", 600)

# 3 Host Zones (aligned vertically with Track B)
d.zone(16, 120, 256, 188, "로컬 PC · 198.51.100.10", size=13, c=MUTED)
d.zone(356, 120, 272, 188, "Bastion · 10.10.1.10", size=13, c=MUTED)
d.zone(712, 120, 256, 188, "내부 노드 · 10.10.2.20", size=13, c=MUTED)

# Track A Arrows (drawn before boxes)
# A1: Outer SSH Local -> Bastion (y=176)
d.arrow([(256, 176), (372, 176)], INFO, "info", 1.5)
d.t(314, 162, "A1 :22", 11, INFO, MONO, "middle", 700)
d.t(314, 196, "바깥 SSH", 13, MUTED, KR, "middle")

# A2: -W %h:%p byte relay Bastion -> Target (y=176)
d.arrow([(612, 176), (728, 176)], OK, "ok", 1.5)
d.t(670, 162, "A2 -W %h:%p", 11, OK, MONO, "middle", 700)
d.t(670, 196, "TCP 중계", 13, MUTED, KR, "middle")

# A3: Inner E2EE Nested Tunnel (ACC Focal, y=262)
d.arrow([(256, 262), (372, 262)], ACC, "acc", 1.8)
d.t(314, 248, "A3 E2EE", 11, ACC, MONO, "middle", 700)
d.arrow([(612, 262), (728, 262)], ACC, "acc", 1.8)
d.t(670, 248, "A3 E2EE", 11, ACC, MONO, "middle", 700)

# Track A Top Row Nodes (y=144, h=64)
d.tone(32, 144, 224, 64, INFO, r=6, op="12", sw=1.1)
d.t(144, 168, "시작: ssh -J bastion", 13, INK, KR, "middle", 600)
d.t(144, 192, "개인키 로컬 전용", 13, INFO, KR, "middle")

d.tone(372, 144, 240, 64, OK, r=6, op="12", sw=1.1)
d.t(492, 168, "Bastion sshd (direct-tcpip)", 13, INK, KR, "middle", 600)
d.t(492, 192, "셸 미실행 · 바이트 중계", 13, MUTED, KR, "middle")

d.tone(728, 144, 224, 64, OK, r=6, op="12", sw=1.1)
d.t(840, 168, "내부 노드 sshd (:22)", 13, INK, KR, "middle", 600)
d.t(840, 192, "src=10.10.1.10 기록", 13, MUTED, KR, "middle")

# Track A Bottom Row Nodes — Inner E2EE Focal (y=236, h=52)
d.tone(32, 236, 224, 52, ACC, r=6, op="1C", sw=1.5)
d.t(144, 258, "안쪽 SSH (E2EE)", 13, ACC, KR, "middle", 600)
d.t(144, 278, "대상 노드 직접 인증", 13, MUTED, KR, "middle")

d.o.append(
    f'<rect x="372" y="236" width="240" height="52" rx="6" '
    f'fill="{PAPER}" stroke="{ACC}" stroke-width="1.2" stroke-dasharray="4 3"/>'
)
d.t(492, 258, "암호문 통과 · 복호화 불가", 13, ACC, KR, "middle", 600)
d.t(492, 278, "평문 · 개인키 차단", 13, MUTED, KR, "middle")

d.tone(728, 236, 224, 52, ACC, r=6, op="1C", sw=1.5)
d.t(840, 258, "종단 복호화 · 인증", 13, ACC, KR, "middle", 600)
d.t(840, 278, "로컬↔노드 직접 수립", 13, MUTED, KR, "middle")

# ── Track Divider ──────────────────────────────────────────────────────────
d.line(16, 332, W - 16, 332, RULE, 1.0, "6 4")

# ── Track B: ForwardAgent (-A) Socket Hijack ──────────────────────────────
d.t(16, 360, "B. ForwardAgent (-A) 소켓 탈취 (B1~B4)", 13, BAD, KR, "start", 600)

d.zone(16, 376, 256, 220, "로컬 PC · 198.51.100.10", size=13, c=MUTED)
d.zone(356, 376, 272, 220, "침해된 Bastion · 10.10.1.10", size=13, c=BAD)
d.zone(712, 376, 256, 220, "내부 노드 · 10.10.2.20", size=13, c=MUTED)

# Track B Arrows (drawn before boxes)
# B1: ssh -A forwards agent socket (Left -> Right, y=424)
d.arrow([(256, 424), (372, 424)], WARN, "warn", 1.5)
d.t(314, 412, "B1 ssh -A", 11, WARN, MONO, "middle", 700)

# B3: Proxied signing request back to local ssh-agent (Right -> Left, dashed, y=456)
d.arrow([(372, 456), (256, 456)], BAD, "bad", 1.5, dash="4 3")
d.t(314, 476, "B3 대리 서명", 13, BAD, KR, "middle", 600)

# B2: Root attacker hijacks SSH_AUTH_SOCK (vertical upward inside Bastion, x=492)
d.arrow([(492, 516), (492, 472)], BAD, "bad", 1.6)
d.t(504, 498, "B2 소켓 접근", 13, BAD, KR, "start", 600)

# B4: Attacker authenticates to internal node :22 (single-bend L-path into bottom of Target)
d.arrow([(612, 548), (840, 548), (840, 472)], BAD, "bad", 1.6)
d.t(776, 534, "B4 무단 로그인", 13, BAD, KR, "middle", 600)

# Track B Nodes — Top Row (y=404, h=68)
d.tone(32, 404, 224, 68, WARN, r=6, op="12", sw=1.1)
d.t(144, 428, "시작: ssh -A · ssh-agent", 13, INK, KR, "middle", 600)
d.t(144, 454, "개인키 보관 · 서명 대행", 13, WARN, KR, "middle")

d.tone(372, 404, 240, 68, WARN, r=6, op="14", sw=1.1)
d.t(492, 428, "SSH_AUTH_SOCK", 12, WARN, MONO, "middle", 600)
d.t(492, 454, "원격 유닉스 소켓 노출", 13, MUTED, KR, "middle")

d.tone(728, 404, 224, 68, BAD, r=6, op="12", sw=1.1)
d.t(840, 428, "내부 노드 sshd (:22)", 13, INK, KR, "middle", 600)
d.t(840, 454, "운영자 신원 로그인", 13, BAD, KR, "middle")

# Track B Nodes — Bottom Row (y=516, h=64)
d.tone(32, 516, 224, 64, OK, r=6, op="10", sw=1.1)
d.t(144, 540, "방어: ProxyJump 전환", 13, OK, KR, "middle", 600)
d.t(144, 564, "ForwardAgent no (로컬)", 13, MUTED, KR, "middle")

d.tone(372, 516, 240, 64, BAD, r=6, op="16", sw=1.2)
d.t(492, 540, "공격자 (Bastion root)", 13, BAD, KR, "middle", 600)
d.t(492, 564, "권한 우회 · 대리 인증", 13, MUTED, KR, "middle")

# Legend
d.legend(
    LEG_Y,
    [
        ("바깥 SSH", INFO),
        ("중계 · 방어", OK),
        ("안쪽 E2EE (초점)", ACC),
        ("에이전트 노출", WARN),
        ("소켓 탈취 · 침해", BAD),
    ],
)

d.save("07-01.proxyjump-nested-encryption.svg")

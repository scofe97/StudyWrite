#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 4254 §5.1·§5.2·§6.1·§7.2 (SSH Connection Protocol channel multiplexing), OpenBSD ssh(1)
# 타입 스펙: type-architecture
"""단일 암호화 TCP 22 세션 위에서 RFC 4254 채널(session · direct-tcpip · forwarded-tcpip)이 다중화되는 OS 유저공간 구조."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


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
        kr = has_kr(label)
        tw = int(zone_w(label, size)) + 12
        self.o.append(
            f'<rect x="{x + 12}" y="{y - int(size * 0.75)}" width="{tw}" '
            f'height="{int(size * 1.5)}" fill="{PAPER}"/>'
        )
        self.t(x + 18, y + int(size * 0.35), label, size, c, KR if kr else MONO, "start", 600)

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


W, H = 960, 548
LEG_Y = 504
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "RFC 4254 · SSH CHANNEL MULTIPLEXING ARCHITECTURE",
    "단일 암호화 TCP :22 위 SSH 채널 다중화 구조",
    "로컬 호스트 198.51.100.10의 ssh 유저공간 프로세스와 SSH 서버 10.10.1.10의 sshd 유저공간 프로세스가 "
    "단일 암호화 TCP 22 세션 위에서 RFC 4254 채널 ID로 ch#0 session(터미널↔원격 셸), "
    "ch#1 direct-tcpip(DB 앱 127.0.0.1:5432→내부 DB 10.10.2.20:5432, src=10.10.1.10), "
    "ch#2 forwarded-tcpip(원격 요청자 127.0.0.1:8080→로컬 웹 앱 127.0.0.1:3000)을 커널 ip_forward나 라우팅 변경 없이 다중화한다.",
    lead="유저공간 ssh/sshd 가 양단 소켓을 중계하므로 커널 포워딩 없이 단일 TCP :22 위로 셸과 포트 터널이 공존합니다",
)

# 시작 트리거
d.t(16, 100, "시작: 단일 SSH 세션 수립 (TCP :22)", 13, INFO, KR, "start", 600)

# 1. Host Zones (z-order: zones first)
d.zone(16, 124, 324, 324, "로컬 호스트 · 198.51.100.10", size=13, c=MUTED)
d.zone(620, 124, 324, 324, "SSH 서버 · 10.10.1.10", size=13, c=MUTED)

# 2. Center Focal Tunnel Outer Frame (drawn before inner arrows/strips)
d.tone(364, 148, 232, 280, ACC, r=8, op="14", sw=1.5)
d.t(480, 174, "단일 암호화 TCP :22", 13, ACC, KR, "middle", 600)
d.t(480, 196, "RFC 4254 채널 다중화", 13, MUTED, KR, "middle")

# 3. Orthogonal Arrows (drawn before boxes; y = 236, 308, 380)
# Flow 1: session (Left -> Right)
d.arrow([(152, 236), (200, 236)], INFO, "info", 1.5)
d.t(176, 224, "1", 12, INFO, MONO, "middle", 700)
d.arrow([(328, 236), (380, 236)], INFO, "info", 1.5)
d.arrow([(580, 236), (632, 236)], INFO, "info", 1.5)
d.arrow([(760, 236), (808, 236)], INFO, "info", 1.5)
d.t(784, 224, "1", 12, INFO, MONO, "middle", 700)

# Flow 2: direct-tcpip (Left -> Right)
d.arrow([(152, 308), (200, 308)], OK, "ok", 1.5)
d.t(176, 296, "2", 12, OK, MONO, "middle", 700)
d.arrow([(328, 308), (380, 308)], OK, "ok", 1.5)
d.arrow([(580, 308), (632, 308)], OK, "ok", 1.5)
d.arrow([(760, 308), (808, 308)], OK, "ok", 1.5)
d.t(784, 296, "2", 12, OK, MONO, "middle", 700)

# Flow 3: forwarded-tcpip (Right -> Left)
d.arrow([(808, 380), (760, 380)], WARN, "warn", 1.5)
d.t(784, 368, "3", 12, WARN, MONO, "middle", 700)
d.arrow([(632, 380), (580, 380)], WARN, "warn", 1.5)
d.arrow([(380, 380), (328, 380)], WARN, "warn", 1.5)
d.arrow([(200, 380), (152, 380)], WARN, "warn", 1.5)
d.t(176, 368, "3", 12, WARN, MONO, "middle", 700)

# 4. Left Endpoints (x=28, w=124, h=52)
d.tone(28, 210, 124, 52, INFO, r=6, op="12", sw=1.1)
d.t(90, 232, "터미널 (PTY)", 13, INK, KR, "middle", 600)
d.t(90, 252, "셸 입출력", 13, MUTED, KR, "middle")

d.tone(28, 282, 124, 52, OK, r=6, op="12", sw=1.1)
d.t(90, 304, "DB 앱", 13, INK, KR, "middle", 600)
d.t(90, 324, "127.0.0.1:5432", 11, OK, MONO, "middle")

d.tone(28, 354, 124, 52, WARN, r=6, op="12", sw=1.1)
d.t(90, 376, "로컬 웹 앱", 13, INK, KR, "middle", 600)
d.t(90, 396, "127.0.0.1:3000", 11, WARN, MONO, "middle")

# 5. Local ssh process box (x=200, y=152, w=128, h=272)
d.box(200, 152, 128, 272, PAPER2, RULE, 1.1, r=6)
d.t(264, 174, "ssh 프로세스", 13, INK, KR, "middle", 600)
d.t(264, 194, "유저공간 소켓", 13, MUTED, KR, "middle")
d.line(212, 206, 316, 206, RULE, 0.8)
d.t(264, 240, "PTY 스트림", 13, INFO, KR, "middle")
d.line(212, 272, 316, 272, RULE, 0.8)
d.t(264, 304, "listen()", 11, OK, MONO, "middle", 600)
d.t(264, 322, "127.0.0.1:5432", 11, MUTED, MONO, "middle")
d.line(212, 344, 316, 344, RULE, 0.8)
d.t(264, 376, "connect()", 11, WARN, MONO, "middle", 600)
d.t(264, 394, "127.0.0.1:3000", 11, MUTED, MONO, "middle")

# 6. Center Multiplexed Channel Strips (x=380, w=200, h=52)
d.tone(380, 210, 200, 52, INFO, r=6, op="18", sw=1.1)
d.t(480, 232, "ch#0 session", 12, INFO, MONO, "middle", 600)
d.t(480, 252, "대화형 셸 채널", 13, MUTED, KR, "middle")

d.tone(380, 282, 200, 52, OK, r=6, op="18", sw=1.1)
d.t(480, 304, "ch#1 direct-tcpip", 12, OK, MONO, "middle", 600)
d.t(480, 324, "로컬 포워딩 (-L)", 13, MUTED, KR, "middle")

d.tone(380, 354, 200, 52, WARN, r=6, op="18", sw=1.1)
d.t(480, 376, "ch#2 forwarded-tcpip", 11, WARN, MONO, "middle", 600)
d.t(480, 396, "원격 포워딩 (-R)", 13, MUTED, KR, "middle")

# 7. Remote sshd process box (x=632, y=152, w=128, h=272)
d.box(632, 152, 128, 272, PAPER2, RULE, 1.1, r=6)
d.t(696, 174, "sshd 프로세스", 13, INK, KR, "middle", 600)
d.t(696, 194, "유저공간 소켓", 13, MUTED, KR, "middle")
d.line(644, 206, 748, 206, RULE, 0.8)
d.t(696, 240, "셸 실행", 13, INFO, KR, "middle")
d.line(644, 272, 748, 272, RULE, 0.8)
d.t(696, 304, "connect()", 11, OK, MONO, "middle", 600)
d.t(696, 322, "src=10.10.1.10", 11, MUTED, MONO, "middle")
d.line(644, 344, 748, 344, RULE, 0.8)
d.t(696, 376, "listen()", 11, WARN, MONO, "middle", 600)
d.t(696, 394, "127.0.0.1:8080", 11, MUTED, MONO, "middle")

# 8. Right Endpoints (x=808, w=124, h=52)
d.tone(808, 210, 124, 52, INFO, r=6, op="12", sw=1.1)
d.t(870, 232, "원격 셸", 13, INK, KR, "middle", 600)
d.t(870, 252, "bash · 명령", 13, MUTED, KR, "middle")

d.tone(808, 282, 124, 52, OK, r=6, op="12", sw=1.1)
d.t(870, 304, "내부 DB", 13, INK, KR, "middle", 600)
d.t(870, 324, "10.10.2.20:5432", 11, OK, MONO, "middle")

d.tone(808, 354, 124, 52, WARN, r=6, op="12", sw=1.1)
d.t(870, 376, "원격 요청자", 13, INK, KR, "middle", 600)
d.t(870, 396, "127.0.0.1:8080", 11, WARN, MONO, "middle")

# 9. OS Kernel Boundary Note
d.o.append(
    f'<rect x="16" y="460" width="928" height="28" rx="4" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.9"/>'
)
d.t(480, 479, "OS 경계: ip_forward · 라우팅 변경 없음 · 유저공간 복사", 13, MUTED, KR, "middle")

# 10. Legend
d.legend(
    LEG_Y,
    [
        ("1 session", INFO),
        ("2 direct-tcpip", OK),
        ("3 forwarded-tcpip", WARN),
        ("단일 TCP :22 (초점)", ACC),
    ],
)

d.save("07-01.ssh-channel-multiplexing.svg")

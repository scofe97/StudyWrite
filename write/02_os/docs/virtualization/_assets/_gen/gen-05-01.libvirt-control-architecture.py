#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""05-01. libvirt 제어 계층과 도메인·콘솔·격리망 경계 아키텍처."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 13px 한글 가독성과 범례 간격을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def group_box(self, x, y, w, h, label):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 14, y + 24, label, 13, MUTED, KR, "start", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W, H = 960, 500
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "ARCHITECTURE · 05-01",
    "libvirt 제어 계층과 도메인·격리망 경계",
    "virsh CLI와 OpenStack Nova가 공통 불변 식별자 domain UUID로 qemu:///system(virtqemud 또는 libvirtd)을 호출하고, 데몬이 도메인 XML로 QEMU 프로세스를 실행해 QMP 소켓으로 제어하는 구조를 비교 대상인 qemu:///session 비특권 모드와 구분해 보여 준다. 커널 /dev/kvm ioctl, VNC 직접 수신, 가상 NIC 에뮬레이션은 QEMU 프로세스가 맡고, qemu:///system에서 TAP을 만들어 격리망 브리지에 붙이는 것과 직렬 콘솔(serial0) PTY 스트림 중개는 데몬이 맡는다.",
    lead="domain UUID로 호출된 데몬은 QEMU 실행·QMP·직렬 콘솔을, QEMU는 /dev/kvm·VNC 직접 수신·가상 NIC를 맡습니다",
)

# 1. Z-order: 구획(Zones) 먼저 배치 (열 사이 충분한 간격 확보)
d.group_box(16, 100, 196, 332, "제어 클라이언트")
d.group_box(292, 100, 232, 332, "libvirt 데몬")
d.group_box(684, 100, 260, 332, "호스트 런타임")

# 2. Z-order: 직각 화살표 (노드 아래 레이어, 대각선 금지)
# 1a: virsh CLI -> virtqemud (y=180)
d.arrow([(196, 180), (308, 180)], INFO, "info", 1.5)
# 1b: OpenStack Nova -> virtqemud (elbow at x=248)
d.arrow([(196, 304), (248, 304), (248, 220), (308, 220)], INFO, "info", 1.4)
# 2: virtqemud -> QEMU 프로세스 (y=180)
d.arrow([(508, 180), (700, 180)], ACC, "acc", 1.6)
# 3: virtqemud -> 직렬 콘솔 PTY 스트림 전용 (elbow at x=548)
d.arrow([(508, 228), (548, 228), (548, 384), (700, 384)], INFO, "info", 1.4)
# 4: QEMU 프로세스 -> 격리망 (vertical down at x=814, len=48)
d.arrow([(814, 228), (814, 276)], WARN, "warn", 1.4)

# 화살표 라벨 (구획 테두리·선과 충분한 여백 확보)
d.t(252, 164, "1 UUID 제어", 13, INFO, KR, "middle", 600)
d.t(604, 164, "2 QEMU 실행·QMP 제어", 13, ACC, KR, "middle", 600)
d.t(616, 368, "3 직렬 PTY 중개", 13, INFO, KR, "middle", 600)
d.t(826, 256, "4 가상 NIC", 13, WARN, KR, "start", 600)

# 3. Z-order: 노드 상자
# Zone 1: 제어 클라이언트
d.tone(32, 144, 164, 72, INFO, r=6, op="12", sw=1.2)
d.t(114, 172, "virsh CLI", 14, INK, MONO, "middle", 600)
d.t(114, 196, "운영자 제어", 13, MUTED, KR, "middle", 500)

d.tone(32, 268, 164, 72, INFO, r=6, op="12", sw=1.2)
d.t(114, 296, "OpenStack Nova", 13, INK, MONO, "middle", 600)
d.t(114, 320, "server_id = UUID", 12, MUTED, MONO, "middle", 500)

d.t(114, 384, "시작: UUID 호출", 13, OK, KR, "middle", 600)

# Zone 2: libvirt 데몬 (Focal 1곳: ACC)
d.tone(308, 144, 200, 108, ACC, r=6, op="16", sw=1.6)
d.t(408, 172, "virtqemud / libvirtd", 13, ACC, MONO, "middle", 700)
d.t(408, 198, "qemu:///system", 12, INK, MONO, "middle", 600)
d.t(408, 226, "영속 XML · 임시 VM", 13, MUTED, KR, "middle", 500)

# 비교 대상 모드 (점선 테두리로 주 흐름과 분리 명시)
d.o.append(
    f'<rect x="308" y="292" width="200" height="96" rx="6" '
    f'fill="{WARN}10" stroke="{WARN}" stroke-width="1.1" stroke-dasharray="4 3"/>'
)
d.t(408, 318, "qemu:///session", 13, WARN, MONO, "middle", 600)
d.t(408, 344, "비교 대상 · 비특권 UID", 13, INK, KR, "middle", 500)
d.t(408, 370, "시스템 브리지 제한", 13, MUTED, KR, "middle", 500)

# Zone 3: 호스트 런타임
d.tone(700, 144, 228, 84, OK, r=6, op="14", sw=1.2)
d.t(814, 168, "QEMU 프로세스", 14, OK, KR, "middle", 600)
d.t(814, 192, "/dev/kvm ioctl", 12, MUTED, MONO, "middle", 500)
d.t(814, 216, "VNC 서버 직접 수신", 13, INK, KR, "middle", 500)

d.tone(700, 276, 228, 60, WARN, r=6, op="12", sw=1.2)
d.t(814, 300, "격리망 (Isolated)", 13, WARN, KR, "middle", 600)
d.t(814, 324, "forward 없음 · NAT 차단", 13, MUTED, KR, "middle", 500)

d.tone(700, 352, 228, 64, INFO, r=6, op="12", sw=1.2)
d.t(814, 378, "직렬 콘솔 (PTY 전용)", 13, INK, KR, "middle", 600)
d.t(814, 402, "serial0 (ttyS0)", 12, MUTED, MONO, "middle", 500)

# 범례 (하단 여유 30px >= 16px)
d.legend(
    448,
    [
        ("클라이언트·직렬 콘솔", INFO),
        ("system 데몬(초점)", ACC),
        ("QEMU·KVM·VNC", OK),
        ("격리·비교 모드", WARN),
    ],
)

out = d.save("05-01.libvirt-control-architecture.svg")
print("saved:", out)

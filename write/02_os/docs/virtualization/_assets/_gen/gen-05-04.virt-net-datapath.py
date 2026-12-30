#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""05-04. VM·컨테이너 가상 네트워크 데이터패스 (TAP·veth·Linux Bridge·OVS/OVN·eBPF)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 13px 한글 가독성과 범례 간격을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 24, "LEGEND", 8, MUTED, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 13}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 24, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw

    def zone_at(self, x, y, w, h, label, lx, size=13, c=MUTED):
        """영역 점선 박스와 마스크 라벨을 지정 x(lx)에 배치해 수직 화살표 관통을 피한다."""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = any("가" <= ch <= "힣" for ch in str(label))
        tw = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(label)) + 16
        self.o.append(
            f'<rect x="{lx}" y="{y - size * 0.75}" width="{tw:.1f}" height="{size * 1.5}" fill="{PAPER}"/>'
        )
        self.t(lx + 8, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)


W, H = 960, 712
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "VIRTUALIZATION · 05-04 · ARCHITECTURE",
    "VM·컨테이너 가상 네트워크 데이터패스 대조",
    "게스트·컨테이너 격리 공간, 호스트 유저공간(Ring 3), 호스트 커널 데이터패스(Ring 0), 물리 NIC 네 계층에서 세 패킷 경로를 비교한다. 경로 A는 vhost-net 활성 전제로 VM virtio-net이 A1(vhost-net Ring 0 직결)을 통해 TAP으로 건너뛰고(QEMU는 TAP fd 제어만 수행), A2 Linux Bridge, A3 물리 NIC로 송출된다. 경로 B는 컨테이너 A eth0이 B1 호스트 veth, B2 openvswitch.ko(br-int)로 들어가 캐시 미스 시에만 B3 upcall로 ovs-vswitchd 판정 후 Megaflow를 적재하며, 히트 시 B4로 직행해 genev_sys_6081(Geneve 터널 포트)과 B5를 거쳐 물리 NIC로 나간다. 경로 C는 컨테이너 B eth0(veth·netkit)이 C1 eBPF tc·netkit 훅을 거쳐 목적지에 따라 C2a bpf_redirect_neigh(Pod→물리 NIC) 또는 C2b bpf_redirect_peer(Pod→피어 Netns 컨테이너)로 갈라진다.",
    lead="VM(vhost-net·TAP·Bridge), 컨테이너(veth·OVS/OVN), eBPF 단축 경로의 계층 경유 차이",
)

# 1. Z-order: 실제 실행 계층 구획 (flat zones 3개, 화살표 통과 x와 라벨 분리)
d.zone_at(16, 244, 192, 372, "게스트·컨테이너", 28, 13, MUTED)
d.zone_at(268, 100, 536, 96, "호스트 유저공간 (Ring 3)", 284, 13, MUTED)
d.zone_at(268, 244, 536, 372, "호스트 커널 (Ring 0)", 620, 13, MUTED)

# 물리 계층 열 라벨
d.t(890, 248, "물리 계층", 13, MUTED, KR, "middle", 600)

# 2. Z-order: 직각 화살표 (노드 뒤 레이어)
# 제어선: QEMU -> TAP (수직 점선, 무교차 — 라벨 좌측 end 정렬로 B3 upcall과 완전 분리)
d.arrow([(336, 180), (336, 276)], MUTED, "ar", 1.2, dash="3 3")
d.t(326, 224, "TAP fd (제어)", 13, MUTED, KR, "end")

# ── 경로 A: VM -> TAP (vhost-net) -> Linux Bridge -> 물리 NIC (INFO) ──
d.arrow([(192, 304), (276, 304)], INFO, "info", 1.6)
d.t(234, 292, "A1", 11, INFO, MONO, "middle", 700)
d.t(238, 322, "vhost-net", 11, INFO, MONO, "middle")

d.arrow([(392, 304), (420, 304)], INFO, "info", 1.6)
d.t(406, 292, "A2", 11, INFO, MONO, "middle", 700)

# A3: Linux Bridge -> 물리 NIC (수평 직선, y=304)
d.arrow([(540, 304), (836, 304)], INFO, "info", 1.6)
d.t(716, 292, "A3 커널 브리지 송출", 13, INFO, KR, "middle", 600)

# ── 경로 B: 컨테이너 A -> veth -> openvswitch.ko(br-int) -> genev_sys_6081 -> 물리 NIC (WARN + ACC focal) ──
d.arrow([(192, 400), (276, 400)], WARN, "warn", 1.8)
d.t(230, 388, "B1", 11, WARN, MONO, "middle", 700)

d.arrow([(384, 400), (420, 400)], WARN, "warn", 1.8)
d.t(402, 388, "B2", 11, WARN, MONO, "middle", 700)

# B3 upcall (미스 시에만 점선 상승, Linux Bridge 우측 20px 이격, y=304 실선 A3를 반원 브리지로 넘음)
d.path(
    "M 560,372 V 312 a 8,8 0 0,0 0,-16 V 184",
    WARN,
    1.2,
    m="warn",
    dash="4 3",
)
d.t(552, 224, "B3 upcall (미스 시)", 13, WARN, KR, "end", 600)

# Megaflow 적재 (점선 하강, y=304 실선 A3를 반원 브리지로 넘음)
d.path(
    "M 588,180 V 296 a 8,8 0 0,1 0,16 V 368",
    ACC,
    1.3,
    m="acc",
    dash="4 3",
)
d.t(596, 224, "Megaflow 적재", 13, ACC, KR, "start", 600)

# B4: openvswitch.ko -> genev_sys_6081 (히트 시 커널 직행 강조 2.2px 실선)
d.arrow([(604, 400), (668, 400)], WARN, "warn", 2.2)
d.t(636, 388, "B4", 11, WARN, MONO, "middle", 700)
d.t(636, 419, "히트 직행", 13, WARN, KR, "middle", 600)

# B5: genev_sys_6081 -> 물리 NIC
d.arrow([(796, 400), (836, 400)], WARN, "warn", 1.8)
d.t(816, 388, "B5", 11, WARN, MONO, "middle", 700)

# ── 경로 C: 컨테이너 B -> eBPF tc / netkit -> NIC (bpf_redirect_neigh) / 피어 Netns (bpf_redirect_peer) (OK) ──
d.arrow([(192, 496), (276, 496)], OK, "ok", 1.6)
d.t(230, 484, "C1", 11, OK, MONO, "middle", 700)

# C2a: eBPF tc -> 물리 NIC (bpf_redirect_neigh)
d.arrow([(508, 496), (836, 496)], OK, "ok", 1.6)
d.t(672, 482, "C2a bpf_redirect_neigh", 12, OK, MONO, "middle", 600)
d.t(672, 515, "Pod→NIC (이웃 조회)", 13, OK, KR, "middle")

# C2b: eBPF tc -> 피어 컨테이너 Netns (bpf_redirect_peer) — 라벨은 커널 존 내부(x=378 중심)로 배치
d.arrow([(472, 524), (472, 572), (192, 572)], OK, "ok", 1.6)
d.t(374, 560, "C2b bpf_redirect_peer", 12, OK, MONO, "middle", 600)
d.t(374, 592, "Pod↔Pod (타 Netns)", 13, OK, KR, "middle")

# 3. Z-order: 노드 상자
# ── 호스트 유저공간 (Ring 3) ──
d.box(276, 124, 120, 56, PAPER2, MUTED, 1.1, 6)
d.t(336, 148, "QEMU", 13, INK, MONO, "middle", 600)
d.t(336, 168, "장치 제어", 13, MUTED, KR, "middle")

d.tone(504, 124, 224, 56, WARN, 6, "12", 1.2)
d.t(616, 148, "ovs-vswitchd", 13, WARN, MONO, "middle", 600)
d.t(616, 168, "OpenFlow 판정", 13, MUTED, KR, "middle")

# ── 좌측: 게스트 · 컨테이너 ──
d.tone(32, 276, 160, 56, INFO, 6, "12", 1.2)
d.t(112, 300, "VM 게스트", 13, INK, KR, "middle", 600)
d.t(112, 320, "virtio-net", 12, MUTED, MONO, "middle")

d.tone(32, 372, 160, 56, WARN, 6, "12", 1.2)
d.t(112, 396, "컨테이너 A", 13, INK, KR, "middle", 600)
d.t(112, 416, "eth0 (veth 쌍)", 13, MUTED, KR, "middle")

d.tone(32, 468, 160, 56, OK, 6, "12", 1.2)
d.t(112, 492, "컨테이너 B", 13, INK, KR, "middle", 600)
d.t(112, 512, "eth0 (veth·netkit)", 12, MUTED, MONO, "middle")

d.tone(32, 544, 160, 56, OK, 6, "12", 1.2)
d.t(112, 568, "피어 컨테이너", 13, INK, KR, "middle", 600)
d.t(112, 588, "타 Netns (veth·netkit)", 11, MUTED, MONO, "middle")

# ── 중앙: 호스트 커널 데이터패스 (Ring 0) ──
# Row A: VM
d.tone(276, 276, 116, 56, INFO, 6, "12", 1.2)
d.t(334, 300, "TAP", 13, INK, MONO, "middle", 600)
d.t(334, 320, "/dev/net/tun", 11, MUTED, MONO, "middle")

d.tone(420, 276, 120, 56, INFO, 6, "12", 1.2)
d.t(480, 300, "Linux Bridge", 13, INK, MONO, "middle", 600)
d.t(480, 320, "FDB · netfilter", 11, MUTED, MONO, "middle")

# Row B: 컨테이너 A (Focal 1곳: openvswitch.ko br-int · Megaflow)
d.tone(276, 372, 108, 56, WARN, 6, "12", 1.2)
d.t(330, 396, "호스트 veth", 13, INK, KR, "middle", 600)
d.t(330, 416, "L2 피어", 13, MUTED, KR, "middle")

d.tone(420, 372, 184, 56, ACC, 6, "16", 1.6)
d.t(512, 396, "openvswitch.ko", 13, ACC, MONO, "middle", 700)
d.t(512, 416, "br-int · Megaflow", 12, INK, MONO, "middle")

d.tone(668, 372, 128, 56, WARN, 6, "12", 1.2)
d.t(732, 396, "genev_sys_6081", 12, INK, MONO, "middle", 600)
d.t(732, 416, "Geneve 터널 포트", 13, MUTED, KR, "middle")

# Row C: 컨테이너 B (eBPF 단축 경로)
d.tone(276, 468, 232, 56, OK, 6, "14", 1.3)
d.t(392, 492, "eBPF tc / netkit", 13, OK, MONO, "middle", 600)
d.t(392, 512, "veth · netkit BPF 훅", 12, MUTED, KR, "middle")

# ── 우측: 물리 NIC ──
d.box(836, 276, 108, 248, PAPER2, MUTED, 1.2, 6)
d.t(890, 384, "물리 NIC", 14, INK, KR, "middle", 600)
d.t(890, 410, "언더레이", 13, MUTED, KR, "middle")
d.t(890, 434, "송수신", 13, MUTED, KR, "middle")

# 4. 범례 (2행: 색상 + 점선 의미, 하단 여유 24px >= 16px)
d.legend(
    636,
    [
        ("A VM·Bridge", INFO),
        ("B veth·OVS/OVN", WARN),
        ("Megaflow(초점)", ACC),
        ("C eBPF 우회", OK),
    ],
)
d.line(92, 682, 120, 682, MUTED, 1.3, "3 3")
d.t(128, 686, "점선: 제어·upcall(미스)·캐시 적재", 13, MUTED, KR, "start")

out = d.save(os.path.join(HERE, "..", "05-04.virt-net-datapath.svg"))
print("wrote:", out)

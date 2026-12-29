#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-timeline
"""05-01. VM 기동(running)과 게스트 OS 준비(login:) 시점 간극 타임라인."""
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


W, H = 960, 496
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "TIMELINE · 05-01",
    "VM 기동 상태(running)와 게스트 OS 준비 시점",
    "격리망 경량 클라우드 이미지 시험 예시 기준으로 t=0s virsh start 요청 뒤 t=2~3s에 libvirt running(booted)이 찍히지만 게스트 OS는 아직 준비되지 않았고, 축 단절(//) 이후 169.254.169.254 메타데이터 조회 재시도와 타임아웃 구간 동안 VNC에는 유저공간 출력이 빠져 멈춘 듯 보이지만 부팅이 진행되며, t≈54s에 /dev/ttyS0 login: 프롬프트가 준비되는 흐름을 Kubernetes Pod Running 대 Ready(54초 기준 정렬)와 대조한다.",
    lead="libvirt의 running(2~3초)은 QEMU 기동이며, 격리망 메타데이터 대기를 거친 login:(약 54초 예시)과 다릅니다",
)

# 타임라인 두 구간 (축 단절 // 로 비선형 왜곡 방지)
# Seg 1: 0s..5s  -> x=48..228 (36 px/s)
# Break: x=240..276
# Seg 2: 5s..60s -> x=288..728 (8 px/s), 이후 준비 완료 연장축 -> x=912
AY = 212

# 상단 구간 구획
d.o.append(
    f'<rect x="24" y="96" width="220" height="220" rx="8" '
    f'fill="{ACC}06" stroke="{ACC}44" stroke-width="1" stroke-dasharray="4 4"/>'
)
d.t(38, 118, "초기 기동 (0~5초)", 13, ACC, KR, "start", 600)

d.o.append(
    f'<rect x="272" y="96" width="668" height="220" rx="8" '
    f'fill="{INFO}06" stroke="{INFO}44" stroke-width="1" stroke-dasharray="4 4"/>'
)
d.t(288, 118, "격리망 부팅·메타데이터 대기 (5~60초+ 예시)", 13, INFO, KR, "start", 600)


def x_seg1(sec):
    return round(48 + sec * 36)


def x_seg2(sec):
    return round(288 + (sec - 5) * 8)


# 수평 기준선
d.line(48, AY, 228, AY, MUTED, 1.4)
d.arrow([(288, AY), (916, AY)], MUTED, "ar", 1.4)
d.t(258, AY + 5, "//", 13, MUTED, MONO, "middle", 700)

# 눈금
for sec in (0, 5):
    x = x_seg1(sec)
    d.line(x, AY - 6, x, AY + 6, MUTED, 1.1)
    d.t(x, AY + 22, f"{sec}s", 12, MUTED, MONO, "middle", 500)
for sec in (10, 30, 50, 60):
    x = x_seg2(sec)
    d.line(x, AY - 6, x, AY + 6, MUTED, 1.1)
    d.t(x, AY + 22, f"{sec}s", 12, MUTED, MONO, "middle", 500)

# 1. t=0s virsh start (아래 배치)
x0 = x_seg1(0)
d.line(x0, AY + 28, x0, AY + 56, INFO, 1.2)
d.o.append(f'<circle cx="{x0}" cy="{AY}" r="4.5" fill="{INFO}" stroke="{PAPER}" stroke-width="1.5"/>')
d.t(x0, AY + 74, "1 virsh start", 13, INFO, MONO, "start", 600)
d.t(x0, AY + 94, "virDomainCreate", 12, MUTED, MONO, "start", 500)

# 2. t=2~3s running (Focal 1곳: ACC, 위 배치)
x2 = x_seg1(2.5)
d.line(x2, AY - 6, x2, AY - 40, ACC, 1.5)
d.o.append(f'<circle cx="{x2}" cy="{AY}" r="6" fill="{ACC}" stroke="{PAPER}" stroke-width="1.5"/>')
d.t(x2, AY - 66, "2 t=2~3s · running", 13, ACC, KR, "middle", 700)
d.t(x2, AY - 46, "QEMU 기동 · OS 미준비", 13, INK, KR, "middle", 600)

# 3. 메타데이터 조회 재시도 구간 막대 (10s~50s, WARN)
xm0, xm1 = x_seg2(10), x_seg2(50)
xmid = round((xm0 + xm1) / 2)
d.o.append(f'<rect x="{xm0}" y="{AY - 10}" width="{xm1 - xm0}" height="20" rx="4" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{xm0}" y="{AY - 10}" width="{xm1 - xm0}" height="20" rx="4" '
    f'fill="{WARN}20" stroke="{WARN}" stroke-width="1.2"/>'
)
d.t(xmid, AY - 22, "3 169.254.169.254 재시도·타임아웃", 13, WARN, KR, "middle", 600)

# VNC 관찰 주석 (재시도 구간 막대 바로 아래에 박스 연결)
d.tone(xm0, AY + 44, xm1 - xm0, 44, WARN, r=6, op="08", sw=1.0)
d.t(xmid, AY + 63, "VNC: 유저공간 출력 생략", 13, INK, KR, "middle", 600)
d.t(xmid, AY + 81, "정지 오인 · 실제 부팅 진행 중", 13, MUTED, KR, "middle", 500)

# 4. t≈54s login: 준비 완료 (OK, 위 배치 + 하단 Pod Ready 왼쪽 변과 수직 정렬)
x54 = x_seg2(54)
d.line(x54, AY - 5, x54, AY - 40, OK, 1.4)
d.line(x54, AY + 6, x54, 368, OK, 1.0, dash="3 4")
d.o.append(f'<circle cx="{x54}" cy="{AY}" r="5" fill="{OK}" stroke="{PAPER}" stroke-width="1.5"/>')
d.t(x54, AY - 66, "4 t≈54s · ttyS0 login:", 13, OK, KR, "start", 700)
d.t(x54, AY - 46, "게스트 OS 준비 완료", 13, INK, KR, "start", 600)

# 하단 대응 띠: Kubernetes Pod STATUS 비교 (Pod Running은 2~3초, Pod Ready 왼쪽 변은 54초 정렬)
d.o.append(
    f'<rect x="24" y="336" width="916" height="84" rx="8" '
    f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
)
d.t(40, 358, "Kubernetes Pod STATUS 대응", 13, MUTED, KR, "start", 600)

d.tone(138, 370, 246, 38, ACC, r=6, op="12", sw=1.2)
d.t(261, 394, "Pod Running · READY 0/1", 13, INK, KR, "middle", 600)

d.arrow([(388, 389), (676, 389)], MUTED, "ar", 1.3, dash="4 3")
d.t(532, 379, "준비 판별 대기", 13, MUTED, KR, "middle", 500)

d.tone(x54, 370, 240, 38, OK, r=6, op="14", sw=1.2)
d.t(x54 + 120, 394, "Pod Ready · READY 1/1", 13, OK, KR, "middle", 600)

# 범례 (하단 여유 30px >= 16px)
d.legend(
    444,
    [
        ("시작 요청", INFO),
        ("running(초점)", ACC),
        ("메타데이터 지연", WARN),
        ("OS·Pod 준비", OK),
    ],
)

out = d.save("05-01.vm-boot-readiness-timeline.svg")
print("saved:", out)

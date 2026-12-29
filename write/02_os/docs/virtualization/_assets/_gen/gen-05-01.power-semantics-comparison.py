#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
"""05-01. VM 전원 제어 3종(shutdown·reboot·destroy) 상태 전이와 검증 함정."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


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

    def end_dot(self, cx, cy, col):
        self.o.append(
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="{PAPER}" stroke="{col}" stroke-width="1.6"/>'
        )
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="{col}"/>')


W, H = 960, 568
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "STATE MACHINE · 05-01",
    "VM 전원 제어 3종의 상태 전이와 판정 함정",
    "running 상태에서 출발하는 세 전원 제어 경로를 비교한다. virsh shutdown은 에이전트(구성 시 우선) 또는 ACPI 신호를 보내 전원 이벤트 처리기·에이전트 응답 시 shut off(shutdown)로 끝나고 미응답 시 강제 종료 없이 running에 남는다. virsh reboot은 사전에 reboot 이벤트를 구독한 뒤 요청해야 하며, 기본 on_reboot=restart 설정에서 domstate가 running으로 유지되는 함정(초점)이 있어 수신 이벤트와 /proc/sys/kernel/random/boot_id 변경 대조가 필요하다. virsh destroy는 호스트 QEMU를 즉시 종료해 shut off(destroyed)로 내리며 영속 정의와 디스크는 유지되나 캐시·DB 무결성은 보장하지 않는다.",
    lead="shutdown(협조)·reboot(사전 구독·running 유지 함정)·destroy(즉시 차단)의 상태 전이와 판정 기준입니다",
)

# 1. Z-order: 직각 전이 화살표 먼저 배치
# 시작 점 -> running
d.arrow([(28, 292), (72, 292)], INFO, "info", 1.4)

# Track 1: shutdown (running top -> 에이전트·ACPI -> shut off / 미응답 복귀)
d.arrow([(120, 248), (120, 140), (268, 140)], OK, "ok", 1.5)
d.arrow([(472, 140), (632, 140)], OK, "ok", 1.5)
d.arrow([(864, 140), (908, 140)], OK, "ok", 1.4)
# 1b: 처리기·에이전트 미응답 -> running 유지 (dashed WARN)
d.arrow([(370, 172), (370, 208), (176, 208), (176, 248)], WARN, "warn", 1.4, dash="4 3")

# Track 2: reboot (Focal 1곳: ACC, 사전 event 구독 선행 명시)
d.arrow([(208, 292), (356, 292)], ACC, "acc", 1.6)
d.arrow([(548, 292), (632, 292)], INFO, "info", 1.5)
# 재부팅 뒤 running 유지 순환
d.arrow([(452, 328), (452, 364), (176, 364), (176, 336)], ACC, "acc", 1.3, dash="4 3")

# Track 3: destroy (running bottom -> 즉시 차단 -> shut off)
d.arrow([(120, 336), (120, 444), (268, 444)], BAD, "bad", 1.5)
d.arrow([(472, 444), (632, 444)], BAD, "bad", 1.5)
d.arrow([(864, 444), (908, 444)], BAD, "bad", 1.4)

# 2. 화살표 라벨 (선과 충분한 여백 확보)
d.t(132, 124, "1 virsh shutdown", 13, OK, MONO, "start", 600)
d.t(552, 124, "1a 처리기·에이전트 응답", 13, OK, KR, "middle", 600)
d.t(280, 228, "1b 미응답 · 미강제종료", 13, WARN, KR, "middle", 600)

d.t(282, 258, "사전 event 구독 후", 13, INFO, KR, "middle", 600)
d.t(282, 280, "2 virsh reboot", 13, ACC, MONO, "middle", 700)
d.t(590, 276, "수신·대조", 13, INFO, KR, "middle", 600)
d.t(314, 384, "running 유지 (함정)", 13, ACC, KR, "middle", 600)

d.t(132, 428, "3 virsh destroy", 13, BAD, MONO, "start", 600)
d.t(552, 428, "즉시 차단", 13, BAD, KR, "middle", 600)

# 3. 상태 노드 (rx=8) 및 시작/종료 점
# Start dot
d.o.append(f'<circle cx="22" cy="292" r="6" fill="{INK}"/>')

# running 상태
d.tone(72, 248, 136, 88, INFO, r=8, op="14", sw=1.4)
d.t(140, 278, "running", 15, INFO, MONO, "middle", 700)
d.t(140, 302, "QEMU 기동 중", 13, INK, KR, "middle", 500)
d.t(140, 324, "시작 상태", 13, MUTED, KR, "middle", 500)

# Track 1 노드
d.tone(268, 108, 204, 64, OK, r=8, op="12", sw=1.2)
d.t(370, 134, "에이전트 · ACPI 신호", 13, INK, KR, "middle", 600)
d.t(370, 158, "전원 처리기·에이전트 의존", 13, MUTED, KR, "middle", 500)

d.tone(632, 108, 232, 64, OK, r=8, op="14", sw=1.3)
d.t(748, 134, "shut off (shutdown)", 13, OK, MONO, "middle", 600)
d.t(748, 158, "디스크 정리 · 정상 종료", 13, MUTED, KR, "middle", 500)
d.end_dot(920, 140, OK)

# Track 2 노드 (Focal 1곳: ACC)
d.tone(356, 256, 192, 72, ACC, r=8, op="18", sw=1.6)
d.t(452, 284, "재부팅 진행 (비동기)", 13, ACC, KR, "middle", 700)
d.t(452, 310, "domstate=running", 12, INK, MONO, "middle", 600)

d.tone(632, 256, 296, 72, INFO, r=8, op="12", sw=1.2)
d.t(780, 284, "사전 구독 이벤트 수신", 13, INK, KR, "middle", 600)
d.t(780, 310, "boot_id 전후 변경 확인", 13, INFO, KR, "middle", 600)

# Track 3 노드
d.tone(268, 412, 204, 64, BAD, r=8, op="12", sw=1.2)
d.t(370, 438, "호스트 QEMU 강제 종료", 13, BAD, KR, "middle", 600)
d.t(370, 462, "게스트 응답 대기 없음", 13, MUTED, KR, "middle", 500)

d.tone(632, 412, 232, 64, BAD, r=8, op="14", sw=1.3)
d.t(748, 438, "shut off (destroyed)", 13, BAD, MONO, "middle", 600)
d.t(748, 462, "정의·디스크 유지 · 캐시 미보장", 13, MUTED, KR, "middle", 500)
d.end_dot(920, 444, BAD)

# 범례 (하단 여유 30px >= 16px)
d.legend(
    516,
    [
        ("시작·검증", INFO),
        ("정상 종료(협조)", OK),
        ("미응답 유지", WARN),
        ("재부팅 함정(초점)", ACC),
        ("강제 차단 위험", BAD),
    ],
)

out = d.save("05-01.power-semantics-comparison.svg")
print("saved:", out)

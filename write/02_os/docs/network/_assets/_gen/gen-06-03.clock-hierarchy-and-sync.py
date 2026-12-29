#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 5905 (NTPv4 UDP :123, Stratum, T1~T4), chrony.conf(5) 4.9 (driftfile, rtcsync), adjtimex(2), hwclock(8) (11-minute mode, --systohc, --hctosys), timedatectl(1) & systemd-timedated.service(8) (ntp-units.d)
# 타입 스펙: type-architecture
"""외부 NTP 서버(Stratum 1~2) → 유저공간 chronyd(+ timedatectl·hwclock) → 커널 시스템 시계 ↔ 하드웨어 RTC 3계층 동기화 아키텍처."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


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
        self.t(x + 16, y + 24, label, size, c, KR, "start", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 36


W, H = 960, 548
LEG_Y = 496
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = ArchD(
    W,
    H,
    "NTP · CHRONY · KERNEL · RTC CLOCK ARCHITECTURE",
    "리눅스 시계 계층과 chrony 동기화 경로",
    "외부 NTP 서버(Stratum 1~2, UDP 123)의 타임스탬프 응답(1)을 유저공간 chronyd가 수신해 오프셋(-12us 예시)을 계산하고 "
    "adjtimex(2) 시스템 콜로 커널 시스템 시계(CLOCK_REALTIME)를 보정한다(2). 동기화 상태에서 rtcsync가 켜져 있으면 "
    "리눅스 커널이 11분마다 시스템 시계를 하드웨어 RTC에 복사하며(3), 부팅 시에는 RTC에서 커널 시계를 초기화한다(4). "
    "timedatectl은 ntp-units.d를 통해 chronyd 유닛을 제어하고(5), hwclock은 /dev/rtc0 하드웨어 시계를 직접 읽거나 쓴다(6).",
    lead="외부 NTP 응답 → 유저공간 chronyd(초점) → 커널 시스템 시계 ↔ 하드웨어 RTC 3계층 경계입니다",
)

# ── 실행 계층 구획 (3 flat zones, 4px grid) ─────────────────────────────────
# Zone 1: 외부 NTP 망 (x=16..196, w=180, h=156) — 상단 외부 서버만 감쌈
# Zone 2: 유저공간 Ring 3 (x=276..584, w=308, h=356)
# Zone 3: 커널 · 하드웨어 (x=688..944, w=256, h=356) — Zone 2~3 사이 104px 여유
ZY = 112
d.zone(16, ZY, 180, 156, "외부 NTP 망")
d.zone(276, ZY, 308, 356, "유저공간 · Ring 3")
d.zone(688, ZY, 256, 356, "커널 · 하드웨어")

# ── 노드 좌표 (y_top=156..248, y_bot=364..444) ──────────────────────────────
N_NTP = (28, 156, 156, 92)       # x=28..184, cy=202
N_CHR = (292, 156, 276, 92)      # x=292..568, cy=202 (ACC focal)
N_TD = (292, 364, 132, 80)       # x=292..424, cx=358, cy=404
N_HW = (436, 364, 132, 80)       # x=436..568, cx=502, cy=404
N_SYS = (704, 156, 224, 92)      # x=704..928, cy=202
N_RTC = (704, 364, 224, 80)      # x=704..928, cy=404

# ── 화살표 (박스보다 먼저 그림, 직각만 사용, 교차 0건) ──────────────────────
# 1: NTP 서버 -> chronyd (x=184 -> 290, y=202, gap=106px)
d.arrow([(184, 202), (290, 202)], INFO, "info", 1.6)
d.t(236, 188, "1 UDP :123", 12, INFO, MONO, "middle", 700)
d.t(236, 222, "T1~T4 응답", 13, MUTED, KR, "middle")

# 2: chronyd -> 커널 시스템 시계 (x=568 -> 702, y=202, gap=134px)
d.arrow([(568, 202), (702, 202)], ACC, "acc", 1.7)
d.t(636, 188, "2 adjtimex", 12, ACC, MONO, "middle", 700)
d.t(636, 222, "slew · step", 12, MUTED, MONO, "middle")

# 3: 커널 시스템 시계 -> 하드웨어 RTC (x=780, y=248 -> 362)
d.arrow([(780, 248), (780, 362)], OK, "ok", 1.6)
d.t(768, 298, "3 11분 모드", 13, OK, KR, "end", 600)
d.t(768, 318, "rtcsync", 12, MUTED, MONO, "end")

# 4: 하드웨어 RTC -> 커널 시스템 시계 (x=852, y=364 -> 250, dashed)
d.arrow([(852, 364), (852, 250)], WARN, "warn", 1.4, dash="4 3")
d.t(864, 298, "4 부팅 읽기", 13, WARN, KR, "start", 600)
d.t(864, 318, "초기 시각", 13, MUTED, KR, "start")

# 5: timedatectl -> chronyd (x=358, y=364 -> 250, dashed)
d.arrow([(358, 364), (358, 250)], INFO, "info", 1.4, dash="4 3")
d.t(370, 298, "5 set-ntp", 12, INFO, MONO, "start", 700)
d.t(370, 318, "ntp-units.d", 12, MUTED, MONO, "start")

# 6: hwclock -> 하드웨어 RTC (x=568 -> 702, y=404, dashed)
d.arrow([(568, 404), (702, 404)], WARN, "warn", 1.4, dash="4 3")
d.t(636, 390, "6 직접 접근", 13, WARN, KR, "middle", 600)
d.t(636, 424, "--systohc", 12, MUTED, MONO, "middle")

# ── 노드 상자 ───────────────────────────────────────────────────────────────
# NTP 서버
x, y, w, h = N_NTP
d.tone(x, y, w, h, INFO, r=6, op="12", sw=1.2)
d.t(x + w // 2, y + 26, "시작: NTP 서버", 13, INK, KR, "middle", 600)
d.t(x + w // 2, y + 50, "Stratum 1~2", 12, INFO, MONO, "middle", 600)
d.t(x + w // 2, y + 72, "상위 기준 시각", 13, MUTED, KR, "middle")

# chronyd (FOCAL 1곳)
x, y, w, h = N_CHR
d.tone(x, y, w, h, ACC, r=6, op="1C", sw=1.5)
d.t(x + w // 2, y + 26, "chronyd 데몬", 14, ACC, KR, "middle", 700)
d.t(x + w // 2, y + 50, "-12us · drift", 12, INK, MONO, "middle", 600)
d.t(x + w // 2, y + 72, "chronyc 조회", 13, MUTED, KR, "middle")

# timedatectl
x, y, w, h = N_TD
d.tone(x, y, w, h, INFO, r=6, op="12", sw=1.1)
d.t(x + w // 2, y + 30, "timedatectl", 12, INK, MONO, "middle", 600)
d.t(x + w // 2, y + 56, "시간대 · NTP", 13, MUTED, KR, "middle")

# hwclock
x, y, w, h = N_HW
d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.1)
d.t(x + w // 2, y + 30, "hwclock", 12, INK, MONO, "middle", 600)
d.t(x + w // 2, y + 56, "RTC 수동 제어", 13, MUTED, KR, "middle")

# 커널 시스템 시계
x, y, w, h = N_SYS
d.tone(x, y, w, h, OK, r=6, op="14", sw=1.3)
d.t(x + w // 2, y + 26, "커널 시스템 시계", 13.5, INK, KR, "middle", 600)
d.t(x + w // 2, y + 50, "CLOCK_REALTIME", 12, OK, MONO, "middle", 600)
d.t(x + w // 2, y + 72, "UTC · 앱 기준", 13, MUTED, KR, "middle")

# 하드웨어 RTC
x, y, w, h = N_RTC
d.tone(x, y, w, h, WARN, r=6, op="12", sw=1.2)
d.t(x + w // 2, y + 28, "하드웨어 RTC", 13.5, INK, KR, "middle", 600)
d.t(x + w // 2, y + 54, "배터리 · /dev/rtc0", 13, MUTED, KR, "middle")

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("NTP · 제어 도구", INFO),
        ("chronyd 보정 (초점)", ACC),
        ("커널 동기화 · 11분 모드", OK),
        ("RTC 경로 · 수동 주의", WARN),
    ],
)

out = ASSETS / "06-03.clock-hierarchy-and-sync.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")

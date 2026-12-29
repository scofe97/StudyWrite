#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 물리 디스크(/dev/sdb~sde) → PV → VG(vg1, PE 4MiB) → LV(lv1 XFS / lv2 ext4) → 마운트(/data1, /data2) 3개 계층 구획과 좌측 상승 번호 화살표(확장 A1~A4) 대 우측 하강 번호 화살표(ext4 축소 B1~B4, XFS 축소 불가)를 대조하는 아키텍처 도식. focal 은 VG vg1(PE 4MiB) 1곳.
"""LVM 계층 구획과 온라인 확장(아래→위) 대 ext4 오프라인 축소(위→아래) 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class LvmArch13(D):
    """한글 13px 가독성과 내부 존 헤더 규약을 지키는 Architecture 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def zone_in(self, x, y, w, h, label, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = _has_kr(label)
        self.t(x + 16, y + 22, label, 13 if kr else 12, c, KR if kr else MONO, "start", 600)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK if c == INFO else c
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

    def step_box(self, x, y, w, h, code, label, c):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        self.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
        self.o.append(
            f'<rect x="{x + 8}" y="{y + (h - 22) // 2}" width="28" height="22" rx="9" '
            f'fill="{c}28" stroke="{c}" stroke-width="1"/>'
        )
        self.t(x + 22, y + h // 2 + 4, code, 11, c, MONO, "middle", 700)
        lf = KR if _has_kr(label) else MONO
        self.t(x + 46, y + h // 2 + 5, label, 13 if lf == KR else 12, INK, lf, "start", 500)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 632
assert W <= 1000 and W % 4 == 0 and H % 4 == 0

d = LvmArch13(
    W,
    H,
    "ARCHITECTURE · 03-01 §3",
    "LVM 계층과 확장·축소 방향 대조",
    "물리 디스크(/dev/sdb~sde), PV, VG(vg1, PE 4MiB), LV(lv1 XFS, lv2 ext4), 마운트(/data1, /data2) 계층과 좌측 온라인 확장(아래→위 A1~A4), 우측 ext4 오프라인 축소(위→아래 B1~B4) 및 XFS 축소 금지를 대조하는 아키텍처 도식.",
    lead="시작: 디스크 증설 확장(A1~A4)은 아래층부터 올리고, ext4 축소(B1~B4)는 위층부터 내립니다",
)

# ── 1. 중앙 3개 계층 구획 (z-order: zones → arrows → nodes) ────────────────
CX, CW = 228, 504  # x = 228..732

# Zone 1: 마운트·FS (y = 104..204)
d.zone_in(CX, 104, CW, 100, "마운트·FS")
# Zone 2: LVM 계층 (y = 220..464)
d.zone_in(CX, 220, CW, 244, "LVM 계층")
# Zone 3: 물리 디스크 (y = 480..564)
d.zone_in(CX, 480, CW, 84, "물리 디스크")

# 좌측·우측 트랙 헤더
LX, LW = 16, 188   # x = 16..204, cx = 110
RX, RW = 756, 188  # x = 756..944, cx = 850
LCX = LX + LW // 2
RCX = RX + RW // 2

d.t(LCX, 120, "A 확장 (아래→위)", 13, OK, KR, "middle", 700)
d.t(RCX, 120, "B 축소 (위→아래)", 13, WARN, KR, "middle", 700)

# ── 2. 직각 화살표 (nodes 보다 먼저 그려 z-order 확보) ────────────────────
# Disk (y=512) → PV (y=448): x=408 (zone label x=244..312 와 96px 여유), x=652
d.arrow([(408, 512), (408, 450)], INFO, m="info", sw=1.4)
d.arrow([(652, 512), (652, 450)], OK, m="ok", sw=1.4)

# PV (y=404) → VG (y=376)
d.arrow([(408, 404), (408, 378)], INFO, m="info", sw=1.4)
d.arrow([(652, 404), (652, 378)], OK, m="ok", sw=1.4)

# VG (y=328) → LV (y=300)
d.arrow([(358, 328), (358, 302)], INFO, m="info", sw=1.4)
d.arrow([(602, 328), (602, 302)], INFO, m="info", sw=1.4)

# LV (y=252) → Mount (y=192)
d.arrow([(358, 252), (358, 194)], INFO, m="info", sw=1.4)
d.arrow([(602, 252), (602, 194)], INFO, m="info", sw=1.4)

# 좌측 트랙 A (확장, 상승 ↑): A1(404) → A2(328) → A3(252) → A4(140)
d.arrow([(LCX, 404), (LCX, 378)], OK, m="ok", sw=1.6)
d.arrow([(LCX, 328), (LCX, 302)], OK, m="ok", sw=1.6)
d.arrow([(LCX, 252), (LCX, 190)], OK, m="ok", sw=1.6)

# 우측 트랙 B (ext4 축소, 하강 ↓): B1 → B2 → B3 → B4
d.arrow([(RCX, 184), (RCX, 210)], WARN, m="warn", sw=1.6)
d.arrow([(RCX, 256), (RCX, 282)], WARN, m="warn", sw=1.6)
d.arrow([(RCX, 328), (RCX, 354)], WARN, m="warn", sw=1.6)

# ── 3. 중앙 계층 노드 ──────────────────────────────────────────────────────
# Zone 1: Mount / FS (y=136..192, h=56)
d.node(248, 136, 220, 56, "/data1 · XFS", "xfs_growfs", c=INFO)
d.node(492, 136, 220, 56, "/data2 · ext4", "resize2fs", c=INFO)

# Zone 2: LV (y=252..300, h=48)
d.node(248, 252, 220, 48, "/dev/vg1/lv1", "50%VG", c=INFO)
d.node(492, 252, 220, 48, "/dev/vg1/lv2", "100%FREE", c=INFO)

# Zone 2: VG — FOCAL (y=328..376, h=48)
d.node(248, 328, 464, 48, "VG · vg1", "PE 4MiB", c=ACC, focal=True)

# Zone 2: PV (y=404..448, h=44)
d.node(248, 404, 320, 44, "PV · sdb~sdd", c=INFO)
d.node(592, 404, 120, 44, "PV · +sde", c=OK)

# Zone 3: Physical Disks (y=512..552, h=40)
d.node(248, 512, 320, 40, "/dev/sdb~sdd", c=INFO)
d.node(592, 512, 120, 40, "/dev/sde", c=OK)

# ── 4. 좌측 트랙 A (확장 A1~A4) ────────────────────────────────────────────
d.step_box(LX, 404, LW, 44, "A1", "pvcreate", OK)
d.step_box(LX, 328, LW, 48, "A2", "vgextend", OK)
d.step_box(LX, 252, LW, 48, "A3", "lvextend", OK)
d.step_box(LX, 140, LW, 48, "A4", "FS 확장 (-r)", OK)

# ── 5. 우측 트랙 B (ext4 축소 B1~B4 + XFS 금지) ─────────────────────────────
d.step_box(RX, 140, RW, 44, "B1", "umount", WARN)
d.step_box(RX, 212, RW, 44, "B2", "e2fsck -f", WARN)
d.step_box(RX, 284, RW, 44, "B3", "FS 축소", WARN)
d.step_box(RX, 356, RW, 44, "B4", "lvreduce", WARN)

# XFS 축소 금지 카드 (우측 하단, B4 아래 28px 여백)
d.node(RX, 428, RW, 56, "XFS 축소 불가", "백업 후 재생성", c=BAD)

# ── 6. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 584
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("온라인 확장 (A1~A4)", OK),
        ("ext4 축소 (B1~B4)", WARN),
        ("XFS 축소 금지", BAD),
        ("VG 풀 허브 (강조)", ACC),
        ("기본 계층", INFO),
    ],
)

out = d.save("03-01.lvm-layers-grow-shrink.svg")
print("saved:", out)

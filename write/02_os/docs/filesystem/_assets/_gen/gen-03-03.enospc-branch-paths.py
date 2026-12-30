#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 비디스크 시스템 콜(inotify·shmget·clone → 관문 1)과 파일 I/O 시스템 콜(open·mkdir·write → 관문 2~6) 두 갈래 진입으로 분리하고, 모든 마름모 극성을 '예=거부 / 아니오=통과'로 통일해 비디스크 한도(watches≥8192 RAM 1%·shmmni=4096·userns) → 디스크 쿼터(일반 EDQUOT 대 XFS proj ENOSPC) → inode 고갈(IFree=0·IUse%=100%·Use%=40%) → 단일 focal ext4 예약 구간(<5%+resv_clusters 비특권 거부·<resv_clusters root 거부) → 스토리지 풀·메타 청크(thin Data%=100%·Btrfs 메타) → 데이터 블록(Use%=100%·열린 FD·마운트 가림)의 여섯 갈림길을 그린 흐름도.
"""ENOSPC 반환 여섯 갈래 커널 경로 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Flow13(D):
    """한글 13px 가독성과 Flowchart 도형 규약(Oval·Diamond)을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def oval(self, x, y, w, h, title, sub=None, c=INFO, tinted=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{PAPER}"/>')
        if tinted:
            self.tone(x, y, w, h, c, r=20, op="14", sw=1.2)
            tc = c
        else:
            self.box(x, y, w, h, PAPER2, c, 1.1, r=20)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, 13, tc, tf, "middle", 700)
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13, tc, tf, "middle", 700)

    def diamond(self, cx, cy, hw, hh, line1, line2=None, c=INFO, focal=False):
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        if focal:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
            self.o.append(f'<polygon points="{pts}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.6"/>')
            tc = ACC
        else:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.1"/>')
            tc = INK
        tf1 = KR if _has_kr(line1) else MONO
        if line2:
            tf2 = KR if _has_kr(line2) else MONO
            self.t(cx, cy - 3, line1, 13, tc, tf1, "middle", 700)
            self.t(cx, cy + 15, line2, 13 if tf2 == KR else 11, INK if focal else MUTED, tf2, "middle", 500)
        else:
            self.t(cx, cy + 5, line1, 13, tc, tf1, "middle", 700)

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
W, H = 960, 1064
assert W % 4 == 0 and H % 4 == 0

d = Flow13(
    W,
    H,
    "FLOWCHART · 03-03 §1",
    "ENOSPC 반환 여섯 갈래 커널 경로",
    "비디스크 시스템 콜(inotify·shmget·clone)은 관문 1만 거치고, 파일 I/O 시스템 콜(open·mkdir·write)은 관문 2~6을 순서대로 거칩니다. 모든 마름모는 예(우측 거부), 아니오(하단 통과)로 극성이 통일되며 관문 4 ext4 예약 구간은 비특권(<5%+resv_clusters)과 root(<resv_clusters) 경계를 구분합니다.",
    lead="시작: 비디스크(상단)·파일 I/O(하단) 두 진입 경로 — 예는 거부, 아니오는 통과",
)

# ── 1. 대칭 좌표 상수 (모두 4의 배수) ──────────────────────────────────────
CX = 216
HW = 200
HH = 36
OUT_X = 580
OUT_W = 360
OUT_H = 52
ARR_MID = (CX + HW + OUT_X) // 2  # (416 + 580) // 2 = 498

# Track 1 (비디스크): D1 at y=216
D1_Y = 216
# Track 2 (파일 I/O): D2~D6 with uniform stride 104
T2_ROWS = [476, 580, 684, 788, 892]
ALL_ROWS = [D1_Y] + T2_ROWS

# ── 2. 트랙 구획 라벨 및 구분선 ────────────────────────────────────────────
d.t(24, 108, "비디스크 · inotify · shmget · clone", 13, INFO, KR, "start", 700)
d.line(20, 336, W - 20, 336, RULE, 0.9, dash="6 4")
d.t(24, 360, "파일 I/O · open · mkdir · write", 13, INFO, KR, "start", 700)

# ── 3. 직각 화살표 (도형보다 먼저 그려 z-order 확보) ────────────────────────
# Track 1 arrows
d.arrow([(CX, 152), (CX, D1_Y - HH - 2)], INFO, m="info", sw=1.5)
d.t(CX + 14, 172, "1 진입", 13, INFO, KR, "start", 600)

d.arrow([(CX, D1_Y + HH), (CX, 282)], OK, m="ok", sw=1.5)
d.t(CX + 14, 272, "아니오 · 확보", 13, OK, KR, "start", 600)

# Track 2 entry arrow (Start2 y=372..408 -> D2 top=440)
d.arrow([(CX, 408), (CX, T2_ROWS[0] - HH - 2)], INFO, m="info", sw=1.5)
d.t(CX + 14, 428, "2 진입", 13, INFO, KR, "start", 600)

# Track 2 spine downward arrows between diamonds (gap=32px)
T2_DOWN = [
    ("3 아니오 · open·mkdir", INFO),
    ("4 아니오 · 블록 할당", INFO),
    ("5 아니오 · ≥5%+resv · root(≥resv)", ACC),
    ("6 아니오 · 풀 확보", INFO),
]
for idx, (lab, col) in enumerate(T2_DOWN):
    y1 = T2_ROWS[idx] + HH
    y2 = T2_ROWS[idx + 1] - HH - 2
    mk = "acc" if col == ACC else "info"
    d.arrow([(CX, y1), (CX, y2)], col, m=mk, sw=1.5)
    d.t(CX + 14, (y1 + y2) // 2 + 5, lab, 13, col, KR, "start", 600)

# D6 (bot=928) -> End OK2 Oval (y=960..996)
d.arrow([(CX, T2_ROWS[-1] + HH), (CX, 958)], OK, m="ok", sw=1.6)
d.t(CX + 14, 948, "7 아니오 · 블록 확보", 13, OK, KR, "start", 600)

# Rightward rejection arrows from each diamond vertex (x=416 -> 578)
RIGHT_BRANCHES = [
    ("1a 예", BAD, "bad"),
    ("2a 예", WARN, "warn"),
    ("3a 예", BAD, "bad"),
    ("4a 예", BAD, "bad"),
    ("5a 예", BAD, "bad"),
    ("6a 예", BAD, "bad"),
]
for ry, (lab, col, mk) in zip(ALL_ROWS, RIGHT_BRANCHES):
    d.arrow([(CX + HW, ry), (OUT_X - 2, ry)], col, m=mk, sw=1.5)
    d.t(ARR_MID, ry - 10, lab, 13, col, KR, "middle", 600)

# ── 4. 도형 배치 (Oval · Diamond) ──────────────────────────────────────────
# Start & OK Ovals for Track 1
d.oval(24, 116, 384, 36, "시작: inotify · shmget · clone", c=INFO)
d.oval(72, 284, 288, 36, "비디스크 자원 확보 완료", c=OK, tinted=True)

# Start & OK Ovals for Track 2
d.oval(24, 372, 384, 36, "시작: open · mkdir · write", c=INFO)
d.oval(44, 960, 344, 36, "정상 할당 · 쓰기 완료", c=OK, tinted=True)

# 6 Decision Diamonds (all polarity unified: 예=우측 거부, 아니오=하단 통과)
DIAMONDS = [
    ("1. 비디스크 한도 초과?", "watches≥8192(RAM 1%)·userns", INFO, False),
    ("2. 디스크 쿼터 초과?", "user·group·XFS proj", WARN, False),
    ("3. inode 고갈?", "IFree=0 · IUse%=100%", INFO, False),
    ("4. ext4 예약 구간 거부?", "<5%+resv · root<resv", ACC, True),
    ("5. 풀 · 청크 고갈?", "thin Data%=100% · Btrfs", INFO, False),
    ("6. 데이터 블록 고갈?", "Use%=100% · Avail=0", INFO, False),
]
for ry, (l1, l2, col, is_focal) in zip(ALL_ROWS, DIAMONDS):
    d.diamond(CX, ry, HW, HH, l1, l2, c=col, focal=is_focal)

# 6 Right-side Terminal Ovals (rx=20)
OUTCOMES = [
    ("비디스크 -ENOSPC(28)", "inotify·shmmni=4096·userns", BAD),
    ("-EDQUOT(122) · XFS 예외", "일반 EDQUOT · XFS ENOSPC", WARN),
    ("inode 고갈 -ENOSPC(28)", "IFree=0 · Use%=40%(여유60%)", BAD),
    ("예약 거부 -ENOSPC(28)", "uid=1000:5%+resv · root:resv_clusters", BAD),
    ("스토리지 풀 -ENOSPC(28)", "thin Data%=100% · Btrfs 메타", BAD),
    ("블록 고갈 -ENOSPC(28)", "열린 FD(NLINK=0)·마운트 가림", BAD),
]
for ry, (t1, t2, col) in zip(ALL_ROWS, OUTCOMES):
    d.oval(OUT_X, ry - OUT_H // 2, OUT_W, OUT_H, t1, t2, c=col, tinted=True)

# ── 5. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 1016
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("정상 판정", INFO),
        ("쿼터 분기", WARN),
        ("예약 구간 (강조)", ACC),
        ("할당 완료", OK),
        ("거부 (-ENOSPC)", BAD),
    ],
)

out = d.save("03-03.enospc-branch-paths.svg")
print("saved:", out)

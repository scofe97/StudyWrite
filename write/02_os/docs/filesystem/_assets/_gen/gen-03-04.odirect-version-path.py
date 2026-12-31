#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — O_DIRECT(fio --direct=1) 요청이 OpenZFS 버전 경계(2.2.x 이하: 플래그 무시, 읽기 ARC·쓰기 ARC+TXG), 페이지 정렬(버퍼·오프셋·크기; 2.3 EINVAL 대 2.4 ARC 즉시 축출), direct=disabled·mmap 여부, 쓰기 recordsize 정렬(단일 focal; 읽기는 통과) 관문을 차례로 지나 vdev 직행(zfs_dio), 2.3 일반 ARC, 2.4 ARC(uncached 즉시 축출)로 갈라지는 결정 흐름도.
"""OpenZFS 버전·정렬별 Linux O_DIRECT 처리 경로 흐름도 생성기.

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


class ZfsDirectFlow13(D):
    """한글 13px 가독성과 Flowchart 도형(Oval·Diamond·Merge dot)을 지키는 서브클래스."""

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
        tsz = 13 if tf == KR else 12
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 700)
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 700)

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
        tsz1 = 13 if tf1 == KR else 12
        if line2:
            tf2 = KR if _has_kr(line2) else MONO
            self.t(cx, cy - 3, line1, tsz1, tc, tf1, "middle", 700)
            self.t(cx, cy + 15, line2, 13 if tf2 == KR else 11, INK if focal else MUTED, tf2, "middle", 500)
        else:
            self.t(cx, cy + 5, line1, tsz1, tc, tf1, "middle", 700)

    def merge_dot(self, cx, cy, c=WARN):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{c}"/>')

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


# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
W, H = 940, 784
assert W <= 1000 and W % 4 == 0 and H % 4 == 0

CX = 240
HW = 160
HH = 36
MERGE_X = 504
OUT_X = 560
OUT_W = 340
OUT_H = 52
ARR_MID = (CX + HW + OUT_X) // 2      # (400 + 560) // 2 = 480
LEG_MID = (CX + HW + MERGE_X) // 2    # (400 + 504) // 2 = 452

START_Y = 96    # h=48 -> bot=144
D1_CY = 224     # top=188, bot=260 (v-gap=44, arrow=42)
D2_CY = 340     # top=304, bot=376 (v-gap=44, arrow=42)
D3_CY = 456     # top=420, bot=492 (v-gap=44, arrow=42)
D4_CY = 576     # top=540, bot=612 (v-gap=48, arrow=46)
MERGE_Y = 516   # (456 + 576) // 2 = 516 (4의 배수)
END_Y = 656     # h=52 -> bot=708 (v-gap=44, arrow=42)
LEG_Y = 732     # gap=24 above legend, bottom room = 784 - 756 = 28px >= 16
assert H - (LEG_Y + 24) >= 16

d = ZfsDirectFlow13(
    W,
    H,
    "FLOWCHART · 03-04 §3",
    "OpenZFS 버전·정렬별 O_DIRECT 경로",
    "O_DIRECT 요청이 OpenZFS 버전(2.2.x 이하: 플래그 무시·읽기 ARC·쓰기 ARC+TXG), 페이지 정렬(버퍼·오프셋·크기; 2.3 EINVAL 대 2.4 ARC 즉시 축출), direct=disabled·mmap 여부, 쓰기 recordsize 정렬(강조, 읽기는 통과) 관문을 거쳐 vdev 직행(zfs_dio), 2.3 일반 ARC, 2.4 ARC(uncached 즉시 축출)로 갈라지는 흐름도.",
    lead="시작: O_DIRECT 요청 — 2.3+ 정렬 통과 시 vdev 직행, 2.4 미충족 시 ARC(uncached) 즉시 축출",
)

# ── 1. 직각 화살표 (도형보다 먼저 그림; 최단 42px, 최장 158px → 42*4=168 > 158) ──
# Start -> D1 (144 -> 186, 42px)
d.arrow([(CX, START_Y + 48), (CX, D1_CY - HH - 2)], INFO, m="info", sw=1.5)
d.t(CX + 16, START_Y + 48 + 24, "1 버전 확인", 13, INFO, KR, "start", 600)

# D1 right -> 2.2.x 이하 Oval (400 -> 558, 158px)
d.arrow([(CX + HW, D1_CY), (OUT_X - 2, D1_CY)], BAD, m="bad", sw=1.5)
d.t(ARR_MID, D1_CY - 12, "1a 2.2.x 이하", 13, BAD, KR, "middle", 600)

# D1 down -> D2 (260 -> 302, 42px)
d.arrow([(CX, D1_CY + HH), (CX, D2_CY - HH - 2)], INFO, m="info", sw=1.5)
d.t(CX + 16, D1_CY + HH + 24, "1b 2.3+", 12, INFO, MONO, "start", 700)

# D2 right -> 페이지 미정렬 Oval (400 -> 558, 158px)
d.arrow([(CX + HW, D2_CY), (OUT_X - 2, D2_CY)], BAD, m="bad", sw=1.5)
d.t(ARR_MID, D2_CY - 12, "2a 미정렬", 13, BAD, KR, "middle", 600)

# D2 down -> D3 (376 -> 418, 42px)
d.arrow([(CX, D2_CY + HH), (CX, D3_CY - HH - 2)], INFO, m="info", sw=1.5)
d.t(CX + 16, D2_CY + HH + 24, "2b 정렬", 13, INFO, KR, "start", 600)

# D3 right -> Merge dot (non-arrow orthogonal leg)
d.path(f"M {CX + HW} {D3_CY} L {MERGE_X} {D3_CY} L {MERGE_X} {MERGE_Y - 4}", WARN, sw=1.5)
d.t(LEG_MID, D3_CY - 12, "3a 예", 13, WARN, KR, "middle", 600)

# D3 down -> D4 (492 -> 538, 46px)
d.arrow([(CX, D3_CY + HH), (CX, D4_CY - HH - 2)], ACC, m="acc", sw=1.6)
d.t(CX + 16, D3_CY + HH + 26, "3b 아니오", 13, ACC, KR, "start", 600)

# D4 right -> Merge dot (non-arrow orthogonal leg)
d.path(f"M {CX + HW} {D4_CY} L {MERGE_X} {D4_CY} L {MERGE_X} {MERGE_Y + 4}", WARN, sw=1.5)
d.t(LEG_MID, D4_CY - 12, "4a 미정렬", 13, WARN, KR, "middle", 600)

# Merge dot -> Shared fallback Oval (508 -> 558, 50px)
d.arrow([(MERGE_X + 4, MERGE_Y), (OUT_X - 2, MERGE_Y)], WARN, m="warn", sw=1.5)

# D4 down -> End Oval (612 -> 654, 42px)
d.arrow([(CX, D4_CY + HH), (CX, END_Y - 2)], OK, m="ok", sw=1.6)
d.t(CX + 16, D4_CY + HH + 24, "4b 통과", 13, OK, KR, "start", 600)

# ── 2. 도형 배치 ─────────────────────────────────────────────────────────────
d.oval(CX - 140, START_Y, 280, 48, "시작: O_DIRECT", "fio --direct=1", c=INFO)

d.diamond(CX, D1_CY, HW, HH, "OpenZFS 2.3+?", "버전 경계", c=INFO)
d.diamond(CX, D2_CY, HW, HH, "페이지 정렬?", "버퍼·오프셋·크기", c=INFO)
d.diamond(CX, D3_CY, HW, HH, "disabled·mmap?", "속성·매핑 제외", c=INFO)
d.diamond(CX, D4_CY, HW, HH, "쓰기 블록 정렬?", "recordsize·읽기 통과", c=ACC, focal=True)

d.merge_dot(MERGE_X, MERGE_Y, c=WARN)

d.oval(OUT_X, D1_CY - OUT_H // 2, OUT_W, OUT_H, "읽기 ARC (무시)", "쓰기는 ARC+TXG", c=BAD, tinted=True)
d.oval(OUT_X, D2_CY - OUT_H // 2, OUT_W, OUT_H, "2.3: EINVAL 오류", "2.4: ARC 즉시축출", c=BAD, tinted=True)
d.oval(OUT_X, MERGE_Y - OUT_H // 2, OUT_W, OUT_H, "2.3: 일반 ARC", "2.4: ARC 즉시축출", c=WARN, tinted=True)

d.oval(CX - 148, END_Y, 296, 52, "vdev 직행", "ARC 우회 · zfs_dio", c=OK, tinted=True)

# ── 3. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("요청·판별", INFO),
        ("무시·EINVAL", BAD),
        ("쓰기 정렬 (강조)", ACC),
        ("ARC fallback", WARN),
        ("vdev 직행", OK),
    ],
)

out = d.save("03-04.odirect-version-path.svg")
print("saved:", out)

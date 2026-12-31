#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 논리 계층(LVM linear 기본 · LVM striped -i 4 -I 64K · OpenZFS 다중 vdev [focal]), 볼륨·풀 배치 규칙, 하부 4개 블록 장치(2 TiB × 4) 세 실행 계층 구획을 수직 비교해 LVM linear의 미사용 장치(회색)·예시 집중 배치, LVM striped와 OpenZFS 다중 vdev 풀의 무이중화 1볼륨 장애 시 전체 손실 경계를 대칭으로 그린 아키텍처 도식.
"""LVM linear·striped 와 OpenZFS 다중 vdev 분산 풀 비교 아키텍처 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class ZfsCompareArch13(D):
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
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

    def disk_group(self, x, y, w, h, disks, footer, fc):
        """2 TiB × 4 블록 장치 그룹 카드 (내부 4개 디스크 칩 + 하단 상태 줄)."""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        self.tone(x, y, w, h, fc, r=6, op="10", sw=1.1)
        dw, dh, gap = 56, 48, 8
        total_w = 4 * dw + 3 * gap  # 224 + 24 = 248
        dx0 = x + (w - total_w) // 2
        dy = y + 12
        for i, (name, val, col, dashed) in enumerate(disks):
            dx = dx0 + i * (dw + gap)
            ds = ' stroke-dasharray="3 2"' if dashed else ""
            op = "24" if not dashed else "0A"
            self.o.append(
                f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="5" '
                f'fill="{col}{op}" stroke="{col}" stroke-width="1.1"{ds}/>'
            )
            self.t(dx + dw // 2, dy + 19, name, 11, col, MONO, "middle", 700)
            vf = KR if _has_kr(val) else MONO
            self.t(dx + dw // 2, dy + 38, val, 13 if vf == KR else 11, INK if not dashed else MUTED, vf, "middle", 600)
        self.t(x + w // 2, y + h - 14, footer, 13, fc, KR, "middle", 700)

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
W, H = 960, 588
assert W <= 1000 and W % 4 == 0 and H % 4 == 0

d = ZfsCompareArch13(
    W,
    H,
    "ARCHITECTURE · 03-04 §4",
    "LVM 배치와 OpenZFS 다중 vdev 비교",
    "동일 2 TiB × 4 블록 장치 위에서 LVM linear(기본 순차 채움 예시, D3·D4 미사용 회색, 1볼륨 집중 병목), LVM striped(-i 4 -I 64K 고정 순환, 1개 장애 시 LV 손실), OpenZFS 다중 vdev 분산 풀(강조, vdev 4개 동적 분산과 체크섬 탐지, 1개 장애 시 풀 손실) 세 구성을 3개 실행 계층으로 대칭 비교한 아키텍처 도식.",
    lead="동일 2 TiB × 4 장치 위에서 블록 분산 방식과 무이중화 장애 반경을 비교합니다",
)

# ── 1. 3개 실행 계층 구획 (z-order: zones -> arrows -> nodes) ────────────────
ZX, ZW = 16, 928  # x = 16..944
d.zone_in(ZX, 96, ZW, 108, "논리 계층 · 파일시스템")       # y = 96..204
d.zone_in(ZX, 224, ZW, 108, "볼륨 · 풀 배치 규칙")         # y = 224..332
d.zone_in(ZX, 352, ZW, 152, "블록 장치 (2 TiB×4)")       # y = 352..504

# 3열 균등 배치 (col_w=272, gap=36 -> 36 + 272 + 36 + 272 + 36 + 272 = 924)
COL_X = [36, 344, 652]
COL_W = 272
COL_CX = [x + COL_W // 2 for x in COL_X]  # [172, 480, 788]

Y1 = 132   # h=56 -> bot=188
Y2 = 260   # h=56 -> bot=316 (gap 72px)
Y3 = 388   # h=96 -> bot=484 (gap 72px)

# ── 2. 직각 화살표 (모두 70px 동일) ─────────────────────────────────────────
for cx, col, mk in [
    (COL_CX[0], WARN, "warn"),
    (COL_CX[1], INFO, "info"),
    (COL_CX[2], OK, "ok"),
]:
    d.arrow([(cx, Y1 + 56), (cx, Y2 - 2)], col, m=mk, sw=1.5)
    d.arrow([(cx, Y2 + 56), (cx, Y3 - 2)], col, m=mk, sw=1.5)

# ── 3. 계층별 노드 배치 ─────────────────────────────────────────────────────
# Zone 1: 논리 계층
d.node(COL_X[0], Y1, COL_W, 56, "LVM linear (기본)", "순차 채움 (예시)", c=WARN)
d.node(COL_X[1], Y1, COL_W, 56, "LVM striped", "-i 4 -I 64K", c=INFO)
d.node(COL_X[2], Y1, COL_W, 56, "OpenZFS 다중 vdev", "vdev 4개·체크섬", c=ACC, focal=True)

# Zone 2: 배치 규칙
d.node(COL_X[0], Y2, COL_W, 56, "1번 볼륨 우선", "할당기·초기 병목", c=WARN)
d.node(COL_X[1], Y2, COL_W, 56, "고정 64K 순환", "증설·재배치 제약", c=INFO)
d.node(COL_X[2], Y2, COL_W, 56, "동적 분산·증설", "파일 치유 불가", c=OK)

# Zone 3: 2 TiB × 4 물리 블록 장치 (linear D3·D4 회색 미사용, striped·ZFS 대칭 장애 경고)
d.disk_group(
    COL_X[0], Y3, COL_W, 96,
    [("D1", "100%", WARN, False), ("D2", "60%", WARN, False), ("D3", "미사용", MUTED, True), ("D4", "미사용", MUTED, True)],
    "1볼륨 집중 (예시)", WARN,
)
d.disk_group(
    COL_X[1], Y3, COL_W, 96,
    [("D1", "S1", INFO, False), ("D2", "S2", INFO, False), ("D3", "S3", INFO, False), ("D4", "장애", BAD, False)],
    "1개 장애 → LV 손실", BAD,
)
d.disk_group(
    COL_X[2], Y3, COL_W, 96,
    [("D1", "B1", OK, False), ("D2", "B2", OK, False), ("D3", "B3", OK, False), ("D4", "장애", BAD, False)],
    "1개 장애 → 풀 손실", BAD,
)

# ── 4. 범례 (하단 여유 28px >= 16px) ───────────────────────────────────────
LEG_Y = 536
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("순차 병목", WARN),
        ("고정 스트라이프", INFO),
        ("OpenZFS (강조)", ACC),
        ("동적 병렬 분산", OK),
        ("무이중화 손실", BAD),
    ],
)

out = d.save("03-04.zfs-stripe-vs-lvm.svg")
print("saved:", out)

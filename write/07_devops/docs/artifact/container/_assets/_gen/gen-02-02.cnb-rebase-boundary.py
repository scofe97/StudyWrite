# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
# 02-02.cnb-rebase-boundary — CNB 최종 앱 이미지 4층 스택과 pack rebase 실제 패치 경계
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 이상(kr-ratio >= 1.3%) 보장을 위한 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 40


W, H = 960, 548
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "CONTAINER · 02-02 LAYER STACK",
    "CNB 최종 이미지 4층 스택과 pack rebase 패치 경계",
    "CNB 앱 이미지의 앱 코드, 앱 의존성 JAR, 빌드팩 JRE 계층, 바닥 Run Image 4층 구조와 취약점 유형별 교체 수단 경계",
    lead="pack rebase --publish 는 바닥 OS Run Image(L1)만 교체하며 L2~L4 계층은 재빌드 대상",
)

# Left vertical axis (no transform rotate — horizontal labels + vertical line)
AXIS_X = 56
d.t(AXIS_X, 120, "변경 빈도 ↑", 13, MUTED, KR, "middle", 600)
d.arrow([(AXIS_X, 424), (AXIS_X, 136)], MUTED, "ar", 1.2)
d.t(AXIS_X, 452, "OS 기반 ↓", 13, MUTED, KR, "middle", 600)

# Stack geometry (4 bands, uniform height 76px)
SX, SW, LH = 112, 520, 76
Y_L4 = 104
Y_L3 = 188
Y_L2 = 272
Y_BND = 368  # ABI rebase boundary corridor between L2 (ends 348) and L1 (starts 388)
Y_L1 = 388

LAYERS = [
    ("L4", Y_L4, "앱 클래스 · 리소스", "BOOT-INF/classes · application.yml", INFO, False),
    ("L3", Y_L3, "앱 의존성 JAR", "BOOT-INF/lib (log4j-core · Tomcat)", BAD, False),
    ("L2", Y_L2, "Paketo 빌드팩 계층", "Liberica JRE · MemCalc · SBOM 메타", WARN, False),
    ("L1", Y_L1, "바닥 OS Run Image", "Ubuntu · glibc · openssl", ACC, True),
]

for idx_tag, y, name, sub, tone, is_focal in LAYERS:
    d.tone(SX, y, SW, LH, tone, 6, "18" if is_focal else "10", 1.6 if is_focal else 1.1)
    # Left index tag box
    d.box(SX + 12, y + 20, 44, 36, PAPER, tone, 1.0, 4)
    d.t(SX + 34, y + 43, idx_tag, 12, tone, MONO, "middle", 600)
    # Layer name
    d.t(SX + 72, y + 32, name, 15, INK, KR, "start", 600)
    # Sublabel (actual artifacts)
    sub_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(SX + 72, y + 56, sub, 13 if sub_kr else 12, INK if is_focal else MUTED, KR if sub_kr else MONO, "start")

# Explicit ABI rebase boundary line split around text (zero text-line overlap)
BND_TEXT = "ABI 경계 · pack rebase 교체선"
d.line(SX, Y_BND, SX + 132, Y_BND, ACC, 1.4, "6 4")
d.t(SX + SW // 2, Y_BND + 5, BND_TEXT, 13, ACC, KR, "middle", 600)
d.line(SX + 388, Y_BND, SX + SW, Y_BND, ACC, 1.4, "6 4")

# Right patch-scope cards (1:1 per layer L4..L1, orthogonal arrows)
BX = SX + SW + 4      # 636
CX = 676
CW = 268

RIGHT_CARDS = [
    (Y_L4, "앱 코드 변경 · 버그", "rebase 불가 · 소스 재빌드", INFO, "info", False),
    (Y_L3, "앱 라이브러리 CVE", "rebase 불가 · 의존성 재빌드", BAD, "bad", False),
    (Y_L2, "JRE · 빌드팩 CVE", "rebase 불가 · 빌더 재실행", WARN, "warn", False),
    (Y_L1, "OS · glibc · openssl CVE", "pack rebase (재빌드 없음)", ACC, "acc", True),
]

for y, title, sub, tone, mk, is_focal in RIGHT_CARDS:
    mid = y + LH // 2
    d.arrow([(BX, mid), (CX - 2, mid)], tone, mk, 1.5 if is_focal else 1.3)
    d.tone(CX, y, CW, LH, tone, 6, "18" if is_focal else "12", 1.6 if is_focal else 1.2)
    d.t(CX + 16, y + 28, title, 13, tone, KR, "start", 600)
    d.t(CX + 16, y + 54, sub, 13, INK if is_focal else MUTED, KR, "start", 600 if is_focal else 400)

LEG_Y = 496
d.legend(
    LEG_Y,
    [
        ("앱 코드 재빌드 (L4)", INFO),
        ("의존성 재빌드 (L3)", BAD),
        ("빌더 재실행 (L2)", WARN),
        ("rebase 교체 (L1)", ACC),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "02-02.cnb-rebase-boundary.svg")
d.save(out_path)
print("ok gen-02-02.cnb-rebase-boundary")

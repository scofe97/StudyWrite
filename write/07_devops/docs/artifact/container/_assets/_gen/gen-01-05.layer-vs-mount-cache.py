# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
# 01-05.layer-vs-mount-cache — 빌더 내부 캐시 2종과 외부 백엔드 3종의 저장·중간층·원격 내보내기·최종 이미지 경계 행렬
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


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
            x += int(lw) + 48


LEFT_PAD = 16
RIGHT_PAD = 16
COMP_W = 196
GAP_CR = 12
COL_W = 168
COL_GAP = 16
HEADER_Y = 96
HEADER_H = 52
BAND_H = 24
ROW_H = 48
ROW_STRIDE = 56

COLS = [
    ("저장 위치", "보관 장소"),
    ("중간 스테이지", "builder 층"),
    ("원격 내보내기", "--cache-to"),
    ("최종 이미지", "런타임 포함"),
]

# 두 묶음으로 축 분리: (그룹 제목, 행 목록[(이름, 힌트, 셀 4개)])
GROUPS = [
    (
        "빌더 내부 캐시 (쌓는 대상 2종)",
        [
            (
                "레이어 캐시",
                "COPY · RUN",
                [
                    ("빌더 로컬", None, INFO, False),
                    ("보관", None, OK, False),
                    ("가능", None, OK, False),
                    ("최종만 포함", None, INFO, False),
                ],
            ),
            (
                "캐시 마운트",
                "--mount=type=cache",
                [
                    ("빌더 로컬", None, INFO, False),
                    ("빌더에 잔류", None, OK, False),
                    ("미지원", "로컬 전용", ACC, True),
                    ("미포함", None, OK, False),
                ],
            ),
        ],
    ),
    (
        "외부 내보내기 백엔드 (대표 공유 경로 3종)",
        [
            (
                "inline",
                "type=inline",
                [
                    ("이미지 내부", None, INFO, False),
                    ("불가(min)", None, BAD, False),
                    ("이미지 동반", None, WARN, False),
                    ("메타만 포함", None, WARN, False),
                ],
            ),
            (
                "registry max",
                "type=registry",
                [
                    ("별도 태그", None, INFO, False),
                    ("전부 보관", None, OK, False),
                    ("지원(max)", None, OK, False),
                    ("미포함", None, OK, False),
                ],
            ),
            (
                "local",
                "type=local",
                [
                    ("로컬 폴더", None, INFO, False),
                    ("지원(max)", None, OK, False),
                    ("폴더 출력", None, WARN, False),
                    ("미포함", None, OK, False),
                ],
            ),
        ],
    ),
]

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD  # 960

# 그룹별 y 좌표 계산 (4의 배수 정렬)
cur_y = HEADER_Y + HEADER_H + 12  # 160
LAYOUT = []
for g_idx, (g_title, g_rows) in enumerate(GROUPS):
    if g_idx > 0:
        cur_y += 12  # 그룹 간 여백
    band_y = cur_y
    cur_y += BAND_H + 8
    row_entries = []
    for r_idx, row in enumerate(g_rows):
        ry = cur_y + r_idx * ROW_STRIDE
        row_entries.append((ry, row))
    cur_y = cur_y + (len(g_rows) - 1) * ROW_STRIDE + ROW_H
    LAYOUT.append((band_y, g_title, row_entries))

ROWS_BOTTOM = cur_y
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "DEVOPS · CONTAINER · 01-05 MATRIX",
    "빌더 내부 캐시와 외부 백엔드의 원격 내보내기 경계",
    "빌더 내부 캐시 2종(레이어 캐시, 캐시 마운트)과 외부 내보내기 백엔드 3종(inline, registry max, local)의 저장 위치·중간 스테이지·원격 내보내기·최종 이미지 포함 여부 비교 행렬",
    lead="캐시 마운트는 빌더 로컬에만 남으며 --cache-to=type=registry 로 내보내지 않습니다",
)

# 1. Header row
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 21, "캐시 · 백엔드", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 41, "비교 축 4종", 13, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx + COL_W // 2, HEADER_Y + 21, name, 13, INK, KR, "middle", 600)
    sub_kr = any("가" <= c <= "힣" for c in sub)
    d.t(cx + COL_W // 2, HEADER_Y + 41, sub, 13, MUTED, KR if sub_kr else MONO, "middle")

# 2. Grouped data rows (no connectors per matrix spec)
for band_y, g_title, row_entries in LAYOUT:
    d.box(LEFT_PAD, band_y, W - LEFT_PAD - RIGHT_PAD, BAND_H, "#1B222C", RULE, 0.8, 4)
    d.t(LEFT_PAD + 12, band_y + 16, g_title, 13, MUTED, KR, "start", 600)

    for ry, (rname, rhint, cells) in row_entries:
        d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 6)
        name_kr = any("가" <= c <= "힣" for c in rname)
        d.t(LEFT_PAD + 12, ry + 20, rname, 13, INK, KR if name_kr else MONO, "start", 600)
        d.t(LEFT_PAD + 12, ry + 39, rhint, 12, MUTED, MONO, "start")

        for j, (val, sub, col, focal) in enumerate(cells):
            cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
            d.tone(cx, ry, COL_W, ROW_H, col, 6, "18" if focal else "12", 1.6 if focal else 1.1)
            if sub:
                d.t(cx + COL_W // 2, ry + 20, val, 13, col, KR, "middle", 700)
                d.t(cx + COL_W // 2, ry + 39, sub, 13, INK, KR, "middle", 500)
            else:
                d.t(cx + COL_W // 2, ry + 29, val, 13, col, KR, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("지원·분리", OK),
        ("제약·수동", WARN),
        ("핵심 경계", ACC),
        ("불가", BAD),
        ("위치·포함", INFO),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-05.layer-vs-mount-cache.svg")
d.save(out_path)
print("ok gen-01-05.layer-vs-mount-cache")

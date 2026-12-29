# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
# 01-04.gc-layer-boundaries — 레지스트리·노드·호스트·빌더 4계층 GC 도구와 대상 저장소 경계 행렬
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO, esc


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
ROW_Y0 = 164
ROW_H = 52
ROW_STRIDE = 60

COLS = [
    ("원격 레지스트리", "Harbor·Nexus PV"),
    ("K8s 워커 노드", "CRI 이미지 저장소"),
    ("호스트 Docker", "로컬 데몬 저장소"),
    ("전용 CI 빌더", "buildkitd RWO PVC"),
]

# (도구명, 보조 힌트, 셀 4개[(주 라벨, 보조 라벨, 색 또는 None, focal)])
ROWS = [
    (
        "Harbor·Nexus GC",
        "보존 정책 선행",
        [
            ("보존 후 회수", "유일 회수 경로", ACC, True),
            ("대상 아님", None, None, False),
            ("대상 아님", None, None, False),
            ("대상 아님", None, None, False),
        ],
    ),
    (
        "kubelet Image GC",
        "5분·1분 상시 점검",
        [
            ("미도달", None, None, False),
            ("85%→80% 자동", "사용 중 보호", OK, False),
            ("대상 아님", None, None, False),
            ("대상 아님", None, None, False),
        ],
    ),
    (
        "docker system prune",
        "호스트 수동·크론",
        [
            ("미도달", "PV 미감소", WARN, False),
            ("kubelet 충돌", "노드 크론 금지", BAD, False),
            ("즉시 회수", "내장 캐시 삭제", OK, False),
            ("격리 빌더 미도달", "buildkitd 제외", WARN, False),
        ],
    ),
    (
        "BuildKit gcpolicy",
        "buildkitd.toml",
        [
            ("미도달", None, None, False),
            ("대상 아님", None, None, False),
            ("대상 아님", None, None, False),
            ("RWO PVC 상한", "buildx prune", OK, False),
        ],
    ),
]

W = LEFT_PAD + COMP_W + GAP_CR + len(COLS) * COL_W + (len(COLS) - 1) * COL_GAP + RIGHT_PAD  # 960
ROWS_BOTTOM = ROW_Y0 + (len(ROWS) - 1) * ROW_STRIDE + ROW_H  # 396
LEG_Y = ROWS_BOTTOM + 24  # 420
H = LEG_Y + 48  # 468
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= c <= "힣" for c in txt)


d = D13(
    W,
    H,
    "DEVOPS · REGISTRY · 01-04 MATRIX",
    "4계층 GC 도구와 대상 저장소 경계 행렬",
    "Harbor·Nexus GC, kubelet Image GC, docker system prune, BuildKit gcpolicy 네 도구가 원격 레지스트리 PV·K8s 워커 노드·호스트 Docker·전용 CI 빌더 중 어느 계층을 회수하고 어디서 미도달·충돌하는지 비교하는 경계 행렬",
    lead="docker system prune 은 원격 레지스트리 PV 와 격리 BuildKit 빌더에 닿지 않으며 K8s 노드에서는 kubelet 과 충돌합니다",
)

# 1. Header row
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 21, "GC 도구", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HEADER_Y + 41, "대상 저장소 4계층", 13, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
    d.box(cx, HEADER_Y, COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx + COL_W // 2, HEADER_Y + 21, name, 13, INK, KR, "middle", 600)
    d.t(cx + COL_W // 2, HEADER_Y + 41, sub, 13 if has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO, "middle")

# 2. Data rows (no connectors per type-dp-security-matrix spec)
for i, (rname, rhint, cells) in enumerate(ROWS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 6)
    d.t(LEFT_PAD + 12, ry + 21, rname, 12, INK, MONO, "start", 600)
    d.t(LEFT_PAD + 12, ry + 41, rhint, 13 if has_kr(rhint) else 12, MUTED, KR if has_kr(rhint) else MONO, "start")

    for j, (val, sub, col, focal) in enumerate(cells):
        cx = LEFT_PAD + COMP_W + GAP_CR + j * (COL_W + COL_GAP)
        if col is None:
            d.box(cx, ry, COL_W, ROW_H, PAPER2, RULE, 0.7, 6)
            d.t(cx + COL_W // 2, ry + 31, val, 13, MUTED, KR, "middle", 400)
        else:
            d.tone(cx, ry, COL_W, ROW_H, col, 6, "18" if focal else "12", 1.6 if focal else 1.1)
            val_font = KR if has_kr(val) else MONO
            if sub:
                sub_font = KR if has_kr(sub) else MONO
                d.t(cx + COL_W // 2, ry + 21, val, 13, col, val_font, "middle", 700 if focal else 600)
                d.t(cx + COL_W // 2, ry + 41, sub, 13 if sub_font == KR else 12, INK if focal else MUTED, sub_font, "middle", 500 if focal else 400)
            else:
                d.t(cx + COL_W // 2, ry + 31, val, 13, col, val_font, "middle", 600)

d.legend(
    LEG_Y,
    [
        ("레지스트리 회수", ACC),
        ("담당 계층 회수", OK),
        ("미도달·효과 없음", WARN),
        ("충돌·크론 금지", BAD),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-04.gc-layer-boundaries.svg")
d.save(out_path)
print("ok gen-01-04.gc-layer-boundaries")

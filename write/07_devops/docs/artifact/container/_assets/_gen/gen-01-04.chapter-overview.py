# -*- coding: utf-8 -*-
# 타입 스펙: type-steps
# 01-04.chapter-overview — 단일 호스트 데몬에서 데몬 없는 선택지로 이어지는 4단계 개념 전개
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO


class DL(D):
    """dd.py 를 수정하지 않고 13px 한글 리드·범례를 그리는 로컬 서브클래스."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w_lab = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 48 + w_lab


W, H = 1000, 380
assert W % 4 == 0 and H % 4 == 0

d = DL(
    W,
    H,
    "DEVOPS · CONTAINER · 01-04 OVERVIEW",
    "데몬 의존에서 데몬 없는 빌드로의 4단계 전개",
    "단일 호스트 Docker 데몬 결합, OCI 이미지 규격 분리, 쿠버네티스 Pod CI 소켓·특권 충돌, 스냅숏·rootless·Dockerfile 없음 세 갈래 선택지로 이어지는 4단계 개념 지도",
    lead="단일 데몬 결합에서 OCI 규격 분리와 Pod CI 충돌을 거쳐 데몬 없는 선택지까지의 흐름",
)

STEPS = [
    ("01", "데몬", "단일 호스트 데몬", "dockerd 실행·빌드 결합", "호스트 root 권한 공유 (§1)", WARN, False),
    ("02", "OCI", "OCI 규격 분리", "tar·JSON 공개 이미지", "데몬 외 조립 가능 (§2)", ACC, True),
    ("03", "충돌", "Pod CI 권한 충돌", "DooD 소켓 · DinD 특권", "호스트 권한·PSS 제약 (§3)", BAD, False),
    ("04", "선택지", "데몬 없는 선택지", "스냅숏·rootless·Dockerfile 없음", "일회용 Pod·유지 판단 (§3~§5)", OK, False),
]

N = len(STEPS)
STAGE_W = 236
START_X = (W - N * STAGE_W) // 2  # 28
RAIL_Y = 156
RAIL_H = 40
MED_CY = RAIL_Y + RAIL_H // 2  # 176
MED_R = 32
NUM_Y = 112
GUIDE_Y1 = 120
GUIDE_Y2 = 144
TITLE_Y = 240
RULE_Y = 252
LINE1_Y = 276
LINE2_Y = 300

# 1. 연속 수평 레일 (단계 순서는 레일 분할로 표현, 인접 단계 화살표 생략)
for i, (_, _, _, _, _, col, is_focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    if is_focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}22"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        seg_fill = PAPER2 if i % 2 == 0 else "#1B222C"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{seg_fill}" stroke="{RULE}" stroke-width="0.8"/>'
        )

# 2. 번호, 세로 안내선, 메달리온, 본문 라벨
for i, (num, badge, title, l1, l2, col, is_focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W // 2

    d.t(cx, NUM_Y, num, 13, ACC if is_focal else MUTED, MONO, "middle", 700)
    d.line(cx, GUIDE_Y1, cx, GUIDE_Y2, ACC if is_focal else RULE, 1.2 if is_focal else 1.0)

    # 불투명 paper 마스크 뒤 메달리온
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    med_fill = f"{ACC}24" if is_focal else PAPER
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{med_fill}" '
        f'stroke="{col}" stroke-width="{1.6 if is_focal else 1.2}"/>'
    )
    badge_kr = any("가" <= c <= "힣" for c in badge)
    d.t(cx, MED_CY + 5, badge, 13, col, KR if badge_kr else MONO, "middle", 700)

    d.t(cx, TITLE_Y, title, 15, ACC if is_focal else INK, KR, "middle", 600)
    d.line(sx + 20, RULE_Y, sx + STAGE_W - 20, RULE_Y, ACC if is_focal else RULE, 0.8)
    l1_kr = any("가" <= c <= "힣" for c in l1)
    l2_kr = any("가" <= c <= "힣" for c in l2)
    d.t(cx, LINE1_Y, l1, 13, col, KR if l1_kr else MONO, "middle", 500)
    d.t(cx, LINE2_Y, l2, 13, INK if is_focal else MUTED, KR if l2_kr else MONO, "middle", 400)

LEG_Y = 332
d.legend(
    LEG_Y,
    [
        ("단일 데몬 제약", WARN),
        ("핵심 이론 전환", ACC),
        ("Pod CI·보안 충돌", BAD),
        ("데몬 없는 선택지", OK),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "01-04.chapter-overview.svg")
d.save(out_path)
print("ok gen-01-04.chapter-overview")

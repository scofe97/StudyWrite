#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt
"""Kubernetes Beta API 폐기 유예(Rule #4a)와 저장 버전 승격·롤백 안전 경계(Rule #4b) 시간축.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 504
LEG_Y = 452
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_legend(d, y, items):
    d.line(24, y, d.w - 24, y, RULE, 0.8)
    d.t(24, y + 24, "LEGEND", 10, SOFT, MONO, "start", 600)
    x = 104
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 23, lab, 12, MUTED, KR, "start")
        x += 48 + sum(13 if '가' <= ch <= '힣' else 8 for ch in lab)

d = D(
    W,
    H,
    "GANTT · KUBERNETES API DEPRECATION & STORAGE LIFETIME",
    "Beta 폐기 유예(Rule #4a)와 저장 버전 승격(Rule #4b) 시간축",
    "상단은 v1.30에 도입된 Beta API가 v1.33에 폐기 예고될 때 예고 릴리스(v1.33)를 포함해 "
    "v1.33·v1.34·v1.35 세 마이너 릴리스 동안 서빙을 유지하고 v1.36부터 제거 가능해지는 Rule #4a 타임라인입니다. "
    "하단은 X+3에서 신버전(v1beta2) 서빙을 추가해도 저장 버전은 v1beta1로 유지해 X+2 롤백을 지키고, "
    "X+4에서야 Storage Version을 v1beta2로 승격하는 Rule #4b 타임라인입니다.",
    lead="폐기 예고 릴리스를 포함한 최소 3릴리스(9개월 중 긴 쪽) 유예와 1릴리스 지연 승격으로 롤백을 지킵니다",
)

def phase_zone(x, y, w, h, label):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="{INK}" fill-opacity="0.02" stroke="{RULE}" stroke-width="0.9"/>'
    )
    d.t(x + 12, y + 20, label, 12, MUTED, KR, "start", 600)

def bar(x, y, w, h, txt, color, fill_op="1a", txt_fill=None, weight=600, size=12, fam=KR):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
        f'fill="{color}{fill_op}" stroke="{color}" stroke-width="1.2"/>'
    )
    d.t(x + w // 2, y + h // 2 + 4, txt, size, txt_fill or color, fam, "middle", weight)

# ─── Phase 1: Rule #4a (v1.30 ~ v1.36, 7칸) ───
LX = 24
TX = 224
COL1 = 100  # 7 * 100 = 700 (x=224..924)
P1_Y = 96
P1_H = 196
phase_zone(LX, P1_Y, 912, P1_H, "Rule #4a · Beta 폐기 유예 예시 (예고 릴리스 v1.33 포함 셈법)")

# 릴리스 헤더 (y=124)
rels1 = ["v1.30", "v1.31", "v1.32", "v1.33", "v1.34", "v1.35", "v1.36"]
for i, r in enumerate(rels1):
    cx = TX + i * COL1 + COL1 // 2
    d.t(cx, 134, r, 12, INK if r in ("v1.33", "v1.36") else MUTED, MONO, "middle", 600)
    if i > 0:
        d.line(TX + i * COL1, 144, TX + i * COL1, P1_Y + P1_H - 8, RULE, 0.7, "3 4")

d.line(LX + 12, 144, 924, 144, RULE, 0.9)

# 행 좌표 (stride 36px, 막대 높이 24px)
rows1 = [
    (152, "v1beta1 활성", TX + 0 * COL1 + 4, 3 * COL1 - 8, "도입 · 활성", INFO, "1c", INFO),
    (188, "v1beta1 유예", TX + 3 * COL1 + 4, 3 * COL1 - 8, "폐기 예고·유예 (3릴리스)", ACC, "24", ACC),
    (224, "v1 GA 서빙",   TX + 3 * COL1 + 4, 4 * COL1 - 8, "GA 서빙 (메이저 내 미제거)", OK, "1c", OK),
    (260, "v1beta1 제거", TX + 6 * COL1 + 4, 1 * COL1 - 8, "제거 가능", BAD, "24", BAD),
]
for ry, name, bx, bw, btxt, col, op, tcol in rows1:
    d.t(LX + 16, ry + 16, name, 12, INK, KR, "start", 600)
    bar(bx, ry, bw, 24, btxt, col, op, tcol, 600, 12, KR)

# ─── Phase 2: Rule #4b (X+2 ~ X+5, 4칸) ───
COL2 = 172  # 4 * 172 = 688 (x=224..912)
P2_Y = 308
P2_H = 132
phase_zone(LX, P2_Y, 912, P2_H, "Rule #4b · 저장 버전 지연 승격과 롤백 안전 경계 (상대 릴리스)")

rels2 = ["X+2 (기준)", "X+3 (동시 서빙)", "X+4 (승격)", "X+5 (이후)"]
for i, r in enumerate(rels2):
    cx = TX + i * COL2 + COL2 // 2
    d.t(cx, 352, r, 12, INK if i in (1, 2) else MUTED, MONO, "middle", 600)
    if i > 0:
        d.line(TX + i * COL2, 360, TX + i * COL2, P2_Y + P2_H - 8, RULE, 0.7, "3 4")

d.line(LX + 12, 360, 924, 360, RULE, 0.9)

# 행 1: 서빙 API 버전
d.t(LX + 16, 384, "서빙 API 버전", 12, INK, KR, "start", 600)
bar(TX + 4, 368, COL2 - 8, 24, "v1beta1", INFO, "1c", INFO, 600, 11, MONO)
bar(TX + COL2 + 4, 368, 3 * COL2 - 8, 24, "v1beta2 + v1beta1(폐기) 동시 서빙", OK, "1c", OK, 600, 12, KR)

# 행 2: etcd Storage Version
d.t(LX + 16, 420, "Storage Version", 12, INK, KR, "start", 600)
bar(TX + 4, 404, 2 * COL2 - 8, 24, "v1beta1 유지 (X+3→X+2 안전)", INFO, "1c", INFO, 600, 12, KR)
bar(TX + 2 * COL2 + 4, 404, 2 * COL2 - 8, 24, "v1beta2 승격 (X+4→X+3 안전)", OK, "1c", OK, 600, 12, KR)

# 4. 범례
draw_legend(
    d,
    LEG_Y,
    [
        ("활성 · 유지 구간", INFO),
        ("폐기 유예 핵심 (3릴리스)", ACC),
        ("GA · 동시 서빙·승격", OK),
        ("제거 가능 구간", BAD),
    ],
)

out = ASSETS / "05-01.beta-deprecation-timeline.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix — ext4·XFS·Btrfs·ZFS 4종 × [온라인 확장 · 오프라인 확장 · 온라인 축소 · 오프라인 축소 · 내장 RAID·스냅샷 · 체크섬 자가복구] 가능·불가·조건부 격자 매트릭스. focal 은 XFS × 오프라인 축소(회수 불가) 1곳.
"""로컬 파일시스템 4종(ext4·XFS·Btrfs·ZFS) 기능 비교 격자 매트릭스 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, ACC, OK, WARN, BAD, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, ACC, OK, WARN, BAD, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO, esc


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Matrix13(D):
    """한글 13px 가독성과 여백 규약을 지키는 Matrix 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 36 + int(_tw(lab, 13))


# Parametric formulas (§2, all multiples of 4)
LEFT_PAD = 12
RIGHT_PAD = 24
COMP_W = 208
COMP_GAP = 12
ROLE_W = 160
ROLE_GAP = 16
N_ROLES = 4
N_COMPS = 6

W = LEFT_PAD + COMP_W + COMP_GAP + N_ROLES * ROLE_W + (N_ROLES - 1) * ROLE_GAP + RIGHT_PAD  # 944
HDR_Y, HDR_H = 92, 52
ROW_Y0, ROW_H, ROW_STRIDE = 156, 48, 56
ROWS_BOT = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H                                       # 484
LEG_Y = ROWS_BOT + 20                                                                        # 504
H = LEG_Y + 44                                                                               # 548

assert W <= 1000 and W % 4 == 0 and H % 4 == 0


def role_x(j):
    return LEFT_PAD + COMP_W + COMP_GAP + j * (ROLE_W + ROLE_GAP)


def role_cx(j):
    return role_x(j) + ROLE_W // 2


def row_y(k):
    return ROW_Y0 + k * ROW_STRIDE


d = Matrix13(
    W,
    H,
    "CAPABILITY MATRIX · 03-01 §1",
    "로컬 파일시스템 4종 기능·제약 매트릭스",
    "ext4, XFS, Btrfs, ZFS 4종의 온라인·오프라인 확장과 축소, 내장 RAID·스냅샷, 체크섬 자가복구 가능 여부를 비교한 격자 매트릭스.",
    lead="확장·축소 시점과 볼륨·무결성 내장 여부가 파일시스템 선택의 핵심 분기점입니다",
)

# Header row (pure matrix — zero connectors)
d.box(LEFT_PAD, HDR_Y, COMP_W, HDR_H, PAPER2, RULE, 0.9, 6)
d.t(LEFT_PAD + COMP_W // 2, HDR_Y + 23, "기능 · 제약", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W // 2, HDR_Y + 42, "로컬 FS 4종", 13, MUTED, KR, "middle")

roles = [
    ("ext4", "LVM 조합"),
    ("XFS", "RHEL 기본"),
    ("Btrfs", "CoW 내장"),
    ("ZFS", "CDDL 풀"),
]
for j, (name, code) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, HDR_Y, ROLE_W, HDR_H, "#1D2430", RULE, 1.0, 6)
    d.t(role_cx(j), HDR_Y + 23, name, 13, INK, MONO, "middle", 600)
    d.t(role_cx(j), HDR_Y + 42, code, 13, MUTED, KR, "middle")

# Rows: all Korean labels 13px (13/944 = 1.38% >= 1.3%)
rows = [
    ("온라인 확장", "Grow", [
        ("가능", OK, False, None),
        ("가능", OK, False, None),
        ("가능", OK, False, None),
        ("가능", OK, False, None),
    ]),
    ("오프라인 확장", "언마운트", [
        ("가능", OK, False, None),
        ("불가", BAD, False, None),
        ("단일 장치만", WARN, False, None),
        ("해당 없음(풀 단위)", MUTED, False, None),
    ]),
    ("온라인 축소", "Shrink", [
        ("불가", BAD, False, None),
        ("불가", BAD, False, None),
        ("가능", OK, False, None),
        ("비RAIDZ 제거", WARN, False, None),
    ]),
    ("오프라인 축소", "Shrink", [
        ("가능 (e2fsck)", OK, False, None),
        ("회수 불가", ACC, True, "백업 후 재생성"),
        ("불가", BAD, False, None),
        ("해당 없음(풀 단위)", MUTED, False, None),
    ]),
    ("내장 RAID·스냅샷", "볼륨", [
        ("외부 (LVM)", WARN, False, None),
        ("외부 (LVM)", WARN, False, None),
        ("내장", OK, False, None),
        ("내장", OK, False, None),
    ]),
    ("체크섬 자가복구", "무결성", [
        ("미지원", BAD, False, None),
        ("미지원", BAD, False, None),
        ("가능 (이중화)", OK, False, None),
        ("가능 (이중화)", OK, False, None),
    ]),
]

for k, (comp, hint, cells) in enumerate(rows):
    ry = row_y(k)
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LEFT_PAD + 12, ry + 29, comp, 13, INK, KR, "start", 600)
    is_kr = any("가" <= ch <= "힣" for ch in hint)
    d.t(LEFT_PAD + COMP_W - 12, ry + 29, hint, 13 if is_kr else 11, MUTED, KR if is_kr else MONO, "end")

    for j, (val, col, focal, sub) in enumerate(cells):
        rx = role_x(j)
        cx = role_cx(j)
        if focal:
            d.tone(rx, ry, ROLE_W, ROW_H, ACC, r=4, op="18", sw=1.5)
            d.t(cx, ry + 21, val, 13, ACC, KR, "middle", 600)
            d.t(cx, ry + 39, sub, 13, MUTED, KR, "middle")
        else:
            d.tone(rx, ry, ROLE_W, ROW_H, col, r=4, op="12", sw=0.9)
            d.t(cx, ry + 29, val, 13, col, KR, "middle", 600 if col in (OK, BAD) else 500)

d.legend(
    LEG_Y,
    [
        ("가능 · 내장", OK),
        ("조건부 · 외부 조합", WARN),
        ("불가 · 미지원", BAD),
        ("해당 없음", MUTED),
        ("XFS 회수 불가 (핵심)", ACC),
    ],
)

out = d.save("03-01.fs-capability-matrix.svg")
print("saved:", out)

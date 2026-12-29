#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""05-02. qcow2 Copy-on-Write backing file 계층, convert 독립 복제, 스냅샷 일관성 3단계."""
import importlib.util
import sys
from pathlib import Path

_assets_dir = Path(__file__).resolve().parent.parent
if (_assets_dir / "dd.py").is_file():
    sys.path.insert(0, str(_assets_dir))
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
else:
    _real_home = Path(str(Path.home()).split("/.agy-homes/")[0])
    _prim = _real_home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    D = _mod.D
    PAPER, PAPER2, INK, MUTED, SOFT = _mod.PAPER, _mod.PAPER2, _mod.INK, _mod.MUTED, _mod.SOFT
    RULE, ACC, OK, WARN, BAD, INFO = _mod.RULE, _mod.ACC, _mod.OK, _mod.WARN, _mod.BAD, _mod.INFO
    KR, MONO = _mod.KR, _mod.MONO


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


class LayerD(D):
    """공용 dd.py 수정 없이 13px lead·legend를 적용하는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


W, H = 960, 560
assert W % 4 == 0 and H % 4 == 0

d = LayerD(
    W,
    H,
    "VIRTUALIZATION · 05-02 · LAYER STACK",
    "qcow2 CoW 계층과 스냅샷 일관성 경계",
    "상단 스냅샷 일관성 3단계(크래시 일관성·파일시스템 정합·앱 수준 정합) 아래에서, 왼쪽 qemu-img create -b -F backing 공유 체인(vm-01.snap-01 활성 층 → 읽기 전용으로 전환된 vm-01.qcow2 → 공유 읽기 전용 base.qcow2)과 오른쪽 qemu-img convert 단일 독립 파일(vm-02.qcow2)의 구조 차이를 대비한다.",
    "위 띠는 스냅샷 시점의 게스트 일관성 3단계이며, 아래는 backing 공유 체인과 convert 단일 파일의 구조 차이입니다",
)

# 좌표 공식 (전부 4의 배수)
IDX_X, IDX_W = 16, 96
COL_X0, FULL_W = 128, 816          # 오른쪽 끝 944
COL_GAP = 24
COL_W = (FULL_W - COL_GAP) // 2    # 396
COL_X1 = COL_X0 + COL_W + COL_GAP  # 548

BAND_Y, BAND_H = 116, 68
DISK_Y, ROW_H, ROW_GAP = 232, 64, 24
ROW_STRIDE = ROW_H + ROW_GAP       # 88 -> 232, 320, 408 (바닥 472)

# 상단 안내 (y=104)
d.t(IDX_X + IDX_W // 2, 104, "읽기 탐색 ↓", 13, MUTED, KR, "middle", 600)
d.t(COL_X0 + FULL_W // 2, 104, "스냅샷 일관성 3단계 (양쪽 디스크 구조 공통)", 13, INFO, KR, "middle", 600)

# 좌측 층 역할 태그 (L0~L3 표기 제거: qcow2 내부 L1·L2 매핑 표와 충돌 방지)
tags = [
    (BAND_Y, BAND_H, "일관성", "3단계"),
    (DISK_Y, ROW_H, "활성 층", "신규 쓰기"),
    (DISK_Y + ROW_STRIDE, ROW_H, "오버레이", "읽기 전환"),
    (DISK_Y + 2 * ROW_STRIDE, ROW_H, "공유 원본", "수정 금지"),
]
for ty, th, head, sub in tags:
    d.box(IDX_X, ty, IDX_W, th, PAPER2, RULE, 0.9, r=6)
    d.t(IDX_X + IDX_W // 2, ty + 26, head, 13, INK, KR, "middle", 600)
    d.t(IDX_X + IDX_W // 2, ty + 48, sub, 13, MUTED, KR, "middle", 400)

# 상단 스냅샷 일관성 3단계 (점선 외곽 path + 3칸 독립 카드)
d.path(
    f"M {COL_X0} {BAND_Y} L {COL_X0 + FULL_W} {BAND_Y} L {COL_X0 + FULL_W} {BAND_Y + BAND_H} "
    f"L {COL_X0} {BAND_Y + BAND_H} L {COL_X0} {BAND_Y}",
    f"{INK}33",
    1.0,
    dash="4 4",
)
B_PAD, B_GAP = 12, 12
B_CW = (FULL_W - B_PAD * 2 - B_GAP * 2) // 3  # 256
B_CH = BAND_H - 16                             # 52
B_CY = BAND_Y + 8                              # 124

consistency_cards = [
    ("크래시 일관성", "실행 중 · 캐시·DB 누락", WARN),
    ("파일시스템 정합", "QGA --quiesce · DB 제외", INFO),
    ("앱 수준 정합", "서비스 정지 · 앱 백업", OK),
]
for ci, (ctitle, csub, ccolor) in enumerate(consistency_cards):
    bx = COL_X0 + B_PAD + ci * (B_CW + B_GAP)
    d.tone(bx, B_CY, B_CW, B_CH, ccolor, r=4, op="12", sw=1.0)
    d.t(bx + B_CW // 2, B_CY + 20, ctitle, 13, ccolor, KR, "middle", 600)
    d.t(bx + B_CW // 2, B_CY + 40, csub, 13, MUTED, KR, "middle", 400)

# 프로비저닝 비교 열 제목 (y=216)
cx0 = COL_X0 + COL_W // 2  # 326
cx1 = COL_X1 + COL_W // 2  # 746
d.t(cx0, 216, "backing 공유 · qemu-img create -b -F", 14, WARN, KR, "middle", 600)
d.t(cx1, 216, "독립 복제 · qemu-img convert", 14, OK, KR, "middle", 600)

# 왼쪽 3단 CoW 체인 연결 화살표만 그림 (오른쪽은 단일 파일이므로 화살표 없음)
for ri, (c0, m0) in enumerate([
    (ACC, "acc"),
    (WARN, "warn"),
]):
    y_from = DISK_Y + ri * ROW_STRIDE + ROW_H
    y_to = DISK_Y + (ri + 1) * ROW_STRIDE - 2
    d.arrow([(cx0, y_from), (cx0, y_to)], c=c0, m=m0, sw=1.5)

# 왼쪽 3단 CoW 체인 셀
left_cells = [
    (0, "vm-01.snap-01 (활성 층)", "외부 스냅샷 · 신규 쓰기 기록", ACC, True),
    (1, "vm-01.qcow2 (읽기 전용 전환)", "외부 스냅샷 뒤 backing 고정", WARN, False),
    (2, "base.qcow2 (공유 읽기 전용)", "수정·commit·삭제 시 전체 VM 손상", BAD, False),
]
for ri, title, sub, tc, focal in left_cells:
    y = DISK_Y + ri * ROW_STRIDE
    if focal:
        d.tone(COL_X0, y, COL_W, ROW_H, ACC, r=6, op="14", sw=1.5)
    else:
        d.tone(COL_X0, y, COL_W, ROW_H, tc, r=6, op="10", sw=1.0)
    d.t(cx0, y + 26, title, 14, ACC if focal else INK, fam_of(title), "middle", 600)
    d.t(cx0, y + 48, sub, 13, tc if focal else MUTED, fam_of(sub), "middle", 600 if focal else 400)

# 오른쪽 단일 독립 파일 카드 (3단 높이 전체를 하나의 상자로 표현)
RIGHT_H = ROW_STRIDE * 2 + ROW_H  # 240 (y=232..472)
d.tone(COL_X1, DISK_Y, COL_W, RIGHT_H, OK, r=8, op="10", sw=1.2)
d.t(cx1, DISK_Y + 84, "vm-02.qcow2 (단일 독립 파일)", 15, INK, KR, "middle", 600)
d.t(cx1, DISK_Y + 116, "외부 backing 없음 · 전체 블록 복사", 13, OK, KR, "middle", 600)
d.t(cx1, DISK_Y + 144, "원본 교체·삭제와 무관 · 단독 격리", 13, MUTED, KR, "middle", 400)
d.t(cx1, DISK_Y + 172, "별도 스냅샷 체인 없이 단일 디스크 운영", 13, MUTED, KR, "middle", 400)

# 범례 (y=500, 하단 여유 38px >= 16px)
d.legend(
    500,
    [
        ("독립·앱 정합", OK),
        ("파일시스템 정합", INFO),
        ("CoW·크래시", WARN),
        ("활성 스냅샷(초점)", ACC),
        ("공유 원본 금지", BAD),
    ],
)

out = d.save(str(_assets_dir / "05-02.qcow2-backing-snapshot.svg"))
print("wrote:", out)

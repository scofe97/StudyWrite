#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-er — 프로세스 FD 테이블(files_struct), VFS 4객체(struct file, struct dentry, struct inode 단일 focal, struct super_block), 단일 페이지 캐시(struct address_space, struct folio) 7개 커널 구조체의 실제 포인터 필드(fdt->fd[], f_path, f_inode, f_mapping, d_inode, i_sb, i_mapping, i_pages)와 카디널리티(N:M, N:1, N:0..1, 1:1, 1:N)를 직교 연결로 보이는 ER 도식.
"""VFS 4객체와 dcache·icache·페이지 캐시 포인터 관계도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class ER13(D):
    """한글 13px 가독성과 ER 2단 엔티티 박스를 그리는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def entity(self, x, y, w, tag, name, rows, c=INFO, focal=False):
        head_h = 44
        row_h = 22
        bot_pad = 10
        h = head_h + len(rows) * row_h + bot_pad
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            self.line(x, y + head_h, x + w, y + head_h, f"{ACC}66", 0.9)
            tag_c, name_c = ACC, ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="10", sw=1.1)
            self.line(x, y + head_h, x + w, y + head_h, RULE, 0.9)
            tag_c, name_c = c, INK
        self.t(x + 14, y + 16, tag, 10, tag_c, MONO, "start", 700)
        nf = KR if _has_kr(name) else MONO
        nsz = 13 if nf == KR else 12
        self.t(x + 14, y + 34, name, nsz, name_c, nf, "start", 600)
        for idx, row in enumerate(rows):
            ry = y + head_h + 18 + idx * row_h
            rf = KR if _has_kr(row) else MONO
            rsz = 13 if rf == KR else 11
            fc = INK if row.startswith(("#", "→")) else MUTED
            self.t(x + 14, ry, row, rsz, fc, rf, "start", 500 if fc == INK else 400)
        return h

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 80
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 32 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 668
assert W % 4 == 0 and H % 4 == 0

d = ER13(
    W,
    H,
    "ER · VFS FOUR OBJECTS & KERNEL CACHES",
    "VFS 4객체 포인터 연결과 커널 캐시 구조",
    "프로세스 FD 테이블(files_struct)과 VFS 4객체(VFS 1 struct file, VFS 2 struct dentry, 중심 focal VFS 3 struct inode, VFS 4 struct super_block), 단일 페이지 캐시(struct address_space, struct folio)의 포인터 연결(fdt->fd[], f_path, f_inode, f_mapping, d_inode, i_sb, i_mapping, i_pages)과 카디널리티를 보이는 ER 도식.",
    lead="일반 파일 기준 VFS 1–4가 핵심 4객체이며, 열린 파일(file)과 이름(dentry)은 실체(inode)로 모이고 inode가 단일 페이지 캐시를 가리킵니다",
)

# ── 엔티티 좌표 사전 계산 ──────────────────────────────────────────────────
# Row 1 (y=100): files_struct (x=24, w=208), struct file (x=304, w=264), struct dentry (x=644, w=292)
# Row 2 (y=344): super_block (x=24, y=356, w=208), struct inode (x=304, w=264), address_space (x=644, w=292)
# Row 3 (y=512): struct folio (x=644, w=292)
FD_X, FD_Y, FD_W = 24, 100, 208
FILE_X, FILE_Y, FILE_W = 304, 100, 264
DEN_X, DEN_Y, DEN_W = 644, 100, 292

SB_X, SB_Y, SB_W = 24, 356, 208
INO_X, INO_Y, INO_W = 304, 344, 264
AS_X, AS_Y, AS_W = 644, 344, 292
FOL_X, FOL_Y, FOL_W = 644, 512, 292

FD_ROWS = ["fd=3 → file A", "fd=4 → file B"]
FILE_ROWS = [
    "f_pos=4096",
    "f_flags=O_RDWR",
    "→ f_path.dentry",
    "→ f_inode, f_mapping",
    "f_op",
]
DEN_ROWS = [
    'd_name="app.log"',
    "→ d_parent",
    "→ d_inode (NULL=neg)",
    "d_op",
]
SB_ROWS = [
    's_type->name="ext4"',
    "s_blocksize=4096",
    "→ s_root, s_bdev",
    "s_op",
]
INO_ROWS = [
    "# i_ino=131074",
    "i_nlink=2",
    "→ i_sb",
    "→ i_mapping",
    "i_op",
]
AS_ROWS = [
    "# host=inode 131074",
    "i_pages (XArray)",
    "i_mmap (VMA)",
]
FOL_ROWS = [
    "index=0 [0..4 KiB]",
    "index=1 [4..8 KiB] dirty",
]

# 높이 계산: 44 + len(rows)*22 + 10
FD_H = 44 + len(FD_ROWS) * 22 + 10        # 98  -> y=100..198
FILE_H = 44 + len(FILE_ROWS) * 22 + 10    # 164 -> y=100..264
DEN_H = 44 + len(DEN_ROWS) * 22 + 10      # 142 -> y=100..242
SB_H = 44 + len(SB_ROWS) * 22 + 10        # 142 -> y=356..498
INO_H = 44 + len(INO_ROWS) * 22 + 10      # 164 -> y=344..508
AS_H = 44 + len(AS_ROWS) * 22 + 10        # 120 -> y=344..464
FOL_H = 44 + len(FOL_ROWS) * 22 + 10      # 98  -> y=512..610

# ── 1. 직교 연결선 먼저 배치 (z-order: arrows → entities) ──────────────────
# (1) files_struct -> struct file (N : M, 수평 y=152; dup·fork 공유 시 슬롯 기준 N:1)
d.arrow([(FD_X + FD_W, 152), (FILE_X - 2, 152)], INFO, m="info", sw=1.5)
d.t(FD_X + FD_W + 10, 140, "N", 11, INFO, MONO, "start", 700)
d.t(FILE_X - 12, 140, "M", 11, INFO, MONO, "end", 700)
d.t((FD_X + FD_W + FILE_X) // 2, 170, "fdt->fd[]", 11, MUTED, MONO, "middle", 500)

# (2) struct file -> struct dentry (N : 1, 수평 y=160)
d.arrow([(FILE_X + FILE_W, 160), (DEN_X - 2, 160)], WARN, m="warn", sw=1.5)
d.t(FILE_X + FILE_W + 10, 148, "N", 11, WARN, MONO, "start", 700)
d.t(DEN_X - 12, 148, "1", 11, WARN, MONO, "end", 700)
d.t((FILE_X + FILE_W + DEN_X) // 2, 178, "f_path", 11, MUTED, MONO, "middle", 500)

# (3) struct file -> struct inode (N : 1, 수직 x=384, 점선 캐시 포인터)
d.arrow([(384, FILE_Y + FILE_H), (384, INO_Y - 2)], INFO, m="info", sw=1.4, dash="4 3")
d.t(374, FILE_Y + FILE_H + 16, "N", 11, INFO, MONO, "end", 700)
d.t(374, INO_Y - 12, "1", 11, INFO, MONO, "end", 700)
d.t(394, (FILE_Y + FILE_H + INO_Y) // 2 + 4, "f_inode", 11, MUTED, MONO, "start", 500)

# (4) struct dentry -> struct inode (N : 0..1, 직교 2회 꺾임)
d.arrow([(760, DEN_Y + DEN_H), (760, 276), (508, 276), (508, INO_Y - 2)], ACC, m="acc", sw=1.6)
d.t(772, DEN_Y + DEN_H + 16, "N", 11, ACC, MONO, "start", 700)
d.t(496, INO_Y - 12, "0..1", 11, ACC, MONO, "end", 700)
d.t(684, 266, "d_inode", 11, ACC, MONO, "middle", 700)

# (4b) struct file -> struct address_space (N : 1, 점선 캐시 포인터, 직교 우회)
d.arrow([(FILE_X + FILE_W, 224), (600, 224), (600, 312), (704, 312), (704, AS_Y - 2)], OK, m="ok", sw=1.4, dash="4 3")
d.t(FILE_X + FILE_W + 10, 212, "N", 11, OK, MONO, "start", 700)
d.t(716, AS_Y - 12, "1", 11, OK, MONO, "start", 700)
d.t(652, 302, "f_mapping", 11, OK, MONO, "middle", 500)

# (5) struct inode -> struct super_block (N : 1, 좌향 수평 y=428)
d.arrow([(INO_X, 428), (SB_X + SB_W + 2, 428)], MUTED, m="ar", sw=1.5)
d.t(INO_X - 10, 416, "N", 11, MUTED, MONO, "end", 700)
d.t(SB_X + SB_W + 12, 416, "1", 11, MUTED, MONO, "start", 700)
d.t((SB_X + SB_W + INO_X) // 2, 446, "i_sb", 11, MUTED, MONO, "middle", 500)

# (6) struct inode -> struct address_space (1 : 1, 우향 수평 y=404)
d.arrow([(INO_X + INO_W, 404), (AS_X - 2, 404)], OK, m="ok", sw=1.6)
d.t(INO_X + INO_W + 10, 392, "1", 11, OK, MONO, "start", 700)
d.t(AS_X - 12, 392, "1", 11, OK, MONO, "end", 700)
d.t((INO_X + INO_W + AS_X) // 2, 422, "i_mapping", 11, OK, MONO, "middle", 600)

# (7) struct address_space -> struct folio (1 : N, 수직 x=792)
d.arrow([(792, AS_Y + AS_H), (792, FOL_Y - 2)], OK, m="ok", sw=1.6)
d.t(780, AS_Y + AS_H + 14, "1", 11, OK, MONO, "end", 700)
d.t(780, FOL_Y - 12, "N", 11, OK, MONO, "end", 700)
d.t(804, (AS_Y + AS_H + FOL_Y) // 2 + 4, "i_pages", 11, OK, MONO, "start", 600)

# ── 2. 엔티티 박스 렌더 ────────────────────────────────────────────────────
d.entity(FD_X, FD_Y, FD_W, "PROCESS · FD", "struct files_struct", FD_ROWS, c=INFO)
d.entity(FILE_X, FILE_Y, FILE_W, "VFS 1 · OPEN FILE", "struct file", FILE_ROWS, c=INFO)
d.entity(DEN_X, DEN_Y, DEN_W, "VFS 2 · DCACHE", "struct dentry", DEN_ROWS, c=WARN)

d.entity(SB_X, SB_Y, SB_W, "VFS 4 · SUPERBLOCK", "struct super_block", SB_ROWS, c=MUTED)
d.entity(INO_X, INO_Y, INO_W, "VFS 3 · ICACHE", "struct inode", INO_ROWS, c=ACC, focal=True)
d.entity(AS_X, AS_Y, AS_W, "PAGE CACHE", "struct address_space", AS_ROWS, c=OK)
d.entity(FOL_X, FOL_Y, FOL_W, "FOLIO", "struct folio", FOL_ROWS, c=OK)

# ── 3. 범례 (하단 여유 20px >= 16px) ───────────────────────────────────────
LEG_Y = 624
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("FD·열린 파일", INFO),
        ("경로 (dcache)", WARN),
        ("마운트 (SB)", MUTED),
        ("실체 (inode)", ACC),
        ("페이지 캐시", OK),
    ],
)

out = d.save("05-01.vfs-four-objects-cache.svg")
print("saved:", out)

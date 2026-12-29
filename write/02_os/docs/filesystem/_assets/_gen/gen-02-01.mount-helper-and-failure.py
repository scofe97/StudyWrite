#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow — 상단 마운트 위임(mount -t nfs → /sbin/mount.nfs → 커널 mount(2)), 중단 서버 무응답(hard TASK_KILLABLE D 상태 대 soft EIO 조용한 데이터 손상), 하단 경로 변경(구 파일 핸들 전송 → fh_verify 대조 → mv 정상 지속 대 재생성 ESTALE) 3개 트랙이 단일 focal 커널·핸들 판정으로 수렴해 결과·복구로 갈리는 데이터 흐름도.
"""mount.nfs 헬퍼 위임과 hard·soft·ESTALE 장애 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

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
W = 996
LABEL_W = 104
HDR_Y, HDR_H = 92, 40
LANE_Y0 = 140
LANE_H = 136
NODE_PAD = 12
NODE_H = LANE_H - NODE_PAD * 2   # 112
SUB_GAP = 8
SUB_H = (NODE_H - SUB_GAP) // 2  # 52
N_LANES = 3

LANES_BOT = LANE_Y0 + N_LANES * LANE_H  # 548
LEG_Y = LANES_BOT + 16                  # 564
H = LEG_Y + 48                          # 612 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

# 4열(Steps): x=116..980
COLS = [
    (116, 144, "1 진입 · 사건", False),
    (292, 168, "2 위임 · 재전송", False),
    (492, 168, "3 커널 · 핸들 판정", True),   # focal step
    (724, 256, "4 결과 · 복구", False),
]
LANE_YS = [LANE_Y0 + k * LANE_H for k in range(N_LANES)]          # 140, 276, 412
NODE_YS = [y + NODE_PAD for y in LANE_YS]                         # 152, 288, 424
MID_YS = [y + NODE_H // 2 for y in NODE_YS]                       # 208, 344, 480

d = D13(
    W,
    H,
    "DATA-FLOW · 02-01 §4",
    "mount.nfs 헬퍼 위임과 hard · soft · ESTALE 분기",
    "상단 트랙은 mount(8)이 /sbin/mount.nfs 헬퍼로 위임돼 마운트 성공 또는 nfs-common 누락 오류로 갈리는 경로를, 중단 트랙은 서버 무응답 시 hard(TASK_KILLABLE D 상태 대기)와 soft(EIO 반환 및 조용한 데이터 손상 위험)의 분기를, 하단 트랙은 서버 디렉터리 이동(inode 유지)과 재생성(inode·gen 변경 ESTALE)의 파일 핸들 판정 결과를 대조하는 데이터 흐름도.",
    lead="시작: 마운트 요청(A), 서버 무응답(B), 서버 디렉터리 변경(C)이 커널·핸들 판정으로 갈립니다",
)

# ── 1. 레인 구분선 및 배경 띠 (stroke-width 0.9로 범례 구분선 0.8과 분리) ──
for k in range(N_LANES):
    if k % 2 == 0:
        d.o.append(
            f'<rect x="12" y="{LANE_YS[k]}" width="{W - 28}" height="{LANE_H}" '
            f'fill="{INK}" fill-opacity="0.02"/>'
        )
    d.line(12, LANE_YS[k], W - 16, LANE_YS[k], RULE, 0.9)
d.line(12, LANES_BOT, W - 16, LANES_BOT, RULE, 0.9)
d.line(LABEL_W, HDR_Y, LABEL_W, LANES_BOT, RULE, 0.9)

# ── 2. 상단 단계 헤더 (Col 2 = focal ACC) ──────────────────────────────────
for x, w, label, is_focal in COLS:
    cx = x + w // 2
    if is_focal:
        d.tone(x + 8, HDR_Y + 4, w - 16, HDR_H - 8, ACC, r=6, op="18", sw=1.2)
        d.t(cx, HDR_Y + 25, label, 13, ACC, KR, "middle", 700)
    else:
        d.box(x + 8, HDR_Y + 4, w - 16, HDR_H - 8, PAPER2, RULE, 0.9, r=6)
        d.t(cx, HDR_Y + 25, label, 13, INK, KR, "middle", 600)

# ── 3. 왼쪽 레인 라벨 ──────────────────────────────────────────────────────
LANE_LABELS = [
    ("A · 마운트", "mount(8)", INFO),
    ("B · 무응답", "hard · soft", WARN),
    ("C · 핸들", "ESTALE", BAD),
]
for k, (top_txt, sub_txt, col) in enumerate(LANE_LABELS):
    cx = (12 + LABEL_W) // 2  # 58
    my = MID_YS[k]
    d.t(cx, my - 4, top_txt, 13, col, KR, "middle", 700)
    d.t(cx, my + 16, sub_txt, 12, MUTED, MONO, "middle", 500)

# ── 4. 직각 화살표 (노드보다 먼저 그려 z-order 확보) ────────────────────────
STRAIGHT_ARROWS = [
    (0, 0, 1, INFO, "info", "A1"),
    (0, 1, 2, INFO, "info", "A2"),
    (1, 0, 1, WARN, "warn", "B1"),
    (1, 1, 2, WARN, "warn", "B2"),
    (2, 0, 1, BAD,  "bad",  "C1"),
    (2, 1, 2, BAD,  "bad",  "C2"),
]
for r_idx, c_from, c_to, col, mk, tag in STRAIGHT_ARROWS:
    x1 = COLS[c_from][0] + COLS[c_from][1]
    x2 = COLS[c_to][0] - 2
    y = MID_YS[r_idx]
    d.arrow([(x1, y), (x2, y)], col, mk, 1.5)
    d.t((x1 + x2) // 2, y - 12, tag, 11, col, MONO, "middle", 700)

# Col 2 → Col 3 직각 분기 화살표
FORK_ARROWS = [
    (0, OK,   "ok",   "A3a", BAD,  "bad",  "A3b"),
    (1, WARN, "warn", "B3a", BAD,  "bad",  "B3b"),
    (2, OK,   "ok",   "C3a", BAD,  "bad",  "C3b"),
]
X_SRC = COLS[2][0] + COLS[2][1]  # 660
X_MID = X_SRC + 20               # 680
X_DST = COLS[3][0] - 2           # 722
for r_idx, t_col, t_mk, t_tag, b_col, b_mk, b_tag in FORK_ARROWS:
    my = MID_YS[r_idx]
    ty = NODE_YS[r_idx] + SUB_H // 2
    by = NODE_YS[r_idx] + SUB_H + SUB_GAP + SUB_H // 2
    d.arrow([(X_SRC, my), (X_MID, my), (X_MID, ty), (X_DST, ty)], t_col, t_mk, 1.5)
    d.arrow([(X_SRC, my), (X_MID, my), (X_MID, by), (X_DST, by)], b_col, b_mk, 1.5)
    tx = (X_MID + X_DST) // 2
    d.t(tx, ty - 10, t_tag, 11, t_col, MONO, "middle", 700)
    d.t(tx, by - 10, b_tag, 11, b_col, MONO, "middle", 700)


# ── 5. 노드 그리기 헬퍼 ────────────────────────────────────────────────────
def draw_card(col_idx, row_idx, title, lines, col, tinted=False):
    x, w, _, _ = COLS[col_idx]
    y = NODE_YS[row_idx]
    cx = x + w // 2
    if tinted:
        d.tone(x, y, w, NODE_H, col, r=6, op="14", sw=1.2)
    else:
        d.box(x, y, w, NODE_H, PAPER2, col, 1.0, r=6)
    is_ko_t = _has_kr(title)
    if len(lines) == 1:
        d.t(cx, y + 46, title, 13, col if tinted else INK, KR if is_ko_t else MONO, "middle", 700)
        s0, c0, m0 = lines[0]
        d.t(cx, y + 72, s0, 12 if m0 else 13, c0, MONO if m0 else KR, "middle", 500)
    else:
        d.t(cx, y + 32, title, 13, col if tinted else INK, KR if is_ko_t else MONO, "middle", 700)
        s0, c0, m0 = lines[0]
        s1, c1, m1 = lines[1]
        d.t(cx, y + 60, s0, 12 if m0 else 13, c0, MONO if m0 else KR, "middle", 500)
        d.t(cx, y + 84, s1, 12 if m1 else 13, c1, MONO if m1 else KR, "middle", 500)


def draw_sub_card(row_idx, slot, title, sub, col, sub_col=MUTED, sub_mono=False):
    x, w, _, _ = COLS[3]
    y = NODE_YS[row_idx] + slot * (SUB_H + SUB_GAP)
    cx = x + w // 2
    d.tone(x, y, w, SUB_H, col, r=6, op="14", sw=1.2)
    is_ko_t = _has_kr(title)
    d.t(cx, y + 21, title, 13, col, KR if is_ko_t else MONO, "middle", 700)
    d.t(cx, y + 41, sub, 12 if sub_mono else 13, sub_col, MONO if sub_mono else KR, "middle", 500)


# Col 0: 진입 · 사건
draw_card(0, 0, "mount -t nfs", [("호스트:/경로", MUTED, False)], INFO)
draw_card(0, 1, "서버 응답 중단", [("망 단절 · 재부팅", WARN, False)], WARN, tinted=True)
draw_card(0, 2, "서버 경로 변경", [("mv 대 재생성", BAD, False)], BAD, tinted=True)

# Col 1: 위임 · 재전송
draw_card(1, 0, "헬퍼 조회 · 위임", [("/sbin/mount.nfs", INK, True), ("주소 · 옵션 전처리", MUTED, False)], INFO)
draw_card(1, 1, "RPC 재전송 대기", [("timeo=600 (60초)", INK, False), ("TCP retrans=2", MUTED, True)], WARN)
draw_card(1, 2, "구 핸들 재전송", [("fsid · inode · gen", INK, True), ("캐시 핸들 사용", MUTED, False)], BAD)

# Col 2: 단일 Focal 노드 (커널 · 핸들 판정, 3개 트랙 수렴)
FX, FW, _, _ = COLS[2]
FY = NODE_YS[0]
FH = (NODE_YS[2] + NODE_H) - NODE_YS[0]  # 384
FCX = FX + FW // 2
d.tone(FX, FY, FW, FH, ACC, r=8, op="14", sw=1.6)

d.t(FCX, MID_YS[0] - 12, "커널 mount(2)", 13, INK, KR, "middle", 600)
d.t(FCX, MID_YS[0] + 12, "헬퍼 경유 vs 직통", 13, MUTED, KR, "middle", 400)

d.t(FCX, MID_YS[1] - 24, "커널 · 핸들 판정", 14, ACC, KR, "middle", 700)
d.t(FCX, MID_YS[1] + 0,  "hard vs soft 분기", 13, INK, KR, "middle", 600)
d.t(FCX, MID_YS[1] + 24, "정합성 대 응답성", 13, MUTED, KR, "middle", 400)

d.t(FCX, MID_YS[2] - 12, "fh_verify 대조", 13, INK, KR, "middle", 600)
d.t(FCX, MID_YS[2] + 12, "inode · gen 일치 확인", 13, MUTED, KR, "middle", 400)

# Col 3: 분기 결과 · 복구
draw_sub_card(0, 0, "마운트 성공", "vers=4.1 · findmnt 확인", OK, MUTED)
draw_sub_card(0, 1, "헬퍼 누락 오류", "nfs-common 설치 필요", BAD, MUTED)

draw_sub_card(1, 0, "hard: TASK_KILLABLE 대기", "ps D · load 상승 · SIGKILL 가능", WARN, MUTED)
draw_sub_card(1, 1, "soft: EIO 반환", "조용한 데이터 손상 위험", BAD, MUTED)

draw_sub_card(2, 0, "mv 이동: 정상 지속", "inode 유지 · no_subtree_check", OK, MUTED)
draw_sub_card(2, 1, "재생성: ESTALE 반환", "umount 후 재마운트 복구", BAD, MUTED)

# ── 6. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("마운트 경로", INFO),
        ("대기 · 재전송", WARN),
        ("커널 · 핸들 판정 (강조)", ACC),
        ("정상 · 지속", OK),
        ("오류 · 손상 위험", BAD),
    ],
)

out = d.save("02-01.mount-helper-and-failure.svg")
print("saved:", out)

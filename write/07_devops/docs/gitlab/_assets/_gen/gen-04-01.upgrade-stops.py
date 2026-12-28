#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
# 04-01 §2 필수 정지점 체인(17.8.5 -> 19.7.z GA)과 정지점별 4단계 통과 게이트
"""04-01 다단계 업그레이드 정지점 체인과 단계별 게이트 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-01.upgrade-stops.py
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
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


W = 960

# 상단 존: 공식 Upgrade Path 필수 정지점 체인 (2행 × 5열, 모든 좌표 4의 배수)
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 912, 236
COL5_X = [44, 224, 404, 584, 764]  # stride=180, w=152, gap=28
BOX5_W, BOX5_H = 152, 60
R1_Y = 140
MID_RAIL_Y = 224
R2_Y = 248

# 하단 존: 각 정지점에서 반복하는 4단계 검증 게이트 (진입 전 + 조건부 PG + 4단계 + 하단 분기)
Z2_X, Z2_Y, Z2_W, Z2_H = 24, 352, 912, 352
COL4_X = [48, 272, 496, 720]  # stride=224, w=192, gap=32
BOX4_W, BOX4_H = 192, 80
PRE_Y, PRE_H = 396, 52
S_Y = 492
OUT_Y, OUT_H = 632, 52

LEG_Y = 720
H = LEG_Y + 48  # 768 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def draw_zone_box(d, x, y, w, h, label):
    """dd-lint text-box advice 를 피하도록 라벨을 존 상자 안쪽 상단에 배치한다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 16, y + 24, label, 13, MUTED, KR, "start", 600)


def draw_stop(d, x, y, ver, sub, color):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX5_W}" height="{BOX5_H}" rx="6" fill="{PAPER}"/>')
    d.tone(x, y, BOX5_W, BOX5_H, color, 6, "14", 1.2)
    cx = x + BOX5_W // 2
    t_col = color if color in (WARN, OK) else INK
    d.t(cx, y + 25, ver, 14, t_col, MONO, "middle", 600)
    d.t(cx, y + 46, sub, 13, MUTED, KR if is_kr(sub) else MONO, "middle", 400)


def draw_gate(d, x, y, title, cmd, sub, color, focal=False):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BOX4_W}" height="{BOX4_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, BOX4_W, BOX4_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, BOX4_W, BOX4_H, color, 6, "12", 1.1)
    cx = x + BOX4_W // 2
    t_col = ACC if focal else INK
    d.t(cx, y + 25, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 47, cmd, 11.5, INK if focal else MUTED, MONO, "middle", 500 if focal else 400)
    sub_sz = 13 if is_kr(sub) else 11.5
    d.t(cx, y + 68, sub, sub_sz, ACC if focal else MUTED, KR if is_kr(sub) else MONO, "middle", 400)


d = D13(
    W,
    H,
    "GITLAB · UPGRADE PATH STOPS & GATES",
    "다단계 필수 정지점 경로와 단계별 통과 게이트",
    "GitLab 17.8.5 에서 19.7.z(GA)까지 공식 필수 정지점(x.2·x.5·x.8·x.11)을 순서대로 거치며, "
    "진입 전 사전 백업·시크릿 점검·현재 BBM 완료 확인 뒤 패키지 교체(단일 노드 17.11·18.11 자동 PG 전환 포함), "
    "일반·배포 후 스키마 마이그레이션과 파티션 ANALYZE, 배치 백그라운드 마이그레이션(BBM) 완료 검증, "
    "매 정지점 gitlab:check 상태 점검을 모두 통과해야 다음 정지점으로 넘어가는 절차",
    lead="필수 정지점마다 1~4 게이트를 통과해야 다음 버전으로 넘어갈 수 있습니다",
)

# 1. 두 영역 존 (라벨을 상자 안쪽에 배치해 테두리 겹침 제거)
draw_zone_box(d, Z1_X, Z1_Y, Z1_W, Z1_H, "시작: 17.8.5 → 19.7.z 정지점 (.z=최신 패치)")
draw_zone_box(d, Z2_X, Z2_Y, Z2_W, Z2_H, "정지점 1회마다 반복하는 4단계 게이트")

# 2. 상단 체인 연결선 (전부 직각, 짧은 화살표 균일 길이 유지)
r1_mid = R1_Y + BOX5_H // 2
r2_mid = R2_Y + BOX5_H // 2

for i in range(4):
    d.arrow([(COL5_X[i] + BOX5_W, r1_mid), (COL5_X[i + 1] - 2, r1_mid)], INFO, "info", 1.4)

src_cx = COL5_X[4] + BOX5_W // 2  # 840
dst_cx = COL5_X[0] + BOX5_W // 2  # 120
d.line(src_cx, R1_Y + BOX5_H, src_cx, MID_RAIL_Y, INFO, 1.4)
d.line(src_cx, MID_RAIL_Y, dst_cx, MID_RAIL_Y, INFO, 1.4)
d.arrow([(dst_cx, MID_RAIL_Y), (dst_cx, R2_Y - 2)], INFO, "info", 1.4)

for i in range(4):
    col = OK if i == 3 else INFO
    mk = "ok" if i == 3 else "info"
    d.arrow([(COL5_X[i] + BOX5_W, r2_mid), (COL5_X[i + 1] - 2, r2_mid)], col, mk, 1.4)

# 3. 상단 10개 정지점 카드
row1 = [
    ("17.8.5", "현재 (결함 확인)", INFO),
    ("17.8.7", "필수 정지점", INFO),
    ("17.11.7", "정지점 · PG 16", WARN),
    ("18.2.z", "PG 16 필수(18.0+)", INFO),
    ("18.5.z", "필수 정지점", INFO),
]
row2 = [
    ("18.8.z", "필수 정지점", INFO),
    ("18.11.z", "정지점 · PG 17", WARN),
    ("19.2.z", "PG 17 필수(19.0+)", INFO),
    ("19.5.z", "필수 정지점", INFO),
    ("19.7.z", "목표 (19.7 GA)", OK),
]
for i, (ver, sub, col) in enumerate(row1):
    draw_stop(d, COL5_X[i], R1_Y, ver, sub, col)
for i, (ver, sub, col) in enumerate(row2):
    draw_stop(d, COL5_X[i], R2_Y, ver, sub, col)

# 4. 하단 4단계 게이트 연결선 (노드보다 먼저 그려 z-order 유지)
s_mid = S_Y + BOX4_H // 2  # 532
cx0 = COL4_X[0] + BOX4_W // 2  # 144
cx2 = COL4_X[2] + BOX4_W // 2  # 592
cx3 = COL4_X[3] + BOX4_W // 2  # 816

# 가로 게이트 연결: 1->2(INFO), 2->3(ACC focal-in), 3->4(INFO)
d.arrow([(COL4_X[0] + BOX4_W, s_mid), (COL4_X[1] - 2, s_mid)], INFO, "info", 1.5)
d.arrow([(COL4_X[1] + BOX4_W, s_mid), (COL4_X[2] - 2, s_mid)], ACC, "acc", 1.6)
d.arrow([(COL4_X[2] + BOX4_W, s_mid), (COL4_X[3] - 2, s_mid)], INFO, "info", 1.5)

# 사전 준비 -> Step 1 진입 전 필수 (위->아래 점선 화살표)
d.arrow([(cx0, PRE_Y + PRE_H), (cx0, S_Y - 2)], INFO, "info", 1.3, dash="4 3")
d.t(cx0 + 12, PRE_Y + PRE_H + 28, "진입 전 필수", 13, MUTED, KR, "start", 400)

# Step 3 -> 미완료 차단 (BAD)
d.arrow([(cx2, S_Y + BOX4_H), (cx2, OUT_Y - 2)], BAD, "bad", 1.5)
d.t(cx2 - 12, S_Y + BOX4_H + 34, "완료 외 상태", 13, BAD, KR, "end", 600)

# Step 4 -> 점검 실패 차단 (BAD, 직각 3단 꺾임)
FAIL_X, FAIL_W = 460, 236
d.arrow([(756, S_Y + BOX4_H), (756, 608), (664, 608), (664, OUT_Y - 2)], BAD, "bad", 1.5)
d.t(710, 596, "점검 실패", 13, BAD, KR, "middle", 600)

# Step 4 -> 다음 정지점 통과 (OK)
d.arrow([(832, S_Y + BOX4_H), (832, OUT_Y - 2)], OK, "ok", 1.5)
d.t(844, S_Y + BOX4_H + 34, "체크 통과", 13, OK, KR, "start", 600)

# 5. 하단 상단행: 진입 전 사전 준비 (전폭 단일 배너)
d.box(COL4_X[0], PRE_Y, 864, PRE_H, PAPER2, RULE, 1.0, 6)
d.t(COL4_X[0] + 432, PRE_Y + 22, "사전: 현재 BBM · backup · backup-etc · secrets", 13, INK, KR, "middle", 600)
d.t(COL4_X[0] + 432, PRE_Y + 42, "스냅샷 롤백 시 정지 후 스냅샷 · Support 밖", 13, MUTED, KR, "middle")

# 6. 하단 중간행: 4단계 게이트 노드 (PG 자동 전환은 1단계, 파티션 ANALYZE 는 2단계 뒤)
draw_gate(d, COL4_X[0], S_Y, "1 패키지·이미지 교체", "apt · compose · helm", "17.11·18.11 PG 전환", INFO)
draw_gate(d, COL4_X[1], S_Y, "2 스키마 마이그레이션", "reconfigure · migrate", "일반·배포 후 · ANALYZE", INFO)
draw_gate(d, COL4_X[2], S_Y, "3 BBM 완료 검증", "background_migrations", "finished · finalized", ACC, focal=True)
draw_gate(d, COL4_X[3], S_Y, "4 상태 점검", "gitlab:check", "매 정지점 필수 확인", INFO)

# 7. 하단 결과행: 조건부 PG 안내(WARN) + 진입 차단(BAD) + 다음 정지점 이동(OK)
PG_X, PG_W = COL4_X[0], 388
d.o.append(f'<rect x="{PG_X}" y="{OUT_Y}" width="{PG_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(PG_X, OUT_Y, PG_W, OUT_H, WARN, 6, "14", 1.2)
d.t(PG_X + PG_W // 2, OUT_Y + 22, "조건부 PG (17.11·18.11 단일 노드)", 13, WARN, KR, "middle", 600)
d.t(PG_X + PG_W // 2, OUT_Y + 42, "1단계 PG 전환 · 2단계 뒤 ANALYZE", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{FAIL_X}" y="{OUT_Y}" width="{FAIL_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(FAIL_X, OUT_Y, FAIL_W, OUT_H, BAD, 6, "14", 1.2)
d.t(FAIL_X + FAIL_W // 2, OUT_Y + 22, "다음 정지점 진입 차단", 13, BAD, KR, "middle", 600)
d.t(FAIL_X + FAIL_W // 2, OUT_Y + 42, "BBM 대기 · 점검 오류 해결", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{COL4_X[3]}" y="{OUT_Y}" width="{BOX4_W}" height="{OUT_H}" rx="6" fill="{PAPER}"/>')
d.tone(COL4_X[3], OUT_Y, BOX4_W, OUT_H, OK, 6, "14", 1.2)
d.t(cx3, OUT_Y + 22, "다음 정지점으로 이동", 13, OK, KR, "middle", 600)
d.t(cx3, OUT_Y + 42, "19.7.z 까지 반복", 13, MUTED, KR, "middle")

# 8. 범례
d.legend(
    LEG_Y,
    [
        ("정지점·기본 절차", INFO),
        ("BBM 완료 게이트", ACC),
        ("조건부 PG 전환", WARN),
        ("진입 차단", BAD),
        ("목표·통과", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "04-01.upgrade-stops.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

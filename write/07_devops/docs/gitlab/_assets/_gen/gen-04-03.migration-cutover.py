#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-swimlane
# 04-03 §2 GitLab 구 환경에서 신 환경(새 서버·Helm)으로의 6단계 데이터 이관과 컷오버 순서
"""04-03 GitLab 서버·배포 형태 이관 컷오버 흐름 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-03.migration-cutover.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W = 1000
LANE_X0 = 12
LANE_X1 = W - 48  # 952 — D.legend 구분선(12..W-48)과 정확히 정렬
LABEL_X1 = 108
LABEL_CX = 60

COL_W = 148
COL_GAP = 20
COL_X0 = 120
COLS = [COL_X0 + i * (COL_W + COL_GAP) for i in range(5)]  # 120, 288, 456, 624, 792 -> right=940 (< 952)

START_Y = 104
Y_L0 = 120
H_L0 = 152
Y_L1 = Y_L0 + H_L0  # 272
H_L1 = 140          # 상단 tar·키 전송(28px) 및 하단 키 선배치(28px) 여백 확보
Y_L2 = Y_L1 + H_L1  # 412
H_L2 = 172          # 4번 상자 4개 보조 줄(수신메일 off 포함) 수용 여백
Y_BOT = Y_L2 + H_L2  # 584

LEG_Y = Y_BOT + 20  # 604
H = LEG_Y + 48      # 652 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0

BOX_H = 92
BOX_L1_H = 84
BOX_L2_H = 112
BOX_L0_Y = Y_L0 + 44  # 164 (상단 배지 공간 44px)
BOX_L1_Y = Y_L1 + 28  # 300 (상단 28px, 하단 384, Y_L2=412 까지 28px 여백)
BOX_L2_Y = Y_L2 + 44  # 456 (상단 배지 공간 44px)


def col_cx(idx):
    return COLS[idx] + COL_W // 2


def draw_badge(d, col_idx, box_y, num, color):
    # 6단계 모두 카드 좌상단 바깥으로 일괄 통일 (세로 화살표 중앙 진입과 충돌 방지)
    cx = COLS[col_idx] + 16
    cy = box_y - 16
    r = 10
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{color}" stroke-width="1.4"/>')
    d.t(cx, cy + 4, str(num), 11, color, MONO, "middle", 700)


def draw_node(d, col_idx, y, title, sub1, sub2, color, focal=False, sub1_kr=False, sub2_kr=True, sub3=None, sub3_kr=True, sub4=None, sub4_kr=True, box_h=BOX_H):
    x = COLS[col_idx]
    cx = col_cx(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{COL_W}" height="{box_h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, COL_W, box_h, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, COL_W, box_h, color, 6, "12", 1.1)
    t_col = ACC if focal else (WARN if color == WARN else INK)
    s1_size = 13 if sub1_kr else 11
    s2_size = 13 if sub2_kr else 11
    if sub3 is None:
        d.t(cx, y + 23, title, 13, t_col, KR, "middle", 600)
        d.t(cx, y + 45, sub1, s1_size, MUTED, KR if sub1_kr else MONO, "middle", 400)
        d.t(cx, y + 65, sub2, s2_size, MUTED, KR if sub2_kr else MONO, "middle", 400)
    elif sub4 is None:
        s3_size = 13 if sub3_kr else 11
        y_top = 27 if box_h >= 112 else 21
        y_step = 22 if box_h >= 112 else (19 if box_h <= 84 else 20)
        d.t(cx, y + y_top, title, 13, t_col, KR, "middle", 600)
        d.t(cx, y + y_top + y_step, sub1, s1_size, MUTED, KR if sub1_kr else MONO, "middle", 400)
        d.t(cx, y + y_top + y_step * 2, sub2, s2_size, MUTED, KR if sub2_kr else MONO, "middle", 400)
        d.t(cx, y + y_top + y_step * 3, sub3, s3_size, MUTED, KR if sub3_kr else MONO, "middle", 400)
    else:
        s3_size = 13 if sub3_kr else 11
        s4_size = 13 if sub4_kr else 11
        d.t(cx, y + 21, title, 13, t_col, KR, "middle", 600)
        d.t(cx, y + 40, sub1, s1_size, MUTED, KR if sub1_kr else MONO, "middle", 400)
        d.t(cx, y + 59, sub2, s2_size, MUTED, KR if sub2_kr else MONO, "middle", 400)
        d.t(cx, y + 78, sub3, s3_size, MUTED, KR if sub3_kr else MONO, "middle", 400)
        d.t(cx, y + 98, sub4, s4_size, MUTED, KR if sub4_kr else MONO, "middle", 400)


d = D(
    W,
    H,
    "GITLAB · SERVER & PLATFORM MIGRATION CUTOVER",
    "GitLab 서버·배포 형태 이관 컷오버 6단계",
    "구 환경(Omnibus·Docker), 전송·공유 저장소, 신 환경(새 서버·Helm) 3레인에서 동일 버전 준비, 503 차단·Cron 중지·큐 0 소진 후 redis-cli save 및 서비스 중지(패키지·Docker는 백업용 PG·Gitaly만 기동), 백업·키 추출, 키 선배치 및 reconfigure, 데이터 복원(패키지·Docker는 PG·Gitaly 유지 및 puma·sidekiq 중지), ANALYZE와 check·doctor 및 Cron Enable All·스모크 후 DNS·LB 전환 및 503 차단 해제까지 실행하는 순서",
    lead="503 차단·Cron 중지·큐 0 뒤 키 선배치·reconfigure·복원·검증·Cron 재개·DNS 전환·503 해제 순으로 컷오버합니다",
)

# 시작 트리거 (Lane 0 Col 0 상단과 정렬)
d.t(COL_X0, START_Y, "시작: 구·신 환경 버전·에디션 일치 확인", 13, INFO, KR, "start", 600)

# 1. 레인 배경과 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리, 좌우 폭은 12..W-48 로 통일)
for yt, lh, tint in [(Y_L0, H_L0, True), (Y_L1, H_L1, False), (Y_L2, H_L2, True)]:
    if tint:
        d.o.append(f'<rect x="{LANE_X0}" y="{yt}" width="{LANE_X1 - LANE_X0}" height="{lh}" fill="#F5F5F305"/>')
    d.line(LANE_X0, yt, LANE_X1, yt, RULE, 1.0)
d.line(LANE_X0, Y_BOT, LANE_X1, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 64, "구 환경", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 84, "Omnibus", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L0 + 102, "Docker", 11, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 52, "전송 · 공유", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 72, "SCP · S3", 11, MUTED, MONO, "middle")
d.t(LABEL_CX, Y_L1 + 92, "저장소", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L2 + 74, "신 환경", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L2 + 96, "새 서버", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L2 + 114, "Helm (CNG)", 11, MUTED, MONO, "middle")

# 3. 직각 화살표 (노드보다 먼저 그려 z-order 유지)
y0_mid = BOX_L0_Y + BOX_H // 2  # 210
y2_mid = BOX_L2_Y + BOX_L2_H // 2  # 512
cx2 = col_cx(2)

# 1 -> 2 (Col 0 -> Col 1, Lane 0, 길이 18px)
d.arrow([(COLS[0] + COL_W, y0_mid), (COLS[1] - 2, y0_mid)], WARN, "warn", 1.5)

# 2 -> 3 (Col 1 -> Col 2, Lane 0, 길이 18px)
d.arrow([(COLS[1] + COL_W, y0_mid), (COLS[2] - 2, y0_mid)], INFO, "info", 1.5)

# 3 하강: Col 2 Lane 0 -> Col 2 Lane 1 (백업·키 전송)
d.arrow([(cx2, BOX_L0_Y + BOX_H), (cx2, BOX_L1_Y - 2)], WARN, "warn", 1.5)
d.t(cx2 + 12, Y_L1 + 18, "tar · 키 전송", 13, WARN, KR, "start", 600)

# 4 하강 (핵심 인계 ACC): Col 2 Lane 1 -> Col 2 Lane 2 (라벨을 Lane 1 하단 여백에 배치해 배지 4·5와 완전 분리)
d.arrow([(cx2, BOX_L1_Y + BOX_L1_H), (cx2, BOX_L2_Y - 2)], ACC, "acc", 1.7)
d.t(cx2 + 12, Y_L2 - 10, "키 선배치 필수", 13, ACC, KR, "start", 600)

# 4 -> 5 (Col 2 -> Col 3, Lane 2, 길이 18px)
d.arrow([(COLS[2] + COL_W, y2_mid), (COLS[3] - 2, y2_mid)], OK, "ok", 1.5)

# 5 -> 6 (Col 3 -> Col 4, Lane 2, 길이 18px)
d.arrow([(COLS[3] + COL_W, y2_mid), (COLS[4] - 2, y2_mid)], OK, "ok", 1.5)

# 4. 노드 카드 및 통일된 좌상단 번호 배지 (1~6)
# Lane 0 (구 환경)
draw_node(d, 0, BOX_L0_Y, "동일 버전·동기화", "CE·EE · SSH 키", "사전 리허설", INFO, sub1_kr=True, sub2_kr=True)
draw_badge(d, 0, BOX_L0_Y, 1, INFO)

draw_node(d, 1, BOX_L0_Y, "쓰기 차단·중지", "503·Cron 중지", "큐 0 · redis save", WARN, sub1_kr=True, sub2_kr=True, sub3="PG·Gitaly(패키지)", sub3_kr=True)
draw_badge(d, 1, BOX_L0_Y, 2, WARN)

draw_node(d, 2, BOX_L0_Y, "백업·키 추출", "gitlab-backup", "backup-etc (키)", INFO, sub1_kr=False, sub2_kr=True, sub3="dump.rdb(패키지)", sub3_kr=True)
draw_badge(d, 2, BOX_L0_Y, 3, INFO)

# Lane 1 (전송 · 공유 저장소)
draw_node(d, 2, BOX_L1_Y, "이관 산출물", "*.tar · keys", "dump.rdb · rb", WARN, sub1_kr=False, sub2_kr=False, sub3="(패키지·Docker)", sub3_kr=True, box_h=BOX_L1_H)

# Lane 2 (신 환경)
draw_node(d, 2, BOX_L2_Y, "키 배치·재구성", "secrets · Secret", "신 수신메일 off", ACC, focal=True, sub1_kr=False, sub2_kr=True, sub3="reconfigure·재기동", sub3_kr=True, sub4="dump 복사(패키지)", sub4_kr=True, box_h=BOX_L2_H)
draw_badge(d, 2, BOX_L2_Y, 4, ACC)

draw_node(d, 3, BOX_L2_Y, "데이터 복원", "PG·Gitaly 유지", "puma·sidekiq 중지", OK, sub1_kr=True, sub2_kr=True, sub3="backup-utility", sub3_kr=False, box_h=BOX_L2_H)
draw_badge(d, 3, BOX_L2_Y, 5, OK)

draw_node(d, 4, BOX_L2_Y, "검증·DNS 컷오버", "ANALYZE→check", "Cron Enable→스모크", OK, sub1_kr=False, sub2_kr=True, sub3="DNS→503 해제", sub3_kr=True, box_h=BOX_L2_H)
draw_badge(d, 4, BOX_L2_Y, 6, OK)

# 5. 범례 (dd.py 고정 11px 유지)
d.legend(
    LEG_Y,
    [
        ("사전·추출 단계", INFO),
        ("쓰기 중지·전송", WARN),
        ("키 선배치 (핵심)", ACC),
        ("복원·컷오버", OK),
    ],
)

out_path = ASSETS / "04-03.migration-cutover.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

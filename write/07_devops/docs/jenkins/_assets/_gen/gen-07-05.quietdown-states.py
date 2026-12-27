# 타입 스펙: type-state
# 07-05 §3 quietDown 전환 뒤 신규 큐 차단·Freestyle 완료·Pipeline node 블록 정지(Executor 점유)·재기동 소멸 상태 전이
"""07-05 quietDown 상태 전이와 빌드·재기동 분기 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.quietdown-states.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    INK,
    MUTED,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)

W, H = 960, 528

d = D(
    W,
    H,
    "JENKINS · QUIETDOWN STATE LIFECYCLE",
    "quietDown 호출 전후 빌드·Executor 상태 전이와 재기동 해제",
    "정상 운영 상태에서 POST /quietDown 으로 종료 준비 모드(transient 메모리 상태)에 진입한 뒤, "
    "Freestyle 완료 후 busyExecutors=0 유휴 백업과 cancelQuietDown 복귀, Pipeline node 블록의 step 경계 일시 정지 및 "
    "Executor 점유(대기 해소 불가), Controller 정지 후 Cold 백업 및 재기동(cancelQuietDown 미경유 · transient 자동 해제) 복귀 상태 전이도",
    lead="Freestyle 만 완료 대기로 유휴 전환되며, 멈춘 Pipeline 은 Cold 정지 뒤 재기동(transient 자동 해제)으로 복귀합니다",
)

# 좌표 규격 (모두 4의 배수)
# 상단 주 레일 (정상 운영 -> quietDown 활성 -> 유휴 백업)
TOP_Y = 156
TOP_H = 80
TOP_CY = TOP_Y + TOP_H // 2  # 196

S1X, S1W = 76, 176  # 76..252, cx=164
S2X, S2W = 376, 208  # 376..584, cx=480
S3X, S3W = 720, 212  # 720..932, cx=826

S1CX = S1X + S1W // 2  # 164
S2CX = S2X + S2W // 2  # 480
S3CX = S3X + S3W // 2  # 826

# 하단 분기 레일 (재기동 소멸 vs Pipeline node 정지 focal vs Cold 백업·재기동)
BOT_Y = 324
BOT_H = 88
BOT_CY = BOT_Y + BOT_H // 2  # 368

R_X, R_W = 48, 204  # 48..252, cx=150
R_CX = R_X + R_W // 2  # 150

P_X, P_W = 324, 272  # 324..596, cx=460
P_CX = P_X + P_W // 2  # 460

C_X, C_W = 720, 212  # 720..932, cx=826
C_CX = C_X + C_W // 2  # 826

RET_Y = 112
COLD_RET_Y = 444
LEG_Y = 476


def draw_state(x, y, w, h, title, sub1, sub2, color, focal=False, sub1_kr=False, sub2_kr=True):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 8, "1C", 1.6)
        tc = ACC
    else:
        d.tone(x, y, w, h, color, 8, "14", 1.3)
        tc = color
    d.t(cx, y + 26, title, 14, tc, KR, "middle", 600)
    d.t(cx, y + 50, sub1, 13 if sub1_kr else 11.5, INK, KR if sub1_kr else MONO, "middle", 500)
    d.t(cx, y + 72, sub2, 13 if sub2_kr else 11, MUTED, KR if sub2_kr else MONO, "middle", 400)


# ── 1. 전이 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각) ──
# 시작 점 -> 정상 운영
d.o.append(f'<circle cx="24" cy="{TOP_CY}" r="6" fill="{INK}"/>')
d.arrow([(30, TOP_CY), (S1X - 2, TOP_CY)], INFO, "info", 1.5)

# 1) 정상 운영 -> quietDown 활성
d.arrow([(S1X + S1W, TOP_CY), (S2X - 2, TOP_CY)], WARN, "warn", 1.5)
d.t((S1X + S1W + S2X) // 2, TOP_CY - 12, "1 POST /quietDown", 11, WARN, MONO, "middle", 600)
d.t((S1X + S1W + S2X) // 2, TOP_CY + 20, "신규 큐 차단", 13, MUTED, KR, "middle")

# 2) quietDown 활성 -> 유휴 백업 (Freestyle 완료)
d.arrow([(S2X + S2W, TOP_CY), (S3X - 2, TOP_CY)], OK, "ok", 1.5)
d.t((S2X + S2W + S3X) // 2, TOP_CY - 12, "2 Freestyle 완료", 13, OK, KR, "middle", 600)
d.t((S2X + S2W + S3X) // 2, TOP_CY + 20, "busyExecutors=0", 11, MUTED, MONO, "middle")

# 3) 유휴 백업 -> 정상 운영 (상단 복귀 경로: cancelQuietDown)
d.arrow([(S3CX, TOP_Y), (S3CX, RET_Y), (S1CX, RET_Y), (S1CX, TOP_Y - 2)], OK, "ok", 1.4)
d.t((S1CX + S3CX) // 2, RET_Y - 10, "3 POST /cancelQuietDown · 운영 복귀", 13, OK, KR, "middle", 600)

# 4a) quietDown 활성 -> Pipeline node 블록 일시 정지 (focal 경로)
PIPE_X = P_CX + 20  # 480 (S2 중앙선과 일치)
d.arrow([(PIPE_X, TOP_Y + TOP_H), (PIPE_X, BOT_Y - 2)], ACC, "acc", 1.6)
d.t(PIPE_X + 12, 280, "Pipeline step 경계", 13, ACC, KR, "start", 600)

# 4b) Pipeline 정지 -> Cold 백업·재기동 (cancelQuietDown 미경유)
d.arrow([(P_X + P_W, BOT_CY), (C_X - 2, BOT_CY)], WARN, "warn", 1.4)
d.t((P_X + P_W + C_X) // 2, BOT_CY - 12, "Controller 정지", 13, WARN, KR, "middle", 600)
d.t((P_X + P_W + C_X) // 2, BOT_CY + 22, "Cold 전환", 13, MUTED, KR, "middle")

# 4c) Cold 백업·재기동 -> 재기동(Restart) (POST /cancelQuietDown 생략 · transient 자동 해제)
d.arrow([(C_CX, BOT_Y + BOT_H), (C_CX, COLD_RET_Y), (R_CX, COLD_RET_Y), (R_CX, BOT_Y + BOT_H + 2)], BAD, "bad", 1.4, "5 3")
d.t((R_CX + C_CX) // 2, COLD_RET_Y - 10, "재기동 복귀 · POST /cancelQuietDown 생략", 12, BAD, KR, "middle", 600)

# 5a) quietDown 활성 -> 재기동 (transient 소멸)
RST_OUT_X = S2X + 44  # 420
RST_IN_X = R_X + R_W - 40  # 212
d.arrow([(RST_OUT_X, TOP_Y + TOP_H), (RST_OUT_X, 276), (RST_IN_X, 276), (RST_IN_X, BOT_Y - 2)], BAD, "bad", 1.4, "5 3")
d.t(316, 266, "Controller 재기동", 13, BAD, KR, "middle", 600)

# 5b) 재기동 -> 정상 운영 (자동 해제)
RST_UP_X = S1X + 44  # 120
d.arrow([(RST_UP_X, BOT_Y), (RST_UP_X, TOP_Y + TOP_H + 2)], BAD, "bad", 1.5)
d.t(RST_UP_X + 10, 286, "자동 해제", 13, BAD, KR, "start", 600)

# ── 2. 상태 노드 6개 ──
draw_state(S1X, TOP_Y, S1W, TOP_H, "정상 운영", "quietingDown=false", "신규 빌드 수락", INFO)
draw_state(S2X, TOP_Y, S2W, TOP_H, "quietDown 활성", "transient 메모리 상태", "신규 큐 차단 · 기존 실행", WARN, sub1_kr=True)
draw_state(S3X, TOP_Y, S3W, TOP_H, "유휴 상태 · 백업", "busyExecutors = 0", "tar · Snapshot 안전 실행", OK)

draw_state(
    P_X,
    BOT_Y,
    P_W,
    BOT_H,
    "Pipeline 정지 (node 점유)",
    "busyExecutors != 0 유지",
    "-block 조기 종료 · 대기 해소 불가",
    ACC,
    focal=True,
    sub1_kr=True,
)
draw_state(
    C_X,
    BOT_Y,
    C_W,
    BOT_H,
    "Cold 백업 · 재기동",
    "stop → 백업 → start",
    "transient 자동 해제",
    OK,
    sub1_kr=False,
)
draw_state(
    R_X,
    BOT_Y,
    R_W,
    BOT_H,
    "재기동 (Restart)",
    "transient 자동 소멸",
    "cron · pollSCM 즉시 재개",
    BAD,
    sub1_kr=True,
)

# ── 3. 범례 ──
d.legend(
    LEG_Y,
    [
        ("정상 운영", INFO),
        ("종료 준비 · 조치", WARN),
        ("node 슬롯 점유 주의", ACC),
        ("안전 백업 · 복귀", OK),
        ("재기동 자동 해제", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.quietdown-states.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

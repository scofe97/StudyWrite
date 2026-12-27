# 02-01 §2 격리 스펙트럼 — 일반 컨테이너(runc)·gVisor·Kata Containers·전통 VM 4구간 대조.
# 값 출처: 02-01 본문 (runc·호스트 커널 공유·컨테이너 탈출, gVisor Sentry 유저공간 커널, Kata 경량 VM, 전통 VM 게스트 OS).
# 타입 스펙: type-dp-security-matrix — 1차원 4구간 스펙트럼 대조 격자 + 상단 눈금 축(diagram-choose 알려진 공백 대체).
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (W=960, right_pad=48 legend 선과 정렬, 모두 4의 배수)
LEFT_PAD = 16
COMP_COL_W = 144
COMP_ROLE_GAP = 12
ROLE_COL_W = 176
ROLE_COL_GAP = 12
RIGHT_PAD = 48

ROLES = [
    ("일반 컨테이너", "runc"),
    ("gVisor", "유저공간 커널"),
    ("Kata Containers", "경량 VM"),
    ("전통 VM", "게스트 OS"),
]

COMPONENTS = [
    "커널 경계",
    "기동 · 부담",
    "적합 환경",
]

# grid[row][col] = (line1, line2, state) — focal 은 (0, 0) 1곳만
GRID = [
    [
        ("호스트 커널 공유", "탈출 위험", "focal"),
        ("Sentry 가로채기", "유저공간 처리", "warn"),
        ("경량 VM 전용 커널", "하드웨어 격리", "ok"),
        ("풀 게스트 커널", "OS 완전 분리", "ok"),
    ],
    [
        ("초 이하 · 최소", "OS 없음", "ok"),
        ("빠름 · 중간", "가로채기 비용", "warn"),
        ("보통 · 높음", "경량 VM 부팅", "warn"),
        ("수십 초 · 최대", "OS 상주", "bad"),
    ],
    [
        ("신뢰 내부 서비스", "단일 팀 앱", "info"),
        ("경량 샌드박스", "공격 표면 축소", "info"),
        ("강한 샌드박스", "멀티테넌트", "info"),
        ("최고 신뢰 경계", "금융 · 규제", "info"),
    ],
]

N_ROLES = len(ROLES)
N_COMP = len(COMPONENTS)
W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + N_ROLES * ROLE_COL_W + (N_ROLES - 1) * ROLE_COL_GAP + RIGHT_PAD
AXIS_Y = 120
HEADER_Y = 140
HEADER_H = 56
ROW_Y0 = 208
ROW_H = 60
ROW_STRIDE = 68
ROWS_BOTTOM = ROW_Y0 + (N_COMP - 1) * ROW_STRIDE + ROW_H  # 404
LEG_Y = ROWS_BOTTOM + 20                                  # 424
H = LEG_Y + 48                                            # 472
assert W == 960 and W % 4 == 0 and H % 4 == 0
assert H - (LEG_Y + 24) >= 16


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


def role_cx(j):
    return role_x(j) + ROLE_COL_W // 2


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in txt)


d = D(
    W,
    H,
    "KUBERNETES IN ACTION · 02-01 · SPECTRUM",
    "컨테이너와 VM 사이 격리 스펙트럼",
    "일반 컨테이너(runc), gVisor(유저공간 커널 Sentry), Kata Containers(경량 VM), 전통 VM(게스트 OS) "
    "4구간의 커널 경계, 기동·자원 부담, 적합 환경을 가벼움에서 강한 격리 축으로 대조한다.",
    "오른쪽으로 갈수록 커널 경계가 강해지고 공격 표면이 줄어드는 대신 기동·자원 부담이 커집니다",
)

# ── 1. 상단 1차원 눈금 축 (가벼움·빠른 기동 ↔ 강한 격리·낮은 공격 표면) ──
AXIS_X1 = role_x(0)
AXIS_X2 = role_x(N_ROLES - 1) + ROLE_COL_W
d.t(LEFT_PAD + COMP_COL_W // 2, AXIS_Y + 4, "격리 축", 13, SOFT, KR, "middle", 600)
d.t(AXIS_X1, AXIS_Y - 16, "← 가벼움 · 빠른 기동", 13, OK, KR, "start", 600)
d.t(AXIS_X2, AXIS_Y - 16, "강한 격리 · 낮은 공격 표면 →", 13, OK, KR, "end", 600)

# 눈금 바 + 4구간 정점 표시 (셀 간 화살표 없음 — 행렬 §3 규칙 준수)
d.o.append(
    f'<rect x="{AXIS_X1}" y="{AXIS_Y - 2}" width="{AXIS_X2 - AXIS_X1}" height="4" '
    f'rx="2" fill="{RULE}"/>'
)
DOT_COLORS = [ACC, WARN, OK, OK]
for j, dc in enumerate(DOT_COLORS):
    cx = role_cx(j)
    d.o.append(f'<circle cx="{cx}" cy="{AXIS_Y}" r="5" fill="{PAPER}" stroke="{dc}" stroke-width="1.6"/>')

# ── 2. 헤더 행 ────────────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.9, 6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 33, "비교 기준", 13, INK, KR, "middle", 600)

for j, (rname, rsub) in enumerate(ROLES):
    rx = role_x(j)
    cx = role_cx(j)
    d.box(rx, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 1.0, 6)
    d.t(cx, HEADER_Y + 24, rname, 13, INK, KR if has_kr(rname) else MONO, "middle", 600)
    d.t(cx, HEADER_Y + 44, rsub, 13 if has_kr(rsub) else 12, MUTED, KR if has_kr(rsub) else MONO, "middle")

# ── 3. 데이터 행 (상태색 4종 + focal 1곳) ─────────────────────────────────
STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
    "info": INFO,
}

for i, cname in enumerate(COMPONENTS):
    ry = ROW_Y0 + i * ROW_STRIDE
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LEFT_PAD + COMP_COL_W // 2, ry + 35, cname, 13, INK, KR, "middle", 600)

    for j, (l1, l2, st) in enumerate(GRID[i]):
        bx = role_x(j)
        cx = role_cx(j)
        c = STATE_COLOR[st]
        if st == "focal":
            d.tone(bx, ry, ROLE_COL_W, ROW_H, ACC, r=4, op="16", sw=1.4)
            d.t(cx, ry + 24, l1, 13, ACC, KR if has_kr(l1) else MONO, "middle", 600)
            d.t(cx, ry + 46, l2, 13, INK, KR if has_kr(l2) else MONO, "middle")
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.1 if st == "bad" else 0.9
            d.tone(bx, ry, ROLE_COL_W, ROW_H, c, r=4, op=op, sw=sw)
            d.t(cx, ry + 24, l1, 13, c, KR if has_kr(l1) else MONO, "middle", 600)
            d.t(cx, ry + 46, l2, 13, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(
    LEG_Y,
    [
        ("핵심 경계 (커널 공유)", ACC),
        ("유리 (격리·속도)", OK),
        ("중간 절충", WARN),
        ("부담 최대", BAD),
        ("권장 환경", INFO),
    ],
)
d.save("02-01-isolation-spectrum.svg")
print("ok 02-01-isolation-spectrum")

# 타입 스펙: type-flowchart — 좌→우 정방향 2단 흐름도(cgroups v1 기준). 상단 준비 존(1 cgroup 생성 → 2 echo 100000 > memory.limit_in_bytes 4KiB 내림 정렬 98304 → 3 echo 29903 > cgroup.procs 배정)에서 하단 강제 존(4 셸에서 ls 실행·부모 한도 상속 → 5 커널 한도 판정 마름모·swap 미사용/제한 시 OOM → 우측 상단 그대로 실행 / 우측 하단 Killed SIGKILL 137)으로 실제 값이 이동하며 강제되는 과정을 보인다. focal 은 커널 한도 판정 마름모.
# 사실 출처: 노트 §3(mkdir memory/liz), §4(echo 100000 > memory.limit_in_bytes → 98304 4KiB 페이지 내림 정렬, echo 29903 > cgroup.procs, 부모 cgroup 상속으로 ls 실행, swap 미사용/제한 시 OOM Killer SIGKILL 종료 코드 137)
# Layout conventions: W=996, H=604. 100% 좌→우 정방향. 직선 화살표 길이 38~54px 균일(short 0건), 마름모 상·하 꼭짓점에서 바깥으로 18~22px 뻗어 우측 결과 타원으로 진입하는 3점 직각 엘보. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 996, 604


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "FLOWCHART · 03-01 §4",
    "파일 쓰기로 한도와 PID를 기록하고 초과 시 커널이 종료합니다",
    "cgroups v1 기준 좌에서 우로 흐르는 cgroup 설정과 강제 흐름도. "
    "상단 준비 존에서 1단계 mkdir memory/liz 로 예시 그룹을 만들고, 2단계 echo 100000 > memory.limit_in_bytes 를 실행하면 커널이 4KiB 페이지 단위로 내림 정렬해 98304 로 저장하며, "
    "3단계 echo 29903 > cgroup.procs 로 셸을 배정한다. "
    "하단 강제 존에서 4단계 셸 안에서 ls 를 실행하면 부모 소속을 물려받아 같은 한도가 적용되고, 5단계 커널 판정 마름모가 사용량과 98304 한도를 비교해 이내면 그대로 실행, "
    "swap 미사용 또는 swap 상한 병행 상태에서 초과하면 OOM Killer 가 SIGKILL(종료 코드 137)로 초과 프로세스를 종료한다.",
    lead="시작: 셸 PID 29903 격리 (v1 기준). 위(1→2→3)에서 값을 파일에 쓰고, 아래(4→5→결과)에서 커널이 강제합니다.",
)

# ── Band 1: 준비 존 (1 → 2 → 3 좌→우) ──────────────────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 16, 96, 964, 148
d.box(Z1_X, Z1_Y, Z1_W, Z1_H, "#ffffff04", RULE, 1.0, 8)
d.t(32, Z1_Y + 24, "시작: 셸 PID 29903 격리 · 파일 쓰기 3단계 (1 → 2 → 3)", 13, MUTED, KR, "start", 600)

BW, BH = 280, 88
BX = [32, 356, 680]
BY = 140
BCY = BY + BH // 2  # 184

# 상단 직선 화살표 (길이 38px 균일)
for j, lab in enumerate(("한도", "배정")):
    x1, x2 = BX[j] + BW + 2, BX[j + 1] - 4
    d.arrow([(x1, BCY), (x2, BCY)], SOFT, "soft", 1.4)
    d.t((x1 + x2) / 2, BCY - 10, lab, 13, MUTED, KR, "middle", 600)


def step_box(x, y, title, cmd, sub, c=None):
    fit(title, 14, BW - 16)
    fit(cmd, 12, BW - 16)
    fit(sub, 13, BW - 16)
    if c:
        d.tone(x, y, BW, BH, c, 6, "14", 1.1)
    else:
        d.box(x, y, BW, BH)
    d.t(x + BW / 2, y + 26, title, 14, c or INK, KR, "middle", 600)
    d.t(x + BW / 2, y + 50, cmd, 12, INFO, MONO, "middle")
    d.t(x + BW / 2, y + 74, sub, 13, MUTED, kr(sub), "middle")


step_box(BX[0], BY, "1. cgroup 생성 (v1)", "mkdir memory/liz", "예시 그룹 · 커널 파일 생성")
step_box(BX[1], BY, "2. 한도 쓰기 (100000)", "echo 100000 > memory.limit_in_bytes", "되읽기 98304 · 4KiB 내림", INFO)
step_box(BX[2], BY, "3. PID 배정 (29903)", "echo 29903 > cgroup.procs", "98304B 그룹에 셸 편입", INFO)

# ── Band 1 → Band 2 전환 화살표 (길이 38px) ────────────────────────────────
d.arrow([(496, Z1_Y + Z1_H + 2), (496, 284)], SOFT, "soft", 1.4)
d.t(512, 270, "설정 완료 (98304B · PID 29903)", 13, MUTED, KR, "start", 600)

# ── Band 2: 강제 존 (4 → 5 → 결과 좌→우) ──────────────────────────────────
Z2_X, Z2_Y, Z2_W, Z2_H = 16, 288, 964, 252
d.box(Z2_X, Z2_Y, Z2_W, Z2_H, "#ffffff04", RULE, 1.0, 8)
d.t(32, Z2_Y + 24, "강제 적용 · 셸 실행과 커널 판정 (4 → 5 → 결과 · swap 미사용·제한 시)", 13, MUTED, KR, "start", 600)

# 4. ls 실행 (행위 박스)
S4_X, S4_Y, S4_W, S4_H = 32, 380, 208, 88
S4_CY = S4_Y + S4_H // 2  # 424
d.box(S4_X, S4_Y, S4_W, S4_H, r=6)
fit("4. 셸에서 실행", 14, S4_W - 16)
fit("ls (자식 상속)", 13, S4_W - 16)
fit("부모 한도 공유 · 메모리 요청", 13, S4_W - 16)
d.t(S4_X + S4_W / 2, S4_Y + 26, "4. 셸에서 실행", 14, INK, KR, "middle", 600)
d.t(S4_X + S4_W / 2, S4_Y + 50, "ls (자식 상속)", 13, INFO, KR, "middle", 600)
d.t(S4_X + S4_W / 2, S4_Y + 74, "부모 한도 공유 · 메모리 요청", 13, MUTED, KR, "middle")

# 4 → 5 직선 화살표 (길이 54px)
DCX, DCY, DW, DH = 436, 424, 272, 104  # x=300..572, y=372..476
d.arrow([(S4_X + S4_W + 2, S4_CY), (DCX - DW // 2 - 4, DCY)], SOFT, "soft", 1.4)
d.t((S4_X + S4_W + DCX - DW // 2) / 2, S4_CY - 10, "판정", 13, MUTED, KR, "middle", 600)

# 5. 커널 한도 판정 마름모 (focal ACC)
pts = f"{DCX},{DCY - DH // 2} {DCX + DW // 2},{DCY} {DCX},{DCY + DH // 2} {DCX - DW // 2},{DCY}"
d.o.append(f'<polygon points="{pts}" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
d.t(DCX, DCY - 6, "5. 사용량 > 98304B?", 13, ACC, KR, "middle", 600)
d.t(DCX, DCY + 16, "swap 미사용·제한 시 OOM", 13, MUTED, KR, "middle")

# 우측 결과 타원 2개 (rx=20) — 마름모 상(372)·하(476) 꼭짓점에서 각각 바깥쪽으로 뻗어 정렬
OX, OW, OH = 684, 280, 64
OK_Y, BAD_Y = 316, 464
OK_CY, BAD_CY = OK_Y + OH // 2, BAD_Y + OH // 2  # 348 (< 372), 496 (> 476)

# 3점 직각 엘보 화살표
d.arrow([(DCX, DCY - DH // 2 - 2), (DCX, OK_CY), (OX - 4, OK_CY)], OK, "ok", 1.5)
d.t(628, OK_CY - 10, "이내 (통과)", 13, OK, KR, "middle", 600)

d.arrow([(DCX, DCY + DH // 2 + 2), (DCX, BAD_CY), (OX - 4, BAD_CY)], BAD, "bad", 1.5)
d.t(628, BAD_CY - 10, "초과 (OOM)", 13, BAD, KR, "middle", 600)

# 정상 실행 타원 (OK)
d.tone(OX, OK_Y, OW, OH, OK, 20, "14", 1.2)
fit("그대로 실행", 14, OW - 24)
fit("이웃 프로세스 영향 없음", 13, OW - 24)
d.t(OX + OW / 2, OK_Y + 26, "그대로 실행", 14, OK, KR, "middle", 600)
d.t(OX + OW / 2, OK_Y + 48, "이웃 프로세스 영향 없음", 13, MUTED, KR, "middle")

# Killed 타원 (BAD)
d.tone(OX, BAD_Y, OW, OH, BAD, 20, "14", 1.2)
fit("Killed (OOM Killer)", 14, OW - 24)
fit("SIGKILL (137) · 초과 프로세스 종료", 13, OW - 24)
d.t(OX + OW / 2, BAD_Y + 26, "Killed (OOM Killer)", 14, BAD, KR, "middle", 600)
d.t(OX + OW / 2, BAD_Y + 48, "SIGKILL (137) · 초과 프로세스 종료", 13, MUTED, KR, "middle")

d.legend(556, [("파일 쓰기 명령", INFO), ("커널 한도 판정 (핵심)", ACC), ("한도 이내", OK), ("OOM 강제 종료", BAD)])
d.save(str(ASSETS / "03-01.limit-and-assign.svg"))
print("ok 03-01 limit-and-assign")

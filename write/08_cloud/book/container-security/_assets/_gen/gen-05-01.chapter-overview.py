# 타입 스펙: type-architecture — 05-01 전체 개념 지도. §1 부팅·권한 링, §2~3 VMM 자원 분할과 3갈래 병렬 배치(Type 1·Type 2·KVM+QEMU), §4 트랩앤에뮬레이트와 세 해법, §5~6 격리 근거와 컨테이너 절충을 절별 행으로 분리한다. focal 은 §5 격리 강도와 코드 규모.
# 사실 출처: 노트 §1(BIOS·UEFI·부트로더·커널·Ring 0·3), §2~3(VMM·Type 1·Type 2·KVM·QEMU), §4(트랩앤에뮬레이트·비특권 민감 명령 POPF·SGDT·세 해법), §5(Linux 6.14-rc1 전체 4천만 줄·초기 Xen 코어 5만 줄·TCB·사이드채널), §6(컨테이너 대비·microVM 125ms 이하·8장 샌드박싱)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 640


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE · 05-01 OVERVIEW",
    "부팅·VMM 세 배치와 CPU 가상화를 거쳐 격리 근거와 선택으로 이어집니다",
    "05-01 전체 지도. §1 은 BIOS·부트로더·커널(Ring 0)·프로세스(Ring 3) 부팅 순서다. "
    "§2~3 은 VMM 이 자원을 나눠 Type 1, Type 2, KVM(호스트 Linux 커널 모듈과 QEMU 협업) 세 갈래로 병렬 배치되는 구조다. "
    "§4 는 트랩앤에뮬레이트의 한계인 비특권 민감 명령과 세 해법이다. "
    "§5~6 은 커널과 하이퍼바이저의 격리 근거(Linux 4천만 줄 전체 vs 초기 Xen 코어 5만 줄, 운영 TCB와 사이드채널 주의)와 컨테이너·microVM 절충이다.",
    lead="절 번호별로 축을 분리했습니다. §2~3 은 세 배치의 병렬 분기, §4(가상화 기법)와 §5~6(격리 근거·선택)은 독립 축입니다.",
)


def sec_badge(y_center, label):
    d.chip(48, y_center, label, MUTED, 11, 6)


def card(x, y, w, h, title, subs, c=None, focal=False):
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, 13, w - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c
    else:
        d.box(x, y, w, h)
        tcol = INK
    if len(subs) == 1:
        d.t(x + w / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
        d.t(x + w / 2, y + 52, subs[0], 13, MUTED, kr(subs[0]), "middle")
    else:
        d.t(x + w / 2, y + 26, title, 14, tcol, kr(title), "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 48 + n * 20, s, 13, MUTED, kr(s), "middle")


# ── Row 1: §1 부팅과 권한 링 ───────────────────────────────────────────────
R1_Y, R1_H = 100, 72
sec_badge(R1_Y + R1_H / 2, "§1")
R1_X = [92, 300, 508, 716]
R1_W = 176
R1_NODES = [
    ("BIOS · UEFI", ["하드웨어 열거"]),
    ("부트로더", ["커널 코드 적재"]),
    ("커널 · Ring 0", ["자원·메모리 관리"]),
    ("프로세스 · Ring 3", ["유저 공간 실행"]),
]
for j, (title, subs) in enumerate(R1_NODES):
    card(R1_X[j], R1_Y, R1_W, R1_H, title, subs)
for j, lab in enumerate(("다음", "다음", "관리")):
    x1, x2 = R1_X[j] + R1_W, R1_X[j + 1]
    yc = R1_Y + R1_H / 2
    d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
    d.t((x1 + x2) / 2, yc - 9, lab, 12, MUTED, KR, "middle", 600)

d.line(12, 184, W - 24, 184, RULE, 0.8, "4 4")

# ── Row 2: §2~3 VMM 자원 분할과 3갈래 병렬 배치 ────────────────────────────
R2_TOP = 196
BRANCH_H, BRANCH_GAP = 44, 12
BRANCH_YS = [R2_TOP + k * (BRANCH_H + BRANCH_GAP) for k in range(3)]  # 196, 252, 308
R2_MID = BRANCH_YS[1] + BRANCH_H / 2  # 274
sec_badge(R2_MID, "§2~3")

# 왼쪽 VMM 노드
VMM_X, VMM_W, VMM_H = 92, 196, 84
VMM_Y = int(R2_MID - VMM_H / 2)  # 232
card(VMM_X, VMM_Y, VMM_W, VMM_H, "VMM · 자원 분할", ["게스트별 커널 배정", "가상 장치 추상 제공"])

# 1→3 직각 병렬 분기 버스
BUS_X = 324
BX, BW = 368, 524
d.line(VMM_X + VMM_W, R2_MID, BUS_X, R2_MID, SOFT, 1.3)
d.line(BUS_X, BRANCH_YS[0] + BRANCH_H / 2, BUS_X, BRANCH_YS[2] + BRANCH_H / 2, SOFT, 1.3)
d.t((VMM_X + VMM_W + BUS_X) / 2, R2_MID - 10, "배치", 12, MUTED, KR, "middle", 600)

BRANCHES = [
    ("Type 1 · 베어메탈", "Hyper-V · Xen · ESXi (하드웨어 직접)"),
    ("Type 2 · 호스티드", "VirtualBox · Parallels · QEMU (OS 위)"),
    ("KVM · 경계 배치", "호스트 Linux 커널 모듈 + 유저공간 QEMU"),
]
for k, (title, sub) in enumerate(BRANCHES):
    by = BRANCH_YS[k]
    cy = by + BRANCH_H / 2
    d.arrow([(BUS_X, cy), (BX - 4, cy)], SOFT, "soft", 1.3)
    d.tone(BX, by, BW, BRANCH_H, INFO, 6, "14", 1.1)
    fit(title, 14, 176)
    fit(sub, 13, BW - 196)
    d.t(BX + 16, by + 27, title, 14, INFO, kr(title), "start", 600)
    d.t(BX + BW - 16, by + 27, sub, 13, MUTED, kr(sub), "end")

d.line(12, 364, W - 24, 364, RULE, 0.8, "4 4")

# ── Row 3: §4 CPU 가상화 원리와 세 해법 ────────────────────────────────────
R3_Y, R3_H = 376, 84
sec_badge(R3_Y + R3_H / 2, "§4")
R3_X = [92, 374, 656]
R3_W = 236
card(R3_X[0], R3_Y, R3_W, R3_H, "트랩앤에뮬레이트", ["게스트 특권 명령 가로채기", "VMM 이 소프트웨어 흉내"])
card(R3_X[1], R3_Y, R3_W, R3_H, "가상화 불가 명령", ["비특권 민감 명령 (POPF·SGDT)", "트랩 미발생 · 무음 통과"], WARN)
card(R3_X[2], R3_Y, R3_W, R3_H, "세 가지 해법", ["바이너리 변환 · 반가상화", "하드웨어 가상화 (VT-x·AMD-V)"])

for j, lab in enumerate(("한계", "해법")):
    x1, x2 = R3_X[j] + R3_W, R3_X[j + 1]
    yc = R3_Y + R3_H / 2
    d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
    d.t((x1 + x2) / 2, yc - 9, lab, 12, MUTED, KR, "middle", 600)

d.line(12, 472, W - 24, 472, RULE, 0.8, "4 4")

# ── Row 4: §5~6 격리 근거와 컨테이너 선택 ──────────────────────────────────
R4_Y, R4_H = 484, 88
sec_badge(R4_Y + R4_H / 2, "§5~6")
card(
    92, R4_Y, 372, R4_H,
    "§5 격리 근거와 코드 규모",
    ["Linux 4천만 줄(전체) vs 초기 Xen 5만 줄", "통로 적음 · 운영 TCB·사이드채널 주의"],
    focal=True,
)
card(
    520, R4_Y, 372, R4_H,
    "§6 컨테이너 선택과 절충",
    ["기동·효율: 컨테이너 / 강한 격리: VM", "절충: microVM(125ms 이하) · 8장 샌드박싱"],
    OK,
)
d.arrow([(466, R4_Y + R4_H / 2), (516, R4_Y + R4_H / 2)], SOFT, "soft", 1.3)
d.t(491, R4_Y + R4_H / 2 - 9, "대비", 12, MUTED, KR, "middle", 600)

d.legend(596, [("VMM 세 배치", INFO), ("x86 난점", WARN), ("격리 근거 (핵심)", ACC), ("컨테이너 절충", OK)])
d.save(str(ASSETS / "05-01.chapter-overview.svg"))
print("ok 05-01 chapter-overview")

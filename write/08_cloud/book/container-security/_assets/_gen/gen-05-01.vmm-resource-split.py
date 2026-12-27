# 타입 스펙: type-nested — 좌측 일반 서버(물리 머신 안에 OS 커널 1개가 CPU·RAM·디스크 전체를 단독 점유)와 우측 VMM 가상화 서버(물리 머신 안에 VMM 이 자원을 부분집합으로 나누고 격리 경계 벽 안에 VM A·VM B 와 각 게스트 커널·앱을 중첩 배치)를 포함 계층으로 대조한다. focal 은 자원 분할과 경계 차단을 맡는 VMM 계층.
# 사실 출처: 노트 §2(일반 서버 OS 커널 단독 점유·BIOS 전체 공개, VMM 의 CPU·메모리 배정·가상 장치 구성·게스트 커널 부팅, 자원 부분집합 추상 계층, 경계 밖 호스트 메모리 접근 차단)
# Layout conventions: 바깥 고리(물리 머신 y=100..528) → 중간 고리(OS 커널 / VMM y=168..424) → 안쪽 고리(유저 공간 / VM A·B) 일정 인셋 16~20px, 하단 물리 하드웨어 대역 y=436..512 정렬. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 592


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "NESTED · 05-01 §2",
    "일반 서버는 커널 하나가 자원을 독점하고, VMM 은 부분집합으로 쪼개 격리합니다",
    "일반 서버와 VMM 가상화 서버의 자원 포함 구조 대조. "
    "좌측 일반 서버는 BIOS·UEFI 가 물리 CPU·RAM·디스크 전체를 OS 커널 1개에 공개해 단일 커널이 자원을 단독 점유하며 앱 A·B 를 관리한다. "
    "우측 VMM 가상화 서버는 물리 하드웨어 위 VMM 이 자원을 몫 A·몫 B 부분집합으로 나누고, 격리 경계 벽 안에 VM A(게스트 커널 A·앱 A)와 VM B(게스트 커널 B·앱 B)를 중첩 배치해 경계 밖 메모리 접근을 차단한다.",
    lead="각 게스트 커널은 VMM 이 배정한 부분집합만 자기 물리 머신으로 인식하며, 경계 밖 호스트 메모리에 닿지 못합니다.",
)

# ── 좌측: 일반 서버 (단독 점유) ────────────────────────────────────────────
LX, LW = 24, 328
d.box(LX, 100, LW, 428, "#ffffff05", "rgba(191,192,192,0.40)", 1.0, 8)
d.t(40, 128, "일반 서버 (물리 머신 1대)", 14, INK, KR, "start", 600)
d.t(40, 148, "BIOS · UEFI → 물리 자원 전체 공개", 13, MUTED, KR, "start")

# OS 커널 1개 (중간 고리)
d.box(44, 168, 288, 256, f"{INFO}10", INFO, 1.2, 8)
d.t(60, 194, "OS 커널 1개 (단독 점유)", 14, INFO, KR, "start", 600)
d.t(60, 216, "다른 커널 동시 실행 불가", 13, MUTED, KR, "start")

# 유저 공간 (안쪽 고리)
d.o.append(
    f'<rect x="60" y="232" width="256" height="116" rx="8" '
    f'fill="#ffffff04" stroke="{RULE}" stroke-width="1" stroke-dasharray="5 4"/>'
)
d.t(76, 256, "유저 공간 (단일 커널 위)", 13, MUTED, KR, "start", 600)

for k, name in enumerate(("앱 A", "앱 B")):
    ax = 76 + k * 120
    d.box(ax, 272, 104, 60, PAPER2)
    d.t(ax + 52, 298, name, 14, INK, KR, "middle", 600)
    d.t(ax + 52, 318, "프로세스", 13, MUTED, KR, "middle")

d.box(60, 364, 256, 44, PAPER2)
fit("커널 스케줄러 · 메모리 단독 배정", 13, 240)
d.t(188, 391, "커널 스케줄러 · 메모리 단독 배정", 13, MUTED, KR, "middle")

# 좌측 하단 물리 하드웨어 (100% 전체)
d.box(44, 436, 288, 76, PAPER2, RULE, 1.0, 8)
d.t(60, 458, "물리 하드웨어 (100% 단일 배정)", 13, INK, KR, "start", 600)
d.tone(60, 468, 256, 32, INFO, 6, "14", 1.1)
fit("CPU · RAM · 디스크 전체", 13, 240)
d.t(188, 489, "CPU · RAM · 디스크 전체", 13, INFO, KR, "middle", 600)

# 중앙 구분선
d.line(368, 108, 368, 520, RULE, 1.0, "6 4")

# ── 우측: VMM 가상화 서버 (부분집합 분할 + 격리 중첩) ──────────────────────
RX, RW = 384, 512
d.box(RX, 100, RW, 428, "#ffffff05", "rgba(191,192,192,0.40)", 1.0, 8)
d.t(400, 128, "VMM 가상화 서버 (물리 머신 1대)", 14, INK, KR, "start", 600)
d.t(400, 148, "VMM 이 자원 부분집합만 게스트에 공개", 13, MUTED, KR, "start")

# VMM 중간 고리 (focal)
d.o.append(
    f'<rect x="404" y="168" width="472" height="256" rx="8" '
    f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.6"/>'
)
fit("VMM (가상머신 모니터 · 자원 분할 · 격리 차단)", 14, 440)
d.t(420, 194, "VMM (가상머신 모니터 · 자원 분할 · 격리 차단)", 14, ACC, KR, "start", 600)

# VM A · VM B 안쪽 고리
VM_XS = [420, 656]
VM_W = 204
for k, tag in enumerate(("A", "B")):
    vx = VM_XS[k]
    d.box(vx, 212, VM_W, 168, f"{OK}12", OK, 1.2, 8)
    d.t(vx + 16, 236, f"VM {tag} (격리 경계)", 14, OK, KR, "start", 600)
    # 게스트 앱
    d.box(vx + 16, 248, 172, 44, PAPER2)
    d.t(vx + 102, 275, f"게스트 앱 {tag}", 14, INK, KR, "middle", 600)
    # 게스트 커널
    d.tone(vx + 16, 304, 172, 60, INFO, 6, "14", 1.1)
    d.t(vx + 102, 329, f"게스트 커널 {tag}", 14, INFO, KR, "middle", 600)
    d.t(vx + 102, 351, "배정 몫만 인식", 13, MUTED, KR, "middle")

# VM A 와 VM B 사이 격리 경계 벽
d.line(640, 212, 640, 380, BAD, 2.4, "6 4")

# VMM 하단 추상 장치 · 차단 표기
d.t(420, 408, "가상 디스크 · 가상 NIC 제공", 13, MUTED, KR, "start")
d.t(860, 408, "경계 밖 메모리 접근 차단", 13, BAD, KR, "end", 600)

# 우측 하단 물리 하드웨어 (부분집합 몫 A · 몫 B)
d.box(404, 436, 472, 76, PAPER2, RULE, 1.0, 8)
d.t(420, 458, "물리 하드웨어 (VMM 이 부분집합 분할)", 13, INK, KR, "start", 600)
for k, tag in enumerate(("A", "B")):
    sx = VM_XS[k]
    d.tone(sx, 468, VM_W, 32, OK, 6, "14", 1.1)
    txt = f"몫 {tag} · CPU · RAM"
    fit(txt, 13, VM_W - 16)
    d.t(sx + VM_W / 2, 489, txt, 13, OK, kr(txt), "middle", 600)

d.legend(548, [("OS·게스트 커널", INFO), ("VMM 분할 계층", ACC), ("VM 격리·자원 몫", OK), ("격리 벽·접근 차단", BAD)])
d.save(str(ASSETS / "05-01.vmm-resource-split.svg"))
print("ok 05-01 vmm-resource-split")

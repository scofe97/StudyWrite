# 타입 스펙: type-architecture-delta — 좌측 cgroups v1(컨트롤러별 다중 계층 예: memory/mygroup·pids/yourgroup, limit_in_bytes, root 권한 전제, stat tmpfs v1/hybrid, K8s v1.35 중단)에서 우측 cgroups v2(단일 통합 계층 예: /sys/fs/cgroup/ourgroup, memory.max·current·peak, 부모의 cgroup.subtree_control로 직속 자식 컨트롤러 활성화, systemd rootless 위임, cgroup2fs, K8s v1.25 GA)로의 구조 변화를 중앙 변화 원장(재연결·이름 변경·추가)과 함께 3패널로 동기화 대조한다. focal 은 우측 v2 의 단일 통합 그룹 ourgroup. (dd-overflow-check 준수를 위해 SVG transform 대신 전역 좌표 직접 산출)
# 사실 출처: 노트 §6(예시 mygroup·yourgroup·ourgroup, memory.limit_in_bytes→memory.max·usage→current·max_usage→peak, 부모 cgroup.subtree_control→자식 활성화, systemd rootless 위임, stat -fc %T tmpfs v1/hybrid vs cgroup2fs, K8s v1.25 GA·v1.35 v1 사용 중단)
# Layout conventions: W=960, H=592. 3패널(좌 312 · 중 264 · 우 312 · 간격 16), 좌우 4개 수직 대역 동일 Y 정렬. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 592
LX, PW = 20, 312
MX, MW = 348, 264
RX = 628


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE DELTA · 03-01 §6",
    "cgroups v1 다중 계층이 v2 단일 통합 계층으로 바뀝니다",
    "cgroups v1 과 v2 의 3패널 구조 변화 대비. "
    "좌측 v1 은 한 프로세스가 예시 그룹 memory/mygroup(memory.limit_in_bytes) 과 pids/yourgroup(pids.max) 에 따로 속하며 root 권한 위임이 제한적이고 stat -fc %T 가 tmpfs(v1/hybrid), Kubernetes v1.35 에서 사용 중단된다. "
    "중앙 변화 원장은 계층 재연결, 파일명 변경, rootless 위임 추가를 요약한다. "
    "우측 v2 는 예시 그룹 /sys/fs/cgroup/ourgroup 하나에 모든 컨트롤러(memory.max·current·peak)를 통합하며 부모의 cgroup.subtree_control 로 직속 자식 컨트롤러를 활성화하고, systemd Delegate 기반 rootless 위임과 cgroup2fs, Kubernetes v1.25 GA 표준을 따른다.",
    lead="좌측 v1(컨트롤러별 분리)과 우측 v2(단일 트리·rootless 위임·K8s 표준)의 구조 변화를 중앙 원장에 정리했습니다.",
)

# ── 상단 3패널 헤더 ────────────────────────────────────────────────────────
HEADERS = [
    (LX, PW, "cgroups v1 (다중 계층)", INFO),
    (MX, MW, "구조 변화 (Δ)", INK),
    (RX, PW, "cgroups v2 (통합 계층)", OK),
]
for px, pw, title, col in HEADERS:
    d.box(px, 96, pw, 40, PAPER2)
    fit(title, 14, pw - 16)
    d.t(px + pw / 2, 121, title, 14, col, kr(title), "middle", 600)

# 3패널 외곽
for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, 144, pw, 388, "#ffffff04", RULE, 1.0, 8)

# ── 좌·우·중 동기화 Y 대역 ────────────────────────────────────────────────
Y1, H1 = 156, 52   # Tier 1: 프로세스 (유지)
Y2, H2 = 240, 108  # Tier 2: 계층 소속 & 제어 파일
Y3, H3 = 376, 64   # Tier 3: 권한 · 위임
Y4, H4 = 452, 68   # Tier 4: 판별 출력 · Kubernetes 상태
HALF_W = 138
FULL_W = 288

# ── 좌측 패널 (v1) 연결선 (z-order: 선 먼저) ──────────────────────────────
l_mid = LX + PW / 2
l_c1, l_c2 = LX + 12 + HALF_W / 2, LX + 162 + HALF_W / 2
d.line(l_mid, Y1 + H1, l_mid, 220, INFO, 1.3)
d.line(l_c1, 220, l_c2, 220, INFO, 1.3)
d.arrow([(l_c1, 220), (l_c1, Y2 - 4)], INFO, "info", 1.3)
d.arrow([(l_c2, 220), (l_c2, Y2 - 4)], INFO, "info", 1.3)
d.arrow([(l_mid, Y2 + H2 + 2), (l_mid, Y3 - 4)], SOFT, "soft", 1.3)

# ── 우측 패널 (v2) 연결선 ─────────────────────────────────────────────────
r_mid = RX + PW / 2
d.arrow([(r_mid, Y1 + H1 + 2), (r_mid, Y2 - 4)], ACC, "acc", 1.5)
d.arrow([(r_mid, Y2 + H2 + 2), (r_mid, Y3 - 4)], OK, "ok", 1.4)

# ── 좌측 패널: cgroups v1 ─────────────────────────────────────────────────
# Tier 1: 프로세스
d.box(LX + 12, Y1, FULL_W, H1, PAPER2)
d.t(l_mid, Y1 + 22, "프로세스 (PID)", 14, INK, KR, "middle", 600)
d.t(l_mid, Y1 + 42, "컨트롤러마다 따로 배정", 13, MUTED, KR, "middle")

# Tier 2: 분리된 두 트리 (점선 테두리)
for bx, grp, sub1, sub2 in (
    (LX + 12, "memory/ (분리)", "예: mygroup", "limit_in_bytes"),
    (LX + 162, "pids/ (분리)", "예: yourgroup", "pids.max"),
):
    d.o.append(
        f'<rect x="{bx}" y="{Y2}" width="{HALF_W}" height="{H2}" rx="6" '
        f'fill="{INFO}14" stroke="{INFO}" stroke-width="1.2" stroke-dasharray="5 4"/>'
    )
    fit(grp, 13, HALF_W - 12)
    fit(sub1, 13, HALF_W - 12)
    fit(sub2, 12, HALF_W - 12)
    d.t(bx + HALF_W / 2, Y2 + 28, grp, 13, INFO, kr(grp), "middle", 600)
    d.t(bx + HALF_W / 2, Y2 + 54, sub1, 13, INK, kr(sub1), "middle", 600)
    d.t(bx + HALF_W / 2, Y2 + 80, sub2, 12, MUTED, MONO, "middle")

# Tier 3: 권한 제약
d.tone(LX + 12, Y3, FULL_W, H3, BAD, 6, "14", 1.1)
d.t(l_mid, Y3 + 26, "root 권한 전제", 14, BAD, KR, "middle", 600)
d.t(l_mid, Y3 + 48, "비특권 rootless 위임 제한", 13, MUTED, KR, "middle")

# Tier 4: stat 출력 · K8s 중단
d.box(LX + 12, Y4, FULL_W, H4, f"{BAD}0C", BAD, 1.0, 6)
fit("stat -fc %T: tmpfs (v1/hybrid)", 13, FULL_W - 16)
fit("K8s v1.35 사용 중단 (차단)", 13, FULL_W - 16)
d.t(l_mid, Y4 + 26, "stat -fc %T: tmpfs (v1/hybrid)", 13, INK, MONO, "middle", 600)
d.t(l_mid, Y4 + 50, "K8s v1.35 사용 중단 (차단)", 13, BAD, KR, "middle", 600)

# ── 우측 패널: cgroups v2 ─────────────────────────────────────────────────
# Tier 1: 프로세스
d.box(RX + 12, Y1, FULL_W, H1, PAPER2)
d.t(r_mid, Y1 + 22, "프로세스 (PID)", 14, INK, KR, "middle", 600)
d.t(r_mid, Y1 + 42, "단일 cgroup.procs에 기록", 13, MUTED, KR, "middle")

# Tier 2: 단일 통합 그룹 ourgroup (focal ACC)
d.o.append(
    f'<rect x="{RX + 12}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
fit("예: /sys/fs/cgroup/ourgroup", 13, FULL_W - 16)
fit("모든 컨트롤러를 그룹 하나로 통합", 13, FULL_W - 16)
fit("memory.max · current · peak", 12, FULL_W - 16)
fit("cgroup.subtree_control (자식용)", 13, FULL_W - 16)
d.t(r_mid, Y2 + 24, "예: /sys/fs/cgroup/ourgroup", 13, ACC, KR, "middle", 600)
d.t(r_mid, Y2 + 48, "모든 컨트롤러를 그룹 하나로 통합", 13, INK, KR, "middle", 600)
d.t(r_mid, Y2 + 72, "memory.max · current · peak", 12, MUTED, MONO, "middle")
d.t(r_mid, Y2 + 94, "cgroup.subtree_control (자식용)", 13, MUTED, KR, "middle")

# Tier 3: rootless 위임
d.tone(RX + 12, Y3, FULL_W, H3, OK, 6, "14", 1.2)
d.t(r_mid, Y3 + 26, "systemd rootless 위임", 14, OK, KR, "middle", 600)
d.t(r_mid, Y3 + 48, "Delegate= 기반 하위 트리 위임", 13, MUTED, KR, "middle")

# Tier 4: stat 출력 · K8s GA
d.box(RX + 12, Y4, FULL_W, H4, f"{OK}0C", OK, 1.0, 6)
fit("stat -fc %T: cgroup2fs", 13, FULL_W - 16)
fit("K8s v1.25 GA · 현행 표준", 13, FULL_W - 16)
d.t(r_mid, Y4 + 26, "stat -fc %T: cgroup2fs", 13, INK, MONO, "middle", 600)
d.t(r_mid, Y4 + 50, "K8s v1.25 GA · 현행 표준", 13, OK, KR, "middle", 600)

# ── 중앙 패널: 변화 원장 (Delta Ledger) ───────────────────────────────────
CX0, CW = MX + 12, MW - 24  # x=360, w=224
CMID = CX0 + CW / 2         # 472

# 원장 1: 유지
d.box(CX0, Y1, CW, H1, PAPER2)
d.t(CMID, Y1 + 22, "유지 · 프로세스", 13, MUTED, KR, "middle", 600)
d.t(CMID, Y1 + 42, "PID · cgroup.procs", 12, INK, MONO, "middle")

# 원장 2: 재연결 · 이름 변경
d.tone(CX0, Y2, CW, H2, INFO, 6, "14", 1.1)
fit("재연결 · 계층", 13, CW - 12)
fit("다중 트리 → 단일 트리", 13, CW - 12)
fit("이름 변경 · 파일", 13, CW - 12)
fit("limit_in_bytes → max", 12, CW - 12)
d.t(CMID, Y2 + 24, "재연결 · 계층", 13, INFO, KR, "middle", 600)
d.t(CMID, Y2 + 46, "다중 트리 → 단일 트리", 13, INK, KR, "middle")
d.t(CMID, Y2 + 72, "이름 변경 · 파일", 13, ACC, KR, "middle", 600)
d.t(CMID, Y2 + 94, "limit_in_bytes → max", 12, MUTED, MONO, "middle")

# 원장 3: 추가 · 위임
d.tone(CX0, Y3, CW, H3, OK, 6, "14", 1.1)
fit("추가 · 위임", 13, CW - 12)
fit("systemd rootless 위임", 13, CW - 12)
d.t(CMID, Y3 + 26, "추가 · 위임", 13, OK, KR, "middle", 600)
d.t(CMID, Y3 + 48, "systemd rootless 위임", 13, INK, KR, "middle")

# 원장 4: 전환 기준
d.box(CX0, Y4, CW, H4, PAPER2)
fit("tmpfs(v1/hybrid) → cgroup2fs", 12, CW - 12)
fit("K8s 1.25 GA · 1.35 중단", 13, CW - 12)
d.t(CMID, Y4 + 26, "tmpfs(v1/hybrid) → cgroup2fs", 12, MUTED, MONO, "middle", 600)
d.t(CMID, Y4 + 50, "K8s 1.25 GA · 1.35 중단", 13, INK, KR, "middle")

d.legend(548, [("v1 다중 계층", INFO), ("v2 단일 통합 (핵심)", ACC), ("v2 위임·표준", OK), ("v1 제약·사용 중단", BAD)])
d.save(str(ASSETS / "03-01.cgroup-v1-vs-v2.svg"))
print("ok 03-01 cgroup-v1-vs-v2")

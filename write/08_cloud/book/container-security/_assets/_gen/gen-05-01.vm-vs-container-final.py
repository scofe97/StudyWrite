# 타입 스펙: type-architecture-delta — 좌측 VM 2개(게스트별 별도 커널 + 하이퍼바이저 비공유 경계)에서 우측 컨테이너 2개(호스트 Linux 커널 1개 공유 + namespace·cgroup·루트 변경)로의 구조 차이를 중앙 변화 원장(REMOVED·ADDED·CHANGED·운영 트레이드오프)과 함께 3패널로 동기화 대조한다. focal 은 우측 컨테이너의 공유 호스트 Linux 커널. (dd-overflow-check 준수를 위해 SVG transform 대신 전역 좌표 직접 산출)
# 사실 출처: 노트 §6(VM·컨테이너·microVM 비교 표 — 수십 초 vs 수십 ms vs ≤125ms, 고정 할당·이중 페이지 캐시 vs 페이지 캐시 공유, 하드 멀티테넌시 vs 단일 신뢰 팀, 커널 취약점 시 호스트 전체 확산, namespace·cgroup·루트 변경)
# Layout conventions: 3패널(좌 316 · 중 216 · 우 316 · 간격 16), 좌우 5개 수직 대역 동일 Y 정렬(화살표 길이 18px 통일). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 644
LX, PW = 20, 316
MX, MW = 352, 216
RX = 584


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE DELTA · 05-01 §6",
    "VM 은 각자 커널을 분리하고, 컨테이너는 호스트 커널을 공유해 속도와 밀도를 얻습니다",
    "VM 2개와 컨테이너 2개의 최종 구조 대비와 변화 원장. "
    "좌측 VM 2개는 각자 게스트 커널 A·B 를 두고 하이퍼바이저(VMM) 경계 위에서 동작해 강한 격리와 하드 멀티테넌시에 적합하지만 기동 수십 초와 고정 할당·이중 페이지 캐시 비용이 든다. "
    "우측 컨테이너 2개는 게스트 커널을 없애고 namespace·cgroup·루트 변경으로 시야와 자원을 제한한 채 호스트 Linux 커널 1개를 공유해 수십 ms 기동과 높은 밀도를 얻지만, 커널 취약점 시 호스트 전체로 확산할 위험이 있다.",
    lead="본문 비교 표 기준: 일반 VM(수십 초·별도 커널) ↔ 일반 컨테이너(수십 ms·공유 커널). 절충안은 microVM(≤125ms)입니다.",
)

# ── 상단 3패널 헤더 ────────────────────────────────────────────────────────
HEADERS = [
    (LX, PW, "VM 2개 (별도 커널)", OK),
    (MX, MW, "구조 변화 (Δ)", INK),
    (RX, PW, "컨테이너 2개 (커널 공유)", INFO),
]
for px, pw, title, col in HEADERS:
    d.box(px, 96, pw, 40, PAPER2)
    fit(title, 14, pw - 16)
    d.t(px + pw / 2, 121, title, 14, col, kr(title), "middle", 600)

# 3패널 본체 외곽
for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, 144, pw, 436, "#ffffff04", RULE, 1.0, 8)

# ── 좌·우 동기화 Y 대역 ───────────────────────────────────────────────────
Y1, H1 = 160, 56   # Tier 1: 앱 A · B (유지)
Y2, H2 = 240, 76   # Tier 2: 게스트 커널 vs namespace·cgroup
Y3, H3 = 340, 76   # Tier 3: 하이퍼바이저 vs 공유 호스트 커널
Y4, H4 = 440, 52   # Tier 4: 물리 하드웨어 (유지)
Y5, H5 = 508, 56   # Tier 5: 운영 트레이드오프 요약
HALF_W = 140
FULL_W = 292


def draw_arrows(px, c12, m12, c23, m23):
    for cx in (px + 12 + HALF_W / 2, px + 164 + HALF_W / 2):
        d.arrow([(cx, Y1 + H1 + 2), (cx, Y2 - 4)], c12, m12, 1.3)
        d.arrow([(cx, Y2 + H2 + 2), (cx, Y3 - 4)], c23, m23, 1.3)
    d.arrow([(px + PW / 2, Y3 + H3 + 2), (px + PW / 2, Y4 - 4)], SOFT, "soft", 1.3)


# ── 좌측 패널: VM 2개 ──────────────────────────────────────────────────────
draw_arrows(LX, SOFT, "soft", OK, "ok")

for k, tag in enumerate(("A", "B")):
    bx = LX + 12 + k * 152
    # Tier 1: 앱
    d.box(bx, Y1, HALF_W, H1, PAPER2)
    d.t(bx + HALF_W / 2, Y1 + 24, f"앱 {tag}", 14, INK, KR, "middle", 600)
    d.t(bx + HALF_W / 2, Y1 + 44, "게스트 유저 공간", 13, MUTED, KR, "middle")
    # Tier 2: 게스트 커널 (컨테이너 전환 시 제거됨 — 점선 테두리 + 마이너스 표기)
    d.o.append(
        f'<rect x="{bx}" y="{Y2}" width="{HALF_W}" height="{H2}" rx="6" '
        f'fill="{OK}14" stroke="{OK}" stroke-width="1.2" stroke-dasharray="5 4"/>'
    )
    t_gk = f"− 게스트 커널 {tag}"
    fit(t_gk, 14, HALF_W - 12)
    d.t(bx + HALF_W / 2, Y2 + 30, t_gk, 14, OK, KR, "middle", 600)
    d.t(bx + HALF_W / 2, Y2 + 54, "별도 게스트 OS", 13, MUTED, KR, "middle")

# Tier 3: 하이퍼바이저
d.tone(LX + 12, Y3, FULL_W, H3, OK, 6, "14", 1.2)
d.t(LX + PW / 2, Y3 + 24, "하이퍼바이저 (VMM)", 14, OK, KR, "middle", 600)
d.t(LX + PW / 2, Y3 + 46, "VM 간 기본 비공유 경계", 13, MUTED, KR, "middle")
d.t(LX + PW / 2, Y3 + 66, "하드 멀티테넌시 기본", 13, OK, KR, "middle")

# Tier 4: 물리 하드웨어
d.box(LX + 12, Y4, FULL_W, H4, PAPER2)
d.t(LX + PW / 2, Y4 + 22, "물리 하드웨어", 14, INK, KR, "middle", 600)
d.t(LX + PW / 2, Y4 + 42, "CPU · 메모리 · 디스크", 13, MUTED, KR, "middle")

# Tier 5: VM 요약
d.box(LX + 12, Y5, FULL_W, H5, f"{OK}0C", OK, 1.0, 6)
fit("강한 격리 · 긴 부팅 (수십 초)", 13, FULL_W - 16)
fit("고정 할당 · 이중 페이지 캐시", 13, FULL_W - 16)
d.t(LX + PW / 2, Y5 + 22, "강한 격리 · 긴 부팅 (수십 초)", 13, OK, KR, "middle", 600)
d.t(LX + PW / 2, Y5 + 44, "고정 할당 · 이중 페이지 캐시", 13, MUTED, KR, "middle")

# ── 우측 패널: 컨테이너 2개 ───────────────────────────────────────────────
draw_arrows(RX, SOFT, "soft", INFO, "info")

for k, tag in enumerate(("A", "B")):
    bx = RX + 12 + k * 152
    # Tier 1: 앱
    d.box(bx, Y1, HALF_W, H1, PAPER2)
    d.t(bx + HALF_W / 2, Y1 + 24, f"앱 {tag}", 14, INK, KR, "middle", 600)
    d.t(bx + HALF_W / 2, Y1 + 44, "컨테이너 프로세스", 13, MUTED, KR, "middle")
    # Tier 2: namespace · cgroup · 루트 변경 (추가됨 — 실선 + 플러스 표기)
    d.tone(bx, Y2, HALF_W, H2, INFO, 6, "14", 1.2)
    d.t(bx + HALF_W / 2, Y2 + 24, f"+ 격리 경계 {tag}", 14, INFO, KR, "middle", 600)
    fit("namespace·cgroup", 12, HALF_W - 12)
    d.t(bx + HALF_W / 2, Y2 + 44, "namespace·cgroup", 12, MUTED, MONO, "middle")
    d.t(bx + HALF_W / 2, Y2 + 64, "루트 변경", 13, MUTED, KR, "middle")

# Tier 3: 호스트 Linux 커널 공유 (focal)
d.o.append(
    f'<rect x="{RX + 12}" y="{Y3}" width="{FULL_W}" height="{H3}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(RX + PW / 2, Y3 + 24, "Δ 호스트 Linux 커널 (공유)", 14, ACC, KR, "middle", 600)
d.t(RX + PW / 2, Y3 + 46, "두 컨테이너가 커널 1개 공유", 13, MUTED, KR, "middle")
d.t(RX + PW / 2, Y3 + 66, "커널 취약점 시 호스트 확산", 13, BAD, KR, "middle", 600)

# Tier 4: 물리 하드웨어
d.box(RX + 12, Y4, FULL_W, H4, PAPER2)
d.t(RX + PW / 2, Y4 + 22, "물리 하드웨어", 14, INK, KR, "middle", 600)
d.t(RX + PW / 2, Y4 + 42, "CPU · 메모리 · 디스크", 13, MUTED, KR, "middle")

# Tier 5: 컨테이너 요약
d.box(RX + 12, Y5, FULL_W, H5, f"{INFO}0C", INFO, 1.0, 6)
fit("빠른 기동 (수십 ms) · 높은 밀도", 13, FULL_W - 16)
fit("페이지 캐시 공유 · 단일 신뢰 팀", 13, FULL_W - 16)
d.t(RX + PW / 2, Y5 + 22, "빠른 기동 (수십 ms) · 높은 밀도", 13, INFO, KR, "middle", 600)
d.t(RX + PW / 2, Y5 + 44, "페이지 캐시 공유 · 단일 신뢰 팀", 13, MUTED, KR, "middle")

# ── 중앙 패널: 변화 원장 (Delta Ledger) ───────────────────────────────────
CX0, CW = MX + 12, MW - 24  # x=364, w=192
CMID = CX0 + CW / 2         # 460

# 원장 1: 앱 유지
d.box(CX0, Y1, CW, H1, PAPER2)
d.t(CMID, Y1 + 24, "유지 · 워크로드", 13, MUTED, KR, "middle", 600)
d.t(CMID, Y1 + 44, "앱 A · 앱 B 동일", 13, INK, KR, "middle")

# 원장 2: REMOVED / ADDED
d.tone(CX0, Y2, CW, H2, INFO, 6, "14", 1.1)
d.t(CMID, Y2 + 22, "REMOVED / ADDED", 12, INFO, MONO, "middle", 600)
d.t(CMID, Y2 + 44, "− 게스트 커널 2개", 13, MUTED, KR, "middle")
fit("+ namespace · cgroup", 12, CW - 12)
d.t(CMID, Y2 + 64, "+ namespace · cgroup", 12, INFO, MONO, "middle")

# 원장 3: CHANGED 경계
d.tone(CX0, Y3, CW, H3, BAD, 6, "14", 1.1)
d.t(CMID, Y3 + 22, "CHANGED · 격리 경계", 13, BAD, KR, "middle", 600)
fit("하이퍼바이저 → 공유 커널", 13, CW - 12)
d.t(CMID, Y3 + 44, "하이퍼바이저 → 공유 커널", 13, INK, KR, "middle")
d.t(CMID, Y3 + 64, "커널 버그 공유 위험", 13, BAD, KR, "middle")

# 원장 4: 운영 특성 변화 (Tier 4 + Tier 5 통합 카드)
L4_H = (Y5 + H5) - Y4  # 124
d.box(CX0, Y4, CW, L4_H, PAPER2)
d.t(CMID, Y4 + 24, "운영 특성 변화", 14, INK, KR, "middle", 600)
LEDGER_ROWS = [
    ("기동: 수십 초 → 수십 ms", MUTED),
    ("메모리: 고정 → 캐시 공유", MUTED),
    ("멀티테넌시 → 단일 신뢰 팀", MUTED),
    ("절충: microVM ≤125ms", MUTED),
]
for m, (txt, col) in enumerate(LEDGER_ROWS):
    fit(txt, 13, CW - 12)
    d.t(CMID, Y4 + 48 + m * 22, txt, 13, col, kr(txt), "middle")

d.legend(600, [("VM 강한 격리", OK), ("컨테이너 격리·고밀도", INFO), ("공유 커널 (핵심 분기)", ACC), ("커널 버그 확산 위험", BAD)])
d.save(str(ASSETS / "05-01.vm-vs-container-final.svg"))
print("ok 05-01 vm-vs-container-final")

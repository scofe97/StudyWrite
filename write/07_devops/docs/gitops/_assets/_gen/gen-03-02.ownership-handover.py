#!/usr/bin/env python3
# 타입 스펙: type-process
# 03-02 §1 — Argo CD 정적 YAML 단독 운영에서 PRUNE 차단·Flux HelmRelease 인수·Argo 추적 메타 제거까지의 4단계 소유권 이관 흐름.
# 본문 근거: 03-02 §1 「사전 조건과 전환 경로」, §3 「PRUNE 차단과 소유권 이관」.
# 공식 근거: Flux HelmRelease v2 (disableTakeOwnership 기본 false, origin labels helm.toolkit.fluxcd.io/name·namespace),
#           Argo CD Resource Tracking (v2.2 미만 label, v2.2~3.0 미만 선택 annotation, v3.0+ 기본 argocd.argoproj.io/tracking-id),
#           Argo CD Sync Waves (기본 wave 0, sync-wave: "1"), Auto Sync Prune.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

# ── 1. 파라미터 계약 (스펙 §1~§2 준수, 모든 좌표 4의 배수) ───────────────
W = 960
GRID_X0 = 136              # 좌측 레인 헤더 영역 x = 16..136 (폭 120)
STEP_SLOT_W = 204          # 4개 스텝 * 204 = 816 -> x = 136..952 (우측 여백 8)
NODE_W = 172               # 노드 폭 (열 간 복도 32px, 24자 mono 라벨 여유 확보)
NODE_H = 64                # 노드 높이
STEP_HDR_Y = 96            # 스텝 헤더 시작 y
STEP_HDR_H = 48            # 스텝 헤더 높이 -> 레인 시작 y = 144
LANE_Y0 = STEP_HDR_Y + STEP_HDR_H
LANE_H = 96                # 3개 레인 * 96 = 288 -> 레인 끝 y = 432
LEGEND_Y = LANE_Y0 + 3 * LANE_H + 24   # 456
H = LEGEND_Y + 56                      # 512 (범례 하단 여유 >= 32px)

LANES = [
    ("ARGO CD", "Git · Sync", MONO),
    ("FLUX CD", "HelmRelease", MONO),
    ("CLUSTER", "라이브 메타", KR),
]

STEPS = [
    ("1", "정적 YAML", False),
    ("2", "PRUNE 차단", False),
    ("3", "Flux 인수", True),     # focal step 1곳
    ("4", "추적 제거", False),
]

# (lane_idx, step_idx, title, sub, sub_font, color, is_focal)
NODES = [
    (0, 0, "정적 YAML 동기화", "helm template", MONO, INFO, False),
    (2, 0, "Argo 단독 추적", "tracking-id · instance", MONO, INFO, False),
    (0, 1, "PRUNE 차단", "prune:false · wave:0→1", MONO, WARN, False),
    (1, 1, "OCI 차트 풀", "Harbor OCI · valuesFrom", MONO, INFO, False),
    (0, 2, "정적 YAML 제거", "OutOfSync + Healthy", MONO, WARN, False),
    (1, 2, "HelmRelease 인수", "TakeOwnership (v2)", MONO, ACC, True),
    (2, 2, "Flux 라벨 부착", "helm.toolkit.fluxcd.io/*", MONO, OK, False),
    (2, 3, "Argo 추적 제거", "Flux 단독 소유", KR, OK, False),
]


def step_cx(j):
    return GRID_X0 + j * STEP_SLOT_W + STEP_SLOT_W // 2


def node_xy(k, j):
    nx = step_cx(j) - NODE_W // 2
    ny = LANE_Y0 + k * LANE_H + (LANE_H - NODE_H) // 2
    return nx, ny


def lane_mid(k):
    return LANE_Y0 + k * LANE_H + LANE_H // 2


d = D(
    W,
    H,
    "GITOPS · 03-02 · PROCESS",
    "Argo CD · FluxCD 무중단 소유권 이관",
    "Argo CD 정적 YAML 단독 관리 상태에서 PRUNE 을 차단하고 sync-wave 1 로 HelmRelease 를 투입한 뒤 "
    "Flux helm-controller 가 TakeOwnership 으로 기존 워크로드를 인수하고 Argo CD 추적 메타데이터를 제거해 "
    "무중단으로 관리 주체를 넘기는 4단계 프로세스 흐름도.",
    "PRUNE 차단 후 wave 0 ConfigMap 과 wave 1 HelmRelease 로 Flux 가 인수한 뒤 Argo 추적 메타데이터를 제거합니다",
)

# ── 2. 배경 구조 (레인 교대 틴트, 구분선, 스텝 헤더) ─────────────────────
for k in range(len(LANES)):
    yt = LANE_Y0 + k * LANE_H
    if k % 2 == 0:
        d.o.append(
            f'<rect x="{GRID_X0}" y="{yt}" width="{W - 12 - GRID_X0}" height="{LANE_H}" '
            f'fill="{INK}" fill-opacity="0.025"/>'
        )
    d.line(16, yt, W - 12, yt, RULE, 0.8)

# 마지막 레인 바닥선 및 좌측 레인 경계선
d.line(16, LANE_Y0 + len(LANES) * LANE_H, W - 12, LANE_Y0 + len(LANES) * LANE_H, RULE, 0.8)
d.line(GRID_X0, STEP_HDR_Y, GRID_X0, LANE_Y0 + len(LANES) * LANE_H, RULE, 1.0)

# 시작 트리거 (좌상단 빈 셀)
d.t(76, STEP_HDR_Y + 28, "시작: 전환", 13, INFO, KR, "middle", 600)

# 좌측 액터 레인 라벨
for k, (name, sub, sub_fam) in enumerate(LANES):
    ym = lane_mid(k)
    d.t(76, ym - 4, name, 12, INK, MONO, "middle", 600)
    sub_size = 13 if sub_fam == KR else 11
    d.t(76, ym + 16, sub, sub_size, MUTED, sub_fam, "middle", 400)

# 상단 스텝 번호 칩(rx=9 pill) + 단계명
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    col = ACC if is_focal else INFO
    d.o.append(
        f'<rect x="{cx - 12}" y="{STEP_HDR_Y + 2}" width="24" height="18" rx="9" '
        f'fill="{col}26" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(cx, STEP_HDR_Y + 15, num, 11, col, MONO, "middle", 600)
    d.t(cx, STEP_HDR_Y + 38, label, 13, ACC if is_focal else INK, KR, "middle", 600)

# ── 3. 연결선 (z-order: 모든 노드 상자보다 먼저 그린다, 직각 전용) ───────
def h_arrow(k, j1, j2, col, mk, sw=1.4, dash=None):
    x1 = node_xy(k, j1)[0] + NODE_W
    x2 = node_xy(k, j2)[0] - 2
    y = lane_mid(k)
    d.arrow([(x1, y), (x2, y)], col, mk, sw, dash)


def v_arrow(k1, k2, j, col, mk, sw=1.4, dash=None):
    x = step_cx(j)
    y1 = node_xy(k1, j)[1] + NODE_H
    y2 = node_xy(k2, j)[1] - 2
    d.arrow([(x, y1), (x, y2)], col, mk, sw, dash)


# 1단계: Argo 정적 YAML -> 클러스터(Argo 추적만 존재)
v_arrow(0, 2, 0, INFO, "info")
# 1 -> 2단계: Argo PRUNE 차단 및 Wave 0->1 적용
h_arrow(0, 0, 1, WARN, "warn")
# 2단계: Argo -> Flux (ConfigMap + HelmRelease 동기화)
v_arrow(0, 1, 1, INFO, "info")
# 2 -> 3단계 (Argo): 정적 YAML 제거 트리거 (점선)
h_arrow(0, 1, 2, WARN, "warn", sw=1.3, dash="4 3")
# 2 -> 3단계 (Flux, focal-in): HelmRelease 인수
h_arrow(1, 1, 2, ACC, "acc", sw=1.6)
# 3단계 (Flux -> Cluster, focal-out): Flux 라벨 부착
v_arrow(1, 2, 2, ACC, "acc", sw=1.6)
# 3 -> 4단계 (Argo OutOfSync 확인 -> Cluster Argo 추적 제거, 직각 L자 점선)
ax_start = node_xy(0, 2)[0] + NODE_W
ay_start = lane_mid(0)
cx_dst = step_cx(3)
cy_dst = node_xy(2, 3)[1] - 2
d.path(
    f"M {ax_start} {ay_start} H {cx_dst - 8} Q {cx_dst} {ay_start} {cx_dst} {ay_start + 8} V {cy_dst}",
    c=WARN,
    sw=1.3,
    m="warn",
    dash="4 3",
)
# 3 -> 4단계 (Cluster): Flux 라벨 확인 -> Argo 추적 제거 완료
h_arrow(2, 2, 3, OK, "ok", sw=1.5)

# ── 4. 노드 상자 (비어 있는 셀은 그리지 않는다) ─────────────────────────
for k, j, title, sub, sub_fam, col, is_focal in NODES:
    nx, ny = node_xy(k, j)
    cx = step_cx(j)
    if is_focal:
        d.tone(nx, ny, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.6)
        title_col = ACC
        sub_col = INK
    else:
        d.tone(nx, ny, NODE_W, NODE_H, col, r=6, op="10", sw=1.1)
        title_col = INK
        sub_col = OK if (k == 2 and j == 3) else MUTED
    d.t(cx, ny + 26, title, 13, title_col, KR, "middle", 600)
    sub_size = 13 if sub_fam == KR else 11
    d.t(cx, ny + 48, sub, sub_size, sub_col, sub_fam, "middle", 500 if is_focal else 400)

# ── 5. 범례 ────────────────────────────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("기존·준비", INFO),
        ("PRUNE 차단·제거", WARN),
        ("Flux 소유권 인수", ACC),
        ("Flux 단독 소유", OK),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "03-02.ownership-handover.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)

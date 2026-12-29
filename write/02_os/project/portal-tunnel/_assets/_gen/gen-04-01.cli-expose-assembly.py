# 사실 출처: gosuda/portal-tunnel 129b6de5 · cmd/portal-tunnel/main.go:131-194 · cmd/portal-tunnel/tunnel/runtime.go:75-249 · cmd/portal-tunnel/agent/manager.go:373-415 · cmd/portal-tunnel/agent/control.go:46-183 · sdk/expose.go:657
# 타입 스펙: type-data-flow
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

# 레이아웃 공식 (4px 격자, W = 920)
LABEL_COL_W = 128
STEP_SLOT_W = 152
RIGHT_PAD = 32
N_STEPS = 5
N_LANES = 4
HEADER_Y = 92
HEADER_H = 44
LANE_H = 104
NODE_W = 120
NODE_H = 56

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 920
LANES_TOP = HEADER_Y + HEADER_H  # 136
LANES_BOT = LANES_TOP + N_LANES * LANE_H  # 552
H = LANES_BOT + 60  # 612


def lane_top(k):
    return LANES_TOP + k * LANE_H


def lane_mid(k):
    return lane_top(k) + LANE_H // 2


def step_cx(j):
    return LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2


def node_xy(k, j):
    return step_cx(j) - NODE_W // 2, lane_top(k) + (LANE_H - NODE_H) // 2


d = D(
    W, H,
    "DATA FLOW · CLI EXPOSE & AGENT RUNTIME ASSEMBLY",
    "CLI와 Agent의 tunnel.Spec 조립 및 상태 흐름",
    "portal expose 플래그와 portal agent TOML이 tunnel.Spec 검증을 거쳐 신원 로드, sdk.Expose, 전달 조립과 JSON·제어 API 출력으로 이어진다",
    lead="시작: portal expose 플래그 또는 agent TOML · 두 진입점이 Spec.Validate에서 합류해 같은 런타임으로 구동됩니다",
)

STEPS = [
    ("01", "입력", False),
    ("02", "검증", True),
    ("03", "신원·노출", False),
    ("04", "전달", False),
    ("05", "관측·제어", False),
]
LANES = [
    ("CLI", "단일 노출"),
    ("AGT", "에이전트"),
    ("TUN", "런타임"),
    ("SDK", "릴레이 세션"),
]


def badge(x, y, txt, c):
    bw = 28 if len(txt) >= 2 else 24
    d.o.append(
        f'<rect x="{x - bw // 2}" y="{y - 9}" width="{bw}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(x, y + 4, txt, 11, c, MONO, "middle", 600)


# 1. 배경 레인 구획선 (범례 구분선 패턴 x1=12 sw=0.8 과 분리)
for k in range(N_LANES):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{LANE_H}" fill="rgba(245,245,245,0.018)"/>')
    d.line(16, yt, W - 16, yt, RULE, 0.9)
d.line(16, LANES_BOT, W - 16, LANES_BOT, RULE, 0.9)
d.line(LABEL_COL_W, HEADER_Y, LABEL_COL_W, LANES_BOT, RULE, 0.9)

# 단계 헤더 칩 (01~05)
for j, (num, label, is_focal) in enumerate(STEPS):
    cx = step_cx(j)
    c = ACC if is_focal else MUTED
    fill = f"{ACC}28" if is_focal else PAPER2
    d.o.append(f'<rect x="{cx - 18}" y="{HEADER_Y + 2}" width="36" height="18" rx="9" fill="{fill}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, HEADER_Y + 15, num, 11, ACC if is_focal else INK, MONO, "middle", 600)
    d.t(cx, HEADER_Y + 36, label, 12, ACC if is_focal else MUTED, KR, "middle", 600)

# 레인 이름
for k, (code, name) in enumerate(LANES):
    cy = lane_mid(k)
    d.t(LABEL_COL_W // 2, cy - 6, code, 12, INK, MONO, "middle", 600)
    d.t(LABEL_COL_W // 2, cy + 14, name, 12, MUTED, KR, "middle")

# 2. 직각 화살표 (노드보다 먼저 그려 z-order 유지, 교차 0건)
x00, y00 = node_xy(0, 0)  # CLI/01
x10, y10 = node_xy(1, 0)  # AGT/01
x21, y21 = node_xy(2, 1)  # TUN/02 (Focal)
x22, y22 = node_xy(2, 2)  # TUN/03 (identity)
x32, y32 = node_xy(3, 2)  # SDK/03 (sdk.Expose)
x23, y23 = node_xy(2, 3)  # TUN/04 (RunHTTP/Proxy)
x14, y14 = node_xy(1, 4)  # AGT/05 (Control API)
x34, y34 = node_xy(3, 4)  # SDK/05 (relay_status)

# 1a: CLI/01 -> TUN/02 상단 진입
d.arrow([(x00 + NODE_W, lane_mid(0)), (step_cx(1), lane_mid(0)), (step_cx(1), y21)], INFO, "info", 1.4)

# 1b: AGT/01 -> TUN/02 좌측 진입 (복도 x = x10 + NODE_W + 16)
cor01 = x10 + NODE_W + 16
d.arrow([(x10 + NODE_W, lane_mid(1)), (cor01, lane_mid(1)), (cor01, lane_mid(2)), (x21, lane_mid(2))], WARN, "warn", 1.4)

# 2: TUN/02 (Focal) -> TUN/03 (수평)
d.arrow([(x21 + NODE_W, lane_mid(2)), (x22, lane_mid(2))], ACC, "acc", 1.6)

# 3: TUN/03 -> SDK/03 (수직 하강)
d.arrow([(step_cx(2), y22 + NODE_H), (step_cx(2), y32)], INFO, "info", 1.4)

# 4: SDK/03 -> TUN/04 하단 진입
d.arrow([(x32 + NODE_W, lane_mid(3)), (step_cx(3), lane_mid(3)), (step_cx(3), y23 + NODE_H)], OK, "ok", 1.4)

# 5a: TUN/04 -> SDK/05 상단 진입
d.arrow([(x23 + NODE_W, lane_mid(2)), (step_cx(4), lane_mid(2)), (step_cx(4), y34)], OK, "ok", 1.4)

# 5b: TUN/04 상단 -> AGT/05 좌측 진입 (제어 스냅샷 조회, 점선)
d.arrow([(step_cx(3), y23), (step_cx(3), lane_mid(1)), (x14, lane_mid(1))], WARN, "warn", 1.4, dash="4 3")

# 3. 노드 카드 (Focal ACC 는 Spec.Validate 1곳)
NODES = [
    (0, 0, "portal expose", "플래그 파싱", INFO, False),
    (1, 0, "portal agent", "TOML · Apply", WARN, False),
    (2, 1, "Spec.Validate", "충돌 차단", ACC, True),
    (2, 2, "신원 로드", "0600 키 파일", INFO, False),
    (3, 2, "sdk.Expose", "다중 리스너", OK, False),
    (2, 3, "전달 조립", "RunHTTP · Proxy", OK, False),
    (1, 4, "제어 API", ":4018 Bearer", WARN, False),
    (3, 4, "relay_status", "JSON ready", OK, False),
]

for k, j, title, sub, col, is_focal in NODES:
    nx, ny = node_xy(k, j)
    if is_focal:
        d.tone(nx, ny, NODE_W, NODE_H, ACC, r=6, op="1C", sw=1.6)
    else:
        d.box(nx, ny, NODE_W, NODE_H, PAPER2, col, 1.1, r=6)
    tfam = KR if any("가" <= ch <= "힣" for ch in title) else MONO
    sfam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(nx + NODE_W // 2, ny + 23, title, 12, ACC if is_focal else INK, tfam, "middle", 600)
    d.t(nx + NODE_W // 2, ny + 43, sub, 12 if sfam == KR else 11, MUTED, sfam, "middle")

# 4. 순서 번호 배지 (빈 셀·복도에 여유 배치, 레인 구분선 y=448 회피)
badge(step_cx(1), lane_mid(1), "1a", INFO)
badge(cor01, lane_mid(1) + 30, "1b", WARN)
badge((x21 + NODE_W + x22) // 2, lane_mid(2) - 22, "2", ACC)
badge(step_cx(2) + 26, lane_top(3) - 14, "3", INFO)
badge(step_cx(3), lane_mid(3) - 24, "4", OK)
badge(step_cx(4), lane_mid(2) + 26, "5a", OK)
badge(step_cx(3) + 46, lane_mid(1), "5b", WARN)

# 5. 범례 (하단 여유 26px)
d.legend(H - 48, [
    ("CLI·신원 입력", INFO),
    ("Spec 검증 (Focal)", ACC),
    ("SDK·전달·로그", OK),
    ("Agent·제어 API", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "04-01.cli-expose-assembly.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

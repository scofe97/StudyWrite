# 사실 출처: gosuda/portal-tunnel 129b6de5 · sdk/listener.go:37,178,642-702 · portal/lease.go:33-34 · portal/transport/reverse_pool.go:16-213 · portal/transport/reverse_framing.go:14-78
# 타입 스펙: type-data-flow
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, INFO, KR, MONO

# 레이아웃 공식 (4px 격자, W = 920)
LABEL_COL_W = 128
STEP_SLOT_W = 152
RIGHT_PAD = 32
N_STEPS = 5
N_LANES = 3
HEADER_Y = 92
HEADER_H = 44
LANE_H = 112
NODE_W = 128
NODE_H = 68

W = LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 920
LANES_TOP = HEADER_Y + HEADER_H  # 136
LANES_BOT = LANES_TOP + N_LANES * LANE_H  # 472
H = LANES_BOT + 56  # 528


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
    "PORTAL-TUNNEL · REVERSE POOL & FRAMING FLOW",
    "역방향 연결 풀 보충과 첫 바이트 마커 흐름",
    "터널 슬롯 2개가 ReversePool(한도 8)에 연결을 채우고 15초마다 0x00 하트비트로 유지하며, 외부 요청 시 Acquire 후 0x01 또는 0x02+16B 마커로 활성화하고 핸드셰이크 뒤 보충합니다.",
    "시작: 슬롯 1·2 개설 · 번호(1~6)는 공급→유지→인출→마커→보충 흐름"
)

STEPS = [
    ("01", "개설", False),
    ("02", "대기열", False),
    ("03", "유휴", False),
    ("04", "인출", True),
    ("05", "브리지", False),
]
LANES = [
    ("SDK", "터널 슬롯"),
    ("POOL", "릴레이 풀"),
    ("BRG", "인그레스"),
]

# 1. 배경 레인 구획선 (범례 구분선 x1=12 sw=0.8 패턴과 겹치지 않게 x1=16 sw=0.9 사용)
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

# 2. 화살표 (노드보다 먼저 그려 z-order 유지, 직각 꺾임만 사용)
# 1. SDK/01 -> POOL/02 (오른쪽 나감 -> 아래로 꺾여 상단 진입)
x0, y0 = node_xy(0, 0)
x1, y1 = node_xy(1, 1)
d.arrow([(x0 + NODE_W, y0 + NODE_H // 2), (step_cx(1), y0 + NODE_H // 2), (step_cx(1), y1)], INFO, "info", 1.5)
d.t(step_cx(1) - 18, y0 + NODE_H // 2 - 10, "1 Offer", 11, INFO, MONO, "middle", 600)

# 2. POOL/02 -> POOL/03 (수평)
x2, y2 = node_xy(1, 2)
d.arrow([(x1 + NODE_W, lane_mid(1)), (x2, lane_mid(1))], OK, "ok", 1.5)
d.t((x1 + NODE_W + x2) // 2, lane_mid(1) - 10, "2", 11, OK, MONO, "middle", 600)

# 3. POOL/03 -> SDK/03 (수직 위로: 15s 0x00 하트비트, 라벨은 Lane 1 내부에 배치)
x3s, y3s = node_xy(0, 2)
d.arrow([(step_cx(2), y2), (step_cx(2), y3s + NODE_H)], OK, "ok", 1.5)
d.t(step_cx(2) + 10, y2 - 6, "3 0x00", 11, OK, MONO, "start", 600)

# 4. BRG/04 -> POOL/04 (수직 위로: Acquire 요청) + POOL/03 -> POOL/04 (대기 소켓 인출)
x4p, y4p = node_xy(1, 3)
x4b, y4b = node_xy(2, 3)
d.arrow([(x2 + NODE_W, lane_mid(1)), (x4p, lane_mid(1))], OK, "ok", 1.5)
d.arrow([(step_cx(3), y4b), (step_cx(3), y4p + NODE_H)], INFO, "info", 1.5)
d.t(step_cx(3) + 10, y4b - 4, "4 요청", 12, INFO, KR, "start", 600)

# 5. POOL/04 -> BRG/05 (Focal ACC: Acquire 완료 후 마커 활성화 전달)
x5b, y5b = node_xy(2, 4)
d.arrow([(x4p + NODE_W, lane_mid(1)), (step_cx(4), lane_mid(1)), (step_cx(4), y5b)], ACC, "acc", 1.8)
d.t(step_cx(4) - 8, lane_mid(1) - 10, "5 마커", 12, ACC, KR, "middle", 600)

# 6. BRG/05 -> SDK/05 (우측 복도로 올라가 핸드셰이크 후 슬롯 보충, 라벨은 빈 Lane 1 우측에 배치)
x5s, y5s = node_xy(0, 4)
corridor_x = W - 16
d.arrow(
    [(x5b + NODE_W, lane_mid(2)), (corridor_x, lane_mid(2)), (corridor_x, lane_mid(0)), (x5s + NODE_W, lane_mid(0))],
    OK, "ok", 1.5, dash="4 3"
)
d.t(corridor_x - 10, lane_top(1) + 26, "6 보충", 12, OK, KR, "end", 600)

# 3. 노드 카드 (Focal ACC 는 Acquire 1곳만)
NODES = [
    (0, 0, "슬롯 1·2", "readyTarget=2", INFO, False),
    (0, 2, "ReadStart", "60s deadline", OK, False),
    (0, 4, "종단 후 보충", "ready=1→2", OK, False),
    (1, 1, "Offer 큐", "readyLimit=8", OK, False),
    (1, 2, "keepIdle", "15s · 0x00", OK, False),
    (1, 3, "Acquire", "stop · 폐기", ACC, True),
    (2, 3, "외부 요청", "claim 10s", INFO, False),
    (2, 4, "마커·브리지", "0x01 / 0x02+16B", INFO, False),
]

for k, j, title, sub, col, is_focal in NODES:
    nx, ny = node_xy(k, j)
    if is_focal:
        d.tone(nx, ny, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.6)
    else:
        d.box(nx, ny, NODE_W, NODE_H, PAPER2, col, 1.1, r=6)
    tfam = KR if any("가" <= ch <= "힣" for ch in title) else MONO
    sfam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(nx + NODE_W // 2, ny + 28, title, 12, ACC if is_focal else INK, tfam, "middle", 600)
    d.t(nx + NODE_W // 2, ny + 50, sub, 12 if sfam == KR else 11, MUTED, sfam, "middle")

# 범례 (하단 여유 20px 확보)
d.legend(H - 44, [
    ("연결 개설·요청", INFO),
    ("대기 풀·0x00·보충", OK),
    ("Acquire·마커 활성화", ACC),
])

out_path = Path(__file__).resolve().parent.parent / "01-01.reverse-pool.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

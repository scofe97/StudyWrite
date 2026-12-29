# 본문 요구: §2 Upgrade 요청 직후 붙어 온 초기 프레임 18B 가 bufio.Reader 내부 버퍼에 남아 있을 때, 직접 conn.Read() 호출(유실·깨짐)과 bufferedConn 래퍼(rw.Reader 우선 비우기 → 무손실 전달) 상하 비교 흐름.
# 사실 출처: go1.25.1 src/net/http/server.go:199-201, 327-333, 1041, serve_test.go:6149-6230, Go 1.25.1 로컬 실측(Buffered()=18)
# 타입 스펙: type-data-flow
# 축약 메모: 상하 2트랙 비교(viewBox 폭 920)를 위해 4단계 데이터 흐름 공식을 148x72 노드 크기로 확장해 12px 이상 한글 가독성 확보
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# ── Parametric layout constants (all multiples of 4) ────────────────────────
LABEL_COL_W = 128
STEP_SLOT_W = 184
LEFT_PAD = 24
RIGHT_PAD = 32
N_STEPS = 4
N_LANES = 2

W = LEFT_PAD + LABEL_COL_W + N_STEPS * STEP_SLOT_W + RIGHT_PAD  # 24 + 128 + 736 + 32 = 920
HEADER_Y = 96
HEADER_H = 56
LANE_H = 148
LEGEND_Y = HEADER_Y + HEADER_H + N_LANES * LANE_H + 16  # 96 + 56 + 296 + 16 = 464
H = LEGEND_Y + 48  # 512 (하단 여유 >= 24px)

NODE_W = 148
NODE_H = 72


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def step_cx(j):
    return LEFT_PAD + LABEL_COL_W + j * STEP_SLOT_W + STEP_SLOT_W // 2


def node_x(j):
    return step_cx(j) - NODE_W // 2


def lane_y_top(k):
    return HEADER_Y + HEADER_H + k * LANE_H


def lane_y_mid(k):
    return lane_y_top(k) + LANE_H // 2


def node_y(k):
    return lane_y_mid(k) - NODE_H // 2 + 8


d = D(
    W,
    H,
    "HIJACK BUFFERED BYTES PITFALL COMPARISON",
    "Hijack() 직후 bufio.Reader 잔여 18B 유실 vs 래퍼 비교",
    "Upgrade 요청과 함께 도착한 초기 18B 가 bufio.Reader 에 남았을 때 직접 conn.Read() 호출의 유실 경로와 bufferedConn 래퍼의 무손실 경로 비교",
    "readRequest() 가 선독한 18B 는 bufio.Reader 에 남으므로 conn.Read() 직독 대신 rw.Reader 를 먼저 비워야 합니다",
)

# ── Step headers (01~04) ────────────────────────────────────────────────────
STEPS = [
    ("01", "TCP 수신", False),
    ("02", "Hijack 직후", False),
    ("03", "읽기 분기", True),
    ("04", "앱 수신 결과", False),
]

for j, (num, lab, focal) in enumerate(STEPS):
    cx = step_cx(j)
    if focal:
        d.box(cx - 22, HEADER_Y + 4, 44, 20, fill=f"{ACC}28", stroke=ACC, sw=1.2, r=9)
        d.t(cx, HEADER_Y + 18, num, 11, ACC, MONO, "middle", 700)
        d.t(cx, HEADER_Y + 42, lab, 12, ACC, KR, "middle", 600)
    else:
        d.box(cx - 22, HEADER_Y + 4, 44, 20, fill=PAPER2, stroke=RULE, sw=0.9, r=9)
        d.t(cx, HEADER_Y + 18, num, 11, INK, MONO, "middle", 600)
        d.t(cx, HEADER_Y + 42, lab, 12, MUTED, KR, "middle", 600)

# 시작 요청 트리거 (좌측 상단 빈 공간, step 01 앞)
d.t(LEFT_PAD + LABEL_COL_W // 2, HEADER_Y + 18, "시작: Upgrade+18B", 12, INFO, KR, "middle", 600)
d.t(LEFT_PAD + LABEL_COL_W // 2, HEADER_Y + 38, "단일 write 도착", 12, MUTED, KR, "middle")

# ── Lanes background & dividers ─────────────────────────────────────────────
LANES = [
    ("경로 A", "직접 conn.Read", BAD),
    ("경로 B", "bufferedConn", OK),
]

grid_left = LEFT_PAD
grid_right = W - RIGHT_PAD
d.line(grid_left, lane_y_top(0), grid_right, lane_y_top(0), RULE, 0.8)
d.line(grid_left, lane_y_top(1), grid_right, lane_y_top(1), RULE, 0.8)
d.line(grid_left, lane_y_top(2), grid_right, lane_y_top(2), RULE, 0.8)
d.line(LEFT_PAD + LABEL_COL_W, lane_y_top(0), LEFT_PAD + LABEL_COL_W, lane_y_top(2), RULE, 0.8)

# Lane labels
for k, (top_lab, bot_lab, col) in enumerate(LANES):
    lx = LEFT_PAD + LABEL_COL_W // 2
    my = lane_y_mid(k)
    d.box(LEFT_PAD + 8, my - 28, LABEL_COL_W - 16, 56, fill=f"{col}10", stroke=col, sw=0.9, r=6)
    d.t(lx, my - 4, top_lab, 12, col, KR, "middle", 600)
    d.t(lx, my + 16, bot_lab, 12, MUTED, _fam(bot_lab), "middle")

# ── Arrows (z-order: draw before nodes, horizontal only, numbered A1~A3 / B1~B3) ─
ARROWS = [
    # Track A
    (0, 0, 1, "A1", INFO, "info"),
    (0, 1, 2, "A2", BAD, "bad"),
    (0, 2, 3, "A3", BAD, "bad"),
    # Track B
    (1, 0, 1, "B1", INFO, "info"),
    (1, 1, 2, "B2", ACC, "acc"),
    (1, 2, 3, "B3", OK, "ok"),
]

for k, j1, j2, tag, col, mk in ARROWS:
    x1 = node_x(j1) + NODE_W
    x2 = node_x(j2) - 2
    y = node_y(k) + NODE_H // 2
    d.arrow([(x1, y), (x2, y)], c=col, m=mk, sw=1.5)
    mx = (x1 + x2) / 2
    d.t(mx, y - 10, tag, 11, col, MONO, "middle", 600)

# ── Nodes ───────────────────────────────────────────────────────────────────
NODES = [
    # Track A (위 — 직접 conn.Read, 18B 유실)
    (0, 0, "Upgrade + 18B", "소켓 1회 수신", INFO, False),
    (0, 1, "bufr: 18B 잔류", "소켓: FRAME2", WARN, False),
    (0, 2, "conn.Read()", "18B 버퍼 우회", BAD, False),
    (0, 3, "FRAME2 만 수신", "18B 유실 · 깨짐", BAD, False),
    # Track B (아래 — bufferedConn 래퍼, 무손실)
    (1, 0, "Upgrade + 18B", "소켓 1회 수신", INFO, False),
    (1, 1, "bufr: 18B 잔류", "소켓: FRAME2", WARN, False),
    (1, 2, "bufferedConn", "Buffered()=18B", ACC, True),
    (1, 3, "18B + FRAME2", "무손실 전달", OK, False),
]

for k, j, title, sub, col, focal in NODES:
    x = node_x(j)
    y = node_y(k)
    sw = 1.6 if focal else 1.1
    op = "1E" if focal else "12"
    d.box(x, y, NODE_W, NODE_H, fill=PAPER, stroke=PAPER, sw=0, r=6)
    d.tone(x, y, NODE_W, NODE_H, col, r=6, op=op, sw=sw)
    d.t(x + NODE_W // 2, y + 29, title, 12, INK if not focal else ACC, _fam(title), "middle", 600)
    d.t(x + NODE_W // 2, y + 51, sub, 12, MUTED, _fam(sub), "middle")

# ── Legend ──────────────────────────────────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("공통 수신", INFO),
        ("bufr 잔류 18B", WARN),
        ("직독 유실", BAD),
        ("래퍼 분기 (focal)", ACC),
        ("무손실 전달", OK),
    ],
)

out_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "03-06.buffered-bytes-pitfall.svg")
)
d.save(out_path)

# 01-03 §2 3계층 디렉터리 동명 마스킹과 단일 사전순 병합 흐름.
# 타입 스펙: type-data-flow — 3개 입력 계층(/etc·/run·/usr/lib)에서 수집한 파일이 동명 마스킹을 거쳐 디렉터리 무관 단일 사전순으로 합쳐지는 데이터 흐름.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, INFO, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 580
d = D(W, H, "UAPI.6 · DROP-IN MERGE PIPELINE",
      "3계층 동명 마스킹과 단일 사전순 병합",
      "3계층 디렉터리(/etc, /run, /usr/lib)의 드롭인 파일이 동명 우선순위 마스킹을 거친 뒤 디렉터리 구분 없이 단일 파일명 사전순으로 정렬되어 적용되는 데이터 흐름.",
      "디렉터리 우선순위는 동명 파일을 가릴 때만 작동하고, 남은 파일은 디렉터리와 무관하게 파일명 사전순으로 합쳐집니다")

# Parametric grid (§2 type-data-flow, all coordinates multiples of 4)
LABEL_W = 148
SLOT_W = 196
NODE_W, NODE_H = 156, 68
HDR_Y, HDR_H = 92, 52
LANE_H = 92
N_LANES = 4

def step_cx(j): return LABEL_W + j * SLOT_W + SLOT_W // 2        # 246, 442, 638, 834 -> align 4:
LABEL_W = 144
SLOT_W = 196
NODE_W = 156
def step_cx(j): return LABEL_W + j * SLOT_W + SLOT_W // 2        # 242 -> make LABEL_W=148, SLOT_W=196 -> 246; use LABEL_W=144, SLOT_W=200, W=960 -> 244, 444, 644, 844
SLOT_W = 200
def step_cx(j): return LABEL_W + j * SLOT_W + SLOT_W // 2        # 244, 444, 644, 844 (last right = 922 <= 948)
def node_x(j):  return step_cx(j) - NODE_W // 2                  # 166 -> use NODE_W=152 -> 168, 368, 568, 768 (gap=48)
NODE_W = 152
def node_x(j):  return step_cx(j) - NODE_W // 2                  # 168, 368, 568, 768
def lane_top(k): return HDR_Y + HDR_H + k * LANE_H               # 144, 236, 328, 420
def node_y(k):  return lane_top(k) + 12                          # 156, 248, 340, 432

LANES_BOT = lane_top(N_LANES)                                    # 512

# 1. Background lane tints & dividers (sw=0.6 so dd-lint only treats legend sw=0.8 as separator)
for k in range(N_LANES):
    if k % 2 == 0:
        d.o.append(f'<rect x="12" y="{lane_top(k)}" width="{W - 24}" height="{LANE_H}" fill="{INK}05"/>')
    d.line(16, lane_top(k), W - 16, lane_top(k), RULE, 0.6)
d.line(16, LANES_BOT, W - 16, LANES_BOT, RULE, 0.6)
d.line(LABEL_W, HDR_Y, LABEL_W, LANES_BOT, RULE, 0.6)

# Start trigger in top-left header corner
d.t(20, 110, "시작 트리거", 13, MUTED, KR, "start", 600)
d.t(20, 130, "sysctl --system", 11, INFO, MONO, "start", 600)

# Step headers (Step 2 focal)
steps = [
    ("01", "3계층 수집", False),
    ("02", "동명 가리기", False),
    ("03", "단일 사전순", True),
    ("04", "유효 설정", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    col = ACC if focal else INK
    fill = f"{ACC}28" if focal else f"{INK}16"
    stroke = ACC if focal else RULE
    d.o.append(f'<rect x="{cx - 20}" y="{HDR_Y + 2}" width="40" height="18" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.0"/>')
    d.t(cx, HDR_Y + 15, num, 11, col, MONO, "middle", 600)
    d.t(cx, HDR_Y + 38, lab, 13, ACC if focal else MUTED, KR, "middle", 600 if focal else 400)

# Lane labels (13px KR >= 1.3% of 960; centered at x=80 inside 16..144)
lane_meta = [
    ("/etc/*.d/", "관리자 · 1순위", OK),
    ("/run/*.d/", "런타임 · 2순위", WARN),
    ("/usr/lib/*.d/", "패키지 · 3순위", INFO),
    ("병합 테이블", "최종 유효 순서", INK),
]
for k, (top_txt, sub_txt, col) in enumerate(lane_meta):
    ym = lane_top(k) + LANE_H // 2
    fam = MONO if top_txt.startswith("/") else KR
    sz = 12 if fam == MONO else 13
    d.t(80, ym - 4, top_txt, sz, col, fam, "middle", 600)
    d.t(80, ym + 18, sub_txt, 13, MUTED, KR, "middle")

# 2. Orthogonal arrows BEFORE all node boxes (z-order rule)
# Step 0 (Lanes 0, 1, 2) -> Step 1 Lane 3 (zero crossings: x=464, 432, 400)
x0_r = node_x(0) + NODE_W                                        # 320
y_s1_top = node_y(3) - 2                                         # 430

d.arrow([(x0_r, node_y(0) + 34), (464, node_y(0) + 34), (464, y_s1_top)], OK, "ok", 1.4)
d.arrow([(x0_r, node_y(1) + 34), (432, node_y(1) + 34), (432, y_s1_top)], WARN, "warn", 1.4)
d.arrow([(x0_r, node_y(2) + 34), (400, node_y(2) + 34), (400, y_s1_top)], INFO, "info", 1.4)

d.t(392, node_y(0) + 20, "1  전체 파일 수집", 13, MUTED, KR, "middle", 600)

# Step 1 Lane 3 -> Step 2 Lane 2 (masked out 50-vendor.conf, dashed BAD)
x1_r = node_x(1) + NODE_W                                        # 520
x2_l = node_x(2)                                                 # 568
d.arrow([(x1_r, node_y(3) + 18), (544, node_y(3) + 18), (544, node_y(2) + 34), (x2_l - 2, node_y(2) + 34)], BAD, "bad", 1.3, dash="4 3")
d.t(536, node_y(2) + 20, "2a 제외", 13, BAD, KR, "end", 600)

# Step 1 Lane 3 -> Step 2 Lane 3 (FOCAL accent arrow)
y_flow = node_y(3) + 46                                          # 478
d.arrow([(x1_r, y_flow), (x2_l - 2, y_flow)], ACC, "acc", 1.6)
d.t((x1_r + x2_l) // 2, y_flow - 10, "2b", 12, ACC, MONO, "middle", 600)

# Step 2 Lane 3 -> Step 3 Lane 3 (final effective table)
x2_r = node_x(2) + NODE_W                                        # 720
x3_l = node_x(3)                                                 # 768
d.arrow([(x2_r, y_flow), (x3_l - 2, y_flow)], OK, "ok", 1.4)
d.t((x2_r + x3_l) // 2, y_flow - 10, "3", 12, OK, MONO, "middle", 600)

# 3. Node boxes
x0, y0 = node_x(0), node_y(0)
d.tone(x0, y0, NODE_W, NODE_H, OK, r=6, op="12", sw=1.1)
d.t(x0 + NODE_W // 2, y0 + 24, "50-vendor(/dev/null)", 11, BAD, MONO, "middle", 600)
d.t(x0 + NODE_W // 2, y0 + 48, "90-local.conf", 12, INK, MONO, "middle", 600)

y1 = node_y(1)
d.tone(x0, y1, NODE_W, NODE_H, WARN, r=6, op="12", sw=1.1)
d.t(x0 + NODE_W // 2, y1 + 26, "20-runtime.conf", 12, INK, MONO, "middle", 600)
d.t(x0 + NODE_W // 2, y1 + 48, "임시 오버라이드", 13, MUTED, KR, "middle")

y2 = node_y(2)
d.tone(x0, y2, NODE_W, NODE_H, INFO, r=6, op="12", sw=1.1)
d.t(x0 + NODE_W // 2, y2 + 24, "10-default.conf", 12, INK, MONO, "middle", 600)
d.t(x0 + NODE_W // 2, y2 + 48, "50-vendor.conf", 12, MUTED, MONO, "middle")

x1, y3 = node_x(1), node_y(3)
d.tone(x1, y3, NODE_W, NODE_H, INFO, r=6, op="12", sw=1.1)
d.t(x1 + NODE_W // 2, y3 + 25, "동명 우선 가리기", 13, INK, KR, "middle", 600)
d.t(x1 + NODE_W // 2, y3 + 48, "/etc > /run > /usr", 11, MUTED, MONO, "middle")

x2 = node_x(2)
d.tone(x2, y2, NODE_W, NODE_H, BAD, r=6, op="12", sw=1.1)
d.t(x2 + NODE_W // 2, y2 + 24, "50-vendor.conf", 12, BAD, MONO, "middle", 600)
d.t(x2 + NODE_W // 2, y2 + 48, "마스킹 제외", 13, MUTED, KR, "middle")

# Step 2 Lane 3 (FOCAL)
d.tone(x2, y3, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.5)
d.t(x2 + NODE_W // 2, y3 + 20, "10-default.conf", 11, INK, MONO, "middle")
d.t(x2 + NODE_W // 2, y3 + 38, "20-runtime.conf", 11, INK, MONO, "middle")
d.t(x2 + NODE_W // 2, y3 + 56, "90-local.conf", 11, ACC, MONO, "middle", 600)

# Step 3 Lane 3
x3 = node_x(3)
d.tone(x3, y3, NODE_W, NODE_H, OK, r=6, op="14", sw=1.2)
d.t(x3 + NODE_W // 2, y3 + 25, "최종 적용 순서", 13, OK, KR, "middle", 600)
d.t(x3 + NODE_W // 2, y3 + 48, "10 → 20 → 90", 12, INK, MONO, "middle", 600)

# Legend (y=536, bottom margin = 580 - 560 = 20 >= 16)
d.legend(536, [
    ("단일 사전순 (핵심)", ACC),
    ("관리자 영구 · 적용", OK),
    ("런타임 임시", WARN),
    ("패키지 기본 · 가리기", INFO),
    ("마스킹 제외", BAD),
])
d.save("01-03.three-tier-merge.svg")

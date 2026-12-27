# 02-01 §3 Docker 컨테이너 플랫폼 — 이미지 빌드·로컬 실행·레지스트리 배포·타 호스트 실행 흐름
# 타입 스펙: type-data-flow — 개발자 호스트(DEV)·이미지 레지스트리(REG)·타 Docker 호스트(HOST) 3개 역할 레인과
#           4개 단계(BUILD · LOCAL/PUSH · PULL · RUN)에서 이미지 아티팩트(myorg/app:1.0)가 흐르는 두 갈래를 보인다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 980, 560
assert W % 4 == 0 and H % 4 == 0

LABEL_W = 128
N_STEPS = 4
STEP_W = 208
RIGHT_PAD = 20
assert LABEL_W + N_STEPS * STEP_W + RIGHT_PAD == W

Y_START = 96
HEADER_H = 44
Y_LANES = Y_START + HEADER_H   # 140
LANE_H = 120
N_LANES = 3
Y_END = Y_LANES + N_LANES * LANE_H  # 500
NODE_W, NODE_H = 152, 84
NODE_PAD = (LANE_H - NODE_H) // 2   # 18
LEG_Y = 516
assert H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def step_cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_cy(k):
    return Y_LANES + k * LANE_H + LANE_H // 2


def node_rect(k, j):
    return step_cx(j) - NODE_W // 2, Y_LANES + k * LANE_H + NODE_PAD, NODE_W, NODE_H


d = D(W, H, "KUBERNETES IN ACTION · 02-01",
      "Docker 이미지 빌드 · 로컬 실행 · 레지스트리 배포 흐름",
      "개발자 호스트에서 Dockerfile 로 myorg/app:1.0 이미지를 빌드한 뒤 레지스트리 없이 로컬에서 바로 실행하거나(2a), "
      "공개(Docker Hub)·비공개 레지스트리에 push(2b)하여 다른 Docker 호스트가 pull(3)·run(4)으로 격리 컨테이너를 띄운다.",
      lead="시작: Dockerfile — 빌드한 이미지는 로컬 바로 실행(2a) 또는 레지스트리 배포(2b→4) 두 갈래로 이어집니다")

# ── 1. 단계 헤더 (01..04, 02 LOCAL/PUSH 가 유일한 Focal) ───────────────────
steps = [
    ("01", "BUILD", False),
    ("02", "LOCAL / PUSH", True),
    ("03", "PULL", False),
    ("04", "RUN", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    c = ACC if focal else MUTED
    fill = f"{ACC}24" if focal else f"{INK}14"
    d.o.append(f'<rect x="{cx - 18}" y="{Y_START + 2}" width="36" height="16" rx="8" '
               f'fill="{fill}" stroke="{c}" stroke-width="0.9"/>')
    d.t(cx, Y_START + 13, num, 10, ACC if focal else INK, MONO, "middle", 600)
    d.t(cx, Y_START + 33, lab, 10, ACC if focal else MUTED, MONO, "middle", 600)

# ── 2. 역할 레인 (3개) ───────────────────────────────────────────────────
lanes = [
    ("개발자 호스트", "DEV", INFO),
    ("이미지 레지스트리", "REG", ACC),
    ("타 Docker 호스트", "HOST", OK),
]
for k, (name, code, col) in enumerate(lanes):
    ly = Y_LANES + k * LANE_H
    if k % 2 == 1:
        d.o.append(f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" height="{LANE_H}" '
                   f'fill="{PAPER2}" opacity="0.55"/>')
    d.line(16, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + 46, code, 10, col, MONO, "middle", 600)
    d.t(LABEL_W // 2, ly + 68, name, 13, INK, KR, "middle", 600)

d.line(16, Y_END, W - 16, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_START, LABEL_W, Y_END, RULE, 0.8)

# ── 3. 화살표 먼저 그림 (z-order 규칙, 2점 화살표 간격 56px 동일) ──────────
x00, y00, w00, h00 = node_rect(0, 0)
x01, y01, w01, h01 = node_rect(0, 1)
x11, y11, w11, h11 = node_rect(1, 1)
x22, y22, w22, h22 = node_rect(2, 2)
x23, y23, w23, h23 = node_rect(2, 3)

# 2a: (DEV, 01) → (DEV, 02) 로컬 바로 실행
d.arrow([(x00 + w00 + 2, lane_cy(0)), (x01 - 2, lane_cy(0))], INFO, "info", 1.5, "5 4")
d.t((x00 + w00 + x01) // 2, lane_cy(0) - 14, "2a. run", 11, INFO, MONO, "middle", 600)

# 2b (Focal 교차 레인 화살표): (DEV, 01) → (REG, 02) docker push
d.arrow([(step_cx(0), y00 + h00 + 2), (step_cx(0), lane_cy(1)), (x11 - 2, lane_cy(1))], ACC, "acc", 1.8)
d.t((step_cx(0) + x11) // 2, lane_cy(1) - 14, "2b. docker push", 12, ACC, MONO, "middle", 600)

# 3: (REG, 02) → (HOST, 03) docker pull
d.arrow([(step_cx(1), y11 + h11 + 2), (step_cx(1), lane_cy(2)), (x22 - 2, lane_cy(2))], OK, "ok", 1.6)
d.t((step_cx(1) + x22) // 2, lane_cy(2) - 14, "3. docker pull", 12, OK, MONO, "middle", 600)

# 4: (HOST, 03) → (HOST, 04) docker run
d.arrow([(x22 + w22 + 2, lane_cy(2)), (x23 - 2, lane_cy(2))], OK, "ok", 1.6)
d.t((x22 + w22 + x23) // 2, lane_cy(2) - 14, "4. run", 11, OK, MONO, "middle", 600)

# ── 4. 노드 정의 (빈 셀은 미표시) ────────────────────────────────────────
nodes = [
    (0, 0, "1. 이미지 빌드", "Dockerfile · BuildKit", "myorg/app:1.0", False, INFO),
    (0, 1, "로컬 바로 실행", "레지스트리 미경유", "로컬 테스트 컨테이너", False, INFO),
    (1, 1, "레지스트리 저장", "myorg/app:1.0", "공개(Hub) · 비공개", True, ACC),
    (2, 2, "이미지 내려받기", "myorg/app:1.0", "레이어 캐시 재사용", False, OK),
    (2, 3, "컨테이너 실행", "격리 프로세스", "CPU · 메모리 제한", False, OK),
]

for k, j, title, l1, l2, focal, col in nodes:
    x, y, w, h = node_rect(k, j)
    cx = step_cx(j)
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
    else:
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.1)
        t_col = col
    d.t(cx, y + 24, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 48, l1, 13 if has_kr(l1) else 11, INK if focal else MUTED, KR if has_kr(l1) else MONO, "middle")
    d.t(cx, y + 70, l2, 13 if has_kr(l2) else 11, MUTED, KR if has_kr(l2) else MONO, "middle")

d.legend(LEG_Y, [
    ("개발자 · 로컬 실행", INFO),
    ("레지스트리 저장 (핵심)", ACC),
    ("타 호스트 pull · 실행", OK),
])
d.save("02-01-docker-flow.svg")
print("ok docker-flow")

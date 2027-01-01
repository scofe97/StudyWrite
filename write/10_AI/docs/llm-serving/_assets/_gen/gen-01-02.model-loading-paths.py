"""대용량 모델 가중치 적재 4경로 비교 데이터 흐름 (번들링·공유 PVC·runai_streamer·ModelPack+Dragonfly)."""
# 타입 스펙: type-data-flow
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO

# type-data-flow §2 parametric formulas (본문 폭 880~1000 내 확대 적용)
label_col_w = 148
step_slot_w = 152
right_pad = 36
n_steps = 5
n_lanes = 4

W = label_col_w + n_steps * step_slot_w + right_pad  # 944
header_top = 92
header_h = 44
lane_h = 104
legend_h = 96
H = header_top + header_h + n_lanes * lane_h + legend_h  # 648

def lane_y_top(k):
    return header_top + header_h + k * lane_h

def lane_y_mid(k):
    return lane_y_top(k) + 28 + 33

def step_cx(j):
    return label_col_w + j * step_slot_w + step_slot_w / 2

node_w = 122
node_h = 66

def node_x(j):
    return step_cx(j) - node_w / 2

def node_y(k):
    return lane_y_top(k) + 28

def is_kr(s):
    return any('가' <= ch <= '힣' for ch in str(s))

d = D(
    W, H,
    "MODEL WEIGHT LOADING · 4-PATH DATA FLOW",
    "대용량 모델 가중치 적재 4경로 병목 비교",
    "이미지 번들링, 공유 PVC, runai_streamer, ModelPack과 ImageVolume 및 Dragonfly P2P가 원본 저장소에서 GPU VRAM까지 거치는 단계와 동시 확장 병목 지점 비교",
    lead="20대 동시 확장 시 중앙 원본 병목이 어디서 터지고 Dragonfly P2P가 어느 단계에서 분산하는지 보여 줍니다",
)

# 1. 배경 격자 및 레인 구분
for k in range(n_lanes):
    yt = lane_y_top(k)
    if k % 2 == 0:
        d.o.append(f'<rect x="0" y="{yt}" width="{W}" height="{lane_h}" fill="{INK}05"/>')
    d.line(16, yt, W - 20, yt, RULE, 0.8)
legend_y_top = header_top + header_h + n_lanes * lane_h
d.line(16, legend_y_top, W - 20, legend_y_top, RULE, 0.8)
d.line(label_col_w, header_top, label_col_w, legend_y_top, RULE, 0.8)

# 2. 단계 헤더 (focal step 1개: 03)
steps = [
    ("01", "원본 저장소", False),
    ("02", "전송 · 초기 수신", False),
    ("03", "버퍼 · P2P 복제", True),
    ("04", "읽기 · 마운트", False),
    ("05", "GPU VRAM", False),
]
for j, (num, lab, focal) in enumerate(steps):
    cx = step_cx(j)
    cf = f"{ACC}33" if focal else f"{INK}1E"
    ct = ACC if focal else INK
    lt = ACC if focal else MUTED
    d.o.append(f'<rect x="{cx-18}" y="{header_top+4}" width="36" height="18" rx="9" fill="{cf}"/>')
    d.t(cx, header_top + 17, num, 11, ct, MONO, "middle", 600)
    d.t(cx, header_top + 38, lab, 13, lt, KR, "middle", 600 if focal else 400)

# 3. 레인 라벨
lanes = [
    ("IMG", "이미지 번들링", "A · 결합 배포"),
    ("PVC", "공유 PVC", "B · RWX 공유"),
    ("STR", "runai_streamer", "C · S3 직결"),
    ("P2P", "ModelPack · P2P", "D · OCI 분산"),
]
for k, (key, nm, sub) in enumerate(lanes):
    ym = lane_y_mid(k)
    d.t(label_col_w / 2, ym - 4, nm, 13, INK if k == 3 else MUTED, KR if is_kr(nm) else MONO, "middle", 600)
    d.t(label_col_w / 2, ym + 14, sub, 13, MUTED, KR, "middle")

# 4. 화살표 먼저 (z-order: 노드 아래, 직교 단일 방향, 상태색 4종 제한 준수)
def edge(k, j1, j2, c=MUTED, m="ar", sw=1.4, focal_label=None):
    x1 = node_x(j1) + node_w
    x2 = node_x(j2)
    y = lane_y_mid(k)
    d.arrow([(x1, y), (x2, y)], c, m, sw)
    if focal_label:
        mx = (x1 + x2) / 2
        # 레인 구분선(lane_y_top)과 노드 상단(lane_y_top+28) 사이 빈 공간에 배치
        ly = lane_y_top(k) + 20
        d.o.append(f'<rect x="{mx-36}" y="{ly-14}" width="72" height="16" rx="2" fill="{PAPER}"/>')
        d.t(mx, ly - 1, focal_label, 13, ACC, KR, "middle", 600)

edge(0, 0, 1, MUTED, "ar", 1.3)
edge(0, 1, 4, BAD, "bad", 1.3)

edge(1, 0, 3, WARN, "warn", 1.3)
edge(1, 3, 4, WARN, "warn", 1.3)

edge(2, 0, 2, INFO, "info", 1.3)
edge(2, 2, 4, INFO, "info", 1.3)

edge(3, 0, 1, MUTED, "ar", 1.3)
edge(3, 1, 2, ACC, "acc", 1.7, focal_label="조각 복제")
edge(3, 2, 3, MUTED, "ar", 1.3)
edge(3, 3, 4, MUTED, "ar", 1.3)

# 5. 노드 (빈 칸은 아무것도 그리지 않음, focal 1곳: P2P Step 2)
nodes = [
    # Lane 0: IMG
    (0, 0, "IMG", "OCI 레지스트리", "런타임+가중치", None, None, "FL"),
    (0, 1, "IMG", "디스크 압축 해제", "DiskPressure", BAD, "FL", "FL"),
    (0, 4, "IMG", "GPU VRAM", "적재 완료", None, "FL", None),
    # Lane 1: PVC
    (1, 0, "PVC", "공유 스토리지", "NFS · Lustre", None, None, "FL"),
    (1, 3, "PVC", "동시 IOPS 읽기", "대역폭 병목", WARN, "FL", "FL"),
    (1, 4, "PVC", "GPU VRAM", "적재 완료", None, "FL", None),
    # Lane 2: STR
    (2, 0, "STR", "객체 스토리지", "S3 · MinIO", None, None, "FL"),
    (2, 2, "STR", "CPU 버퍼", "로컬 디스크 생략", INFO, "FL", "LS"),
    (2, 4, "STR", "GPU VRAM", "텐서 직결", None, "LS", None),
    # Lane 3: P2P
    (3, 0, "P2P", "Harbor · OCI", "ModelPack 분리", None, None, "FL"),
    (3, 1, "P2P", "Seed Peer", "원본 1회 수신", None, "FL", "LS"),
    (3, 2, "P2P", "내부 Peer P2P", "CRI 미러 분산", "FOCAL", "LS", "FL"),
    (3, 3, "P2P", "ImageVolume", "읽기 전용 마운트", None, "FL", "FL"),
    (3, 4, "P2P", "GPU VRAM", "적재 완료", None, "FL", None),
]

CHIP_C = {"FL": "#9c6b50", "LS": "#4a7c59"}

for k, j, key, title, sub, col, cin, cout in nodes:
    x, y = node_x(j), node_y(k)
    cx = step_cx(j)
    if col == "FOCAL":
        d.tone(x, y, node_w, node_h, ACC, r=6, op="1E", sw=1.6)
        tc = ACC
    elif col:
        d.tone(x, y, node_w, node_h, col, r=6, op="18", sw=1.2)
        tc = col
    else:
        d.box(x, y, node_w, node_h, PAPER2, RULE, 1.0, r=6)
        tc = INK
    d.t(x + 8, y + 14, key, 10, tc if col else MUTED, MONO, "start", 600)
    d.t(cx, y + 34, title, 13, tc if col else INK, KR if is_kr(title) else MONO, "middle", 600)
    d.t(cx, y + 51, sub, 13, MUTED, KR if is_kr(sub) else MONO, "middle")
    if cin:
        d.o.append(f'<rect x="{x+6}" y="{y+node_h-11}" width="22" height="10" rx="3" fill="{CHIP_C[cin]}"/>')
        d.t(x + 17, y + node_h - 3, cin, 7, INK, MONO, "middle", 700)
    if cout:
        d.o.append(f'<rect x="{x+node_w-28}" y="{y+node_h-11}" width="22" height="10" rx="3" fill="{CHIP_C[cout]}"/>')
        d.t(x + node_w - 17, y + node_h - 3, cout, 7, INK, MONO, "middle", 700)

# D경로 ImageVolume 노드 상단 전제 칩 (containerd 미지원 · CRI-O 전제)
iv_cx = step_cx(3)
iv_cy = lane_y_top(3) + 5
d.o.append(f'<rect x="{iv_cx-42}" y="{iv_cy}" width="84" height="18" rx="9" fill="{INK}1E" stroke="{RULE}" stroke-width="0.8"/>')
d.t(iv_cx, iv_cy + 13, "CRI-O 전제", 12, INK, KR, "middle", 600)

# 6. 범례 (바닥 여유 확보)
d.legend(legend_y_top + 12, [
    ("디스크 병목", BAD),
    ("IOPS 병목", WARN),
    ("디스크 생략", INFO),
    ("P2P 분산", ACC),
])
d.t(100, legend_y_top + 68, "데이터 칩: FL=파일·아티팩트 · LS=스트림(조각)   |   왼쪽 칩=입력 · 오른쪽 칩=출력", 13, MUTED, KR, "start")

d.save(str(_HERE.parent / "01-02.model-loading-paths.svg"))

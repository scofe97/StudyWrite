# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
# 04-02.oci-resources-to-cgroup — kubelet resources.limits 와 OCI config.json 이 runc 변환을 거쳐 cgroup v2 파일로 기록되는 흐름
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 이상(kr-ratio >= 1.3%) 보장을 위한 로컬 래퍼."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 40


W, H = 960, 504
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "DEVOPS · CONTAINER · 04-02 DATA FLOW",
    "OCI config.json 과 kubelet 한도의 cgroup v2 변환 흐름",
    "Pod resources.limits 선언이 OCI linux.resources 와 kubelet unified 맵을 거쳐 runc 의 swap-limit 변환 후 커널 cgroup v2 파일과 OOM 범위 강제로 이어지는 흐름",
    lead="runc 는 v1 식 swap 값에서 limit 를 빼 memory.swap.max 를 쓰고, kubelet 은 unified 로 oom.group=1 을 더한다",
)

LANE_X, LANE_W = 16, 112
COL_X0, SLOT, CARD_W, CARD_H = 140, 164, 140, 68
STEP_Y = 96
LANE_Y0, LANE_STRIDE = 144, 96

STEPS = [
    ("1", "선언", False),
    ("2", "OCI 스펙", False),
    ("3", "runc 변환", True),
    ("4", "파일 기록", False),
    ("5", "커널 강제", False),
]

LANES = [
    ("kubelet", "Pod 스펙"),
    ("OCI · runc", "컨테이너 런타임"),
    ("커널 v2", "/sys/fs/cgroup"),
]


def col_x(c):
    return COL_X0 + SLOT * c


def col_cx(c):
    return col_x(c) + CARD_W // 2


def lane_y(r):
    return LANE_Y0 + LANE_STRIDE * r + 14


# 1. Background lane dividers & alternating tints
for r in range(len(LANES)):
    y = LANE_Y0 + LANE_STRIDE * r
    if r % 2 == 0:
        d.o.append(f'<rect x="{LANE_X + LANE_W}" y="{y}" width="{W - LANE_X - LANE_W - 16}" height="{LANE_STRIDE}" fill="#F5F5F306"/>')
    d.line(LANE_X, y, W - 16, y, RULE, 0.8)
d.line(LANE_X, LANE_Y0 + len(LANES) * LANE_STRIDE, W - 16, LANE_Y0 + len(LANES) * LANE_STRIDE, RULE, 0.8)

# 2. Step header pills
for idx, (num, label, is_focal) in enumerate(STEPS):
    cx = col_cx(idx)
    fill = f"{ACC}24" if is_focal else PAPER2
    stroke = ACC if is_focal else RULE
    d.box(cx - 58, STEP_Y, 116, 28, fill, stroke, 1.4 if is_focal else 0.9, 14)
    d.t(cx, STEP_Y + 18, f"{num} · {label}", 13, ACC if is_focal else INK, KR, "middle", 600)

# 3. Lane labels
for r, (nm, sub) in enumerate(LANES):
    y = LANE_Y0 + LANE_STRIDE * r + 6
    d.box(LANE_X, y, LANE_W, LANE_STRIDE - 12, PAPER2, RULE, 0.9, 6)
    nm_kr = any("가" <= c <= "힣" for c in nm)
    sub_kr = any("가" <= c <= "힣" for c in sub)
    d.t(LANE_X + LANE_W // 2, y + 34, nm, 13, INK, KR if nm_kr else MONO, "middle", 600)
    d.t(LANE_X + LANE_W // 2, y + 58, sub, 13 if sub_kr else 11, MUTED, KR if sub_kr else MONO, "middle")

# 4. Orthogonal arrows BEFORE nodes
y0 = lane_y(0) + CARD_H // 2
y1 = lane_y(1) + CARD_H // 2
y2 = lane_y(2) + CARD_H // 2

# Arrow 1 (INFO): (0,0) -> (1,1)
d.arrow([(col_x(0) + CARD_W, y0 + 10), (col_cx(1), y0 + 10), (col_cx(1), lane_y(1) - 2)], INFO, "info", 1.4)

# Arrow 2a (WARN dashed): (0,0) -> (0,2) same lane, upper track
d.arrow([(col_x(0) + CARD_W, y0 - 10), (col_x(2) - 2, y0 - 10)], WARN, "warn", 1.3, dash="5 3")

# Arrow 2b (WARN dashed): (0,2) -> (1,2) downward governance trigger
d.arrow([(col_cx(2), lane_y(0) + CARD_H), (col_cx(2), lane_y(1) - 2)], WARN, "warn", 1.3, dash="5 3")

# Arrow 3 (INFO): (1,1) -> (1,2) same lane into FOCAL
d.arrow([(col_x(1) + CARD_W, y1), (col_x(2) - 2, y1)], INFO, "info", 1.4)

# Arrow 4 (FOCAL ACC): (1,2) -> (2,3) cross-lane focal handoff with label
d.arrow([(col_x(2) + CARD_W, y1), (col_cx(3), y1), (col_cx(3), lane_y(2) - 2)], ACC, "acc", 1.6)
d.t(col_cx(3) + 10, y1 - 8, "v2 값 쓰기", 13, ACC, KR, "start", 600)

# Arrow 5 (OK): (2,3) -> (2,4) same lane
d.arrow([(col_x(3) + CARD_W, y2), (col_x(4) - 2, y2)], OK, "ok", 1.5)

# 5. Nodes
NODES = [
    (0, 0, "시작: limits 선언", "500m · 64Mi", INFO),
    (1, 1, "linux.resources", "limit·swap·quota", INFO),
    (0, 2, "kubelet unified", "NoSwap·oom.group=1", WARN),
    (1, 2, "runc v2 변환", "swap - limit = 0", ACC),
    (2, 3, "cgroup 파일 기록", "max·swap.max·cpu", OK),
    (2, 4, "OOM·스로틀 강제", "group=1 vs 0", BAD),
]

for r, c, title, sub, tone in NODES:
    x = col_x(c)
    y = lane_y(r)
    is_focal = tone == ACC
    d.tone(x, y, CARD_W, CARD_H, tone, 6, "18" if is_focal else "12", 1.6 if is_focal else 1.1)
    t_kr = any("가" <= ch <= "힣" for ch in title)
    d.t(x + CARD_W // 2, y + 26, title, 13 if t_kr else 12, tone, KR if t_kr else MONO, "middle", 600)
    sub_kr = any("가" <= ch <= "힣" for ch in sub)
    d.t(x + CARD_W // 2, y + 50, sub, 13 if sub_kr else 11, INK if is_focal else MUTED, KR if sub_kr else MONO, "middle")

LEG_Y = 456
d.legend(
    LEG_Y,
    [
        ("선언 · 스펙", INFO),
        ("kubelet 추가(점선)", WARN),
        ("runc 변환(핵심)", ACC),
        ("v2 파일 기록", OK),
        ("OOM · 스로틀", BAD),
    ],
)

out_path = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "04-02.oci-resources-to-cgroup.svg")
d.save(out_path)
print("ok gen-04-02.oci-resources-to-cgroup")

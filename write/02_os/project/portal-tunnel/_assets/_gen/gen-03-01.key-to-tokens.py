# 사실 출처: portal/identity/secp256k1.go:58,107,125,152 · portal/identity/siwe.go:29,76 · portal/identity/register_challenge.go:16-18,35,75,91 · portal/identity/lease_token.go:17-18,74,80,84,128,133 · portal/lease.go:29-31,803 · report-agy-pt-measure-20261229.md §5.1
# 타입 스펙: type-data-flow
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 504
d = D(
    W, H,
    "DATA FLOW · IDENTITY & LEASE TOKENS",
    "신원 키에서 ES256K 임대 토큰 분리 흐름",
    "secp256k1 키로 SIWE 12줄 챌린지에 서명하고 바이트 대조 검증 뒤 aud 가 분리된 ES256K JWT 2종을 발급한다",
    lead="시작: portal expose 등록 요청 · 릴레이가 1회 소비 검증 후 portal-sdk 와 portal-reverse 권한을 분리합니다",
)

LABEL_W = 108
NSTEP = 5
SLOT = 160
Y0 = 88
HEAD = 56
LANE = 96
NW = 132
NH = 56

STEPS = [
    ("01", "키·챌린지", False),
    ("02", "SIWE 서명", False),
    ("03", "원문 검증", True),
    ("04", "JWT 발급", False),
    ("05", "권한 집행", False),
]

LANES = [
    ("터널 SDK", "로컬 키"),
    ("릴레이", "제어 평면"),
    ("인가 API", "권한 경계"),
]


def cx(j):
    return LABEL_W + j * SLOT + SLOT // 2


def nx(j):
    return cx(j) - NW // 2


def lane_top(k):
    return Y0 + HEAD + k * LANE


def ny(k):
    return lane_top(k) + 20


# 1. 배경 레인 및 구분선 (lane 구분선은 sw=0.9 로 범례 구분선과 구별)
for k in range(len(LANES)):
    fill_bg = PAPER2 if k % 2 == 0 else PAPER
    d.o.append(
        f'<rect x="{LABEL_W}" y="{lane_top(k)}" width="{W - LABEL_W - 12}" '
        f'height="{LANE}" fill="{fill_bg}" opacity="0.55"/>'
    )
    d.line(12, lane_top(k), W - 12, lane_top(k), RULE, 0.9)

d.line(12, lane_top(len(LANES)), W - 12, lane_top(len(LANES)), RULE, 0.9)
d.line(LABEL_W, lane_top(0), LABEL_W, lane_top(len(LANES)), RULE, 0.9)

# 2. 단계 헤더 (lane_top(0)=144 와 22px 간격 유지)
for j, (num, lab, focal) in enumerate(STEPS):
    c = ACC if focal else MUTED
    bg = f"{ACC}28" if focal else PAPER2
    border = ACC if focal else RULE
    d.o.append(
        f'<rect x="{cx(j) - 16}" y="{Y0 + 2}" width="32" height="16" rx="8" '
        f'fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
    )
    d.t(cx(j), Y0 + 14, num, 10, c, MONO, "middle", 600)
    d.t(cx(j), Y0 + 34, lab, 12, c, KR, "middle", 600 if focal else 400)

# 3. 레인 라벨
for k, (a, b) in enumerate(LANES):
    mid_y = lane_top(k) + LANE // 2
    d.t(LABEL_W // 2, mid_y - 4, a, 12, INK, KR, "middle", 600)
    d.t(LABEL_W // 2, mid_y + 16, b, 12, MUTED, KR, "middle")

# 4. 직각 화살표 (노드 아래 z-order)
y0_mid = ny(0) + NH // 2
y1_mid = ny(1) + NH // 2
y2_mid = ny(2) + NH // 2

# 1: 터널 키 -> 릴레이 챌린지 (동일 열 수직)
d.arrow([(cx(0), ny(0) + NH), (cx(0), ny(1))], INFO, "info", 1.3)

# 2: 릴레이 SIWE 12줄 -> 터널 서명 (직각 우회)
c01_x = nx(0) + NW + 14
d.arrow([(nx(0) + NW, y1_mid), (c01_x, y1_mid), (c01_x, y0_mid), (nx(1), y0_mid)], INFO, "info", 1.3)

# 3: 터널 서명 -> 릴레이 원문 검증 (Focal)
d.arrow([(cx(1), ny(0) + NH), (cx(1), y1_mid), (nx(2), y1_mid)], ACC, "acc", 1.6)

# 4: 원문 검증 -> ES256K JWT 발급
d.arrow([(nx(2) + NW, y1_mid), (nx(3), y1_mid)], OK, "ok", 1.4)

# 5a: JWT 발급 -> 역방향 풀 (aud: portal-reverse)
c34_x = nx(3) + NW + 14
d.arrow([(nx(3) + NW, ny(1) + 18), (c34_x, ny(1) + 18), (c34_x, y0_mid), (nx(4), y0_mid)], OK, "ok", 1.3)

# 5b: JWT 발급 -> 임대 제어 (aud: portal-sdk)
d.arrow([(nx(3) + NW, ny(1) + NH - 18), (c34_x, ny(1) + NH - 18), (c34_x, y2_mid), (nx(4), y2_mid)], WARN, "warn", 1.3)

# 5. 노드 배치
NODES = [
    (0, 0, "secp256k1 키", "EIP-55 주소", INFO, False),
    (1, 0, "SIWE 12줄", "rch_* · TTL 2m", INFO, False),
    (0, 1, "EIP-191 서명", "65B r||s||v", INFO, False),
    (1, 2, "바이트 대조", "ecrecover · 1회", ACC, True),
    (1, 3, "ES256K JWT", "릴레이 키 서명", OK, False),
    (0, 4, "역방향 풀", "portal-reverse", OK, False),
    (2, 4, "임대 제어", "portal-sdk", WARN, False),
]

for k, j, title, sub, c, focal in NODES:
    x, y = nx(j), ny(k)
    if focal:
        d.tone(x, y, NW, NH, ACC, r=6, op="1E", sw=1.6)
        d.t(x + NW // 2, y + 23, title, 13, ACC, KR, "middle", 600)
        d.t(x + NW // 2, y + 44, sub, 12, INK, KR, "middle")
    else:
        d.box(x, y, NW, NH, fill=PAPER2, stroke=c, sw=1.1, r=6)
        d.t(x + NW // 2, y + 23, title, 13, c, KR, "middle", 600)
        is_ascii = not any("가" <= ch <= "힣" for ch in sub)
        d.t(x + NW // 2, y + 44, sub, 12, MUTED if is_ascii else INK, MONO if is_ascii else KR, "middle")

# 6. 순서 번호 라벨 (노드·선과 12px 이상 떨어진 여백에 배치)
d.t(cx(0) + 14, ny(0) + NH + 14, "1", 12, INFO, MONO, "start", 600)
d.t(c01_x - 10, lane_top(1) - 8, "2", 12, INFO, MONO, "end", 600)
d.t(cx(1) + 46, y1_mid - 10, "3", 12, ACC, MONO, "middle", 600)
d.t((nx(2) + NW + nx(3)) // 2, y1_mid - 12, "4", 12, OK, MONO, "middle", 600)
d.t(c34_x - 10, y0_mid - 10, "5a", 12, OK, MONO, "end", 600)
d.t(c34_x - 10, y2_mid - 10, "5b", 12, WARN, MONO, "end", 600)

# 7. 범례
d.legend(H - 46, [
    ("신원·챌린지", INFO),
    ("바이트 검증 (Focal)", ACC),
    ("리버스 권한", OK),
    ("임대 제어 권한", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "03-01.key-to-tokens.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

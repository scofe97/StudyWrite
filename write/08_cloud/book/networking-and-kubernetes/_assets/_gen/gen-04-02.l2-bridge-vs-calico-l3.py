# 04-02.l2-bridge-vs-calico-l3 — 같은 노드 Pod 간 L2 브리지(docker0·cni0)와 Calico L3 배선 비교
# 본문 요구: 같은 노드에서 Pod A(10.244.242.66)가 Pod B(10.244.242.67)로 보낼 때
#           L2 브리지(vethA → docker0/cni0 스위칭 → vethB, 호스트 IP 라우팅 미경유)와
#           Calico L3(169.254.1.1 ARP → caliA proxy_arp=1 → 호스트 커널 FIB /32 라우팅 → caliB)의
#           실제 경유 단계 차이를 네임스페이스 경계와 번호 화살표(1~4)로 좌우 대조한다.
# 타입 스펙: type-architecture — 좌우 2열 비교 구조, 위→아래 수직 직각 흐름,
#           Pod 네임스페이스 대 호스트 커널 경계 구획, focal 1곳(호스트 커널 L3 라우팅).
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 832
d = D(
    W, H,
    "ARCHITECTURE · L2 BRIDGE VS CALICO L3",
    "같은 노드 Pod 간 L2 브리지와 Calico L3 배선 비교",
    "같은 노드의 Pod A(10.244.242.66)가 Pod B(10.244.242.67)로 패킷을 보낼 때의 경유 단계 비교다. "
    "좌측 L2 브리지 배선은 Pod A eth0 에서 vethA 를 거쳐 L2 브리지(docker0·cni0)가 같은 서브넷 L2 스위칭으로 "
    "호스트 IP 라우팅 없이 vethB 와 Pod B eth0 로 전달한다. "
    "우측 Calico L3 배선은 브리지 없이 Pod A 가 기본 게이트웨이 169.254.1.1 의 MAC 을 ARP 로 묻고 "
    "caliA(proxy_arp=1, IP 없음)가 대리 응답한 뒤 호스트 커널 L3 라우팅(FIB 10.244.242.67/32 조회)을 거쳐 "
    "caliB 와 Pod B eth0 로 전달한다.",
    lead="시작: 같은 노드 패킷 10.244.242.66 → 10.244.242.67 · L2 스위칭과 호스트 L3 라우팅의 경유 차이",
)

# 좌우 2열 좌표 (모든 좌표 4의 배수; 24 + 464 + 24 + 464 + 24 = 1000)
CW = 464
LX, RX = 24, 512
LCX, RCX = LX + CW // 2, RX + CW // 2  # 256, 744

HDR_Y, HDR_H = 92, 36
FRAME_Y, FRAME_H = 136, 636  # 136..772

# 내부 박스·존 좌표 (모든 화살표 배지 위아래 12px 이상 직선 구간 확보)
NW = 396  # 노드 박스 폭 (cx - 198 .. cx + 198)
ZW = 432  # 호스트 커널 존 폭 (col_x + 16 .. col_x + 448)

Y_PODA, H_PODA = 148, 64     # 148..212
HY, HH = 264, 372            # 호스트 커널 존: 264..636
Y_IF_A, H_IF_A = 304, 56     # vethA / caliA: 304..360
Y_CORE, H_CORE = 420, 84     # L2 브리지 / 호스트 L3 라우팅: 420..504
Y_IF_B, H_IF_B = 564, 56     # vethB / caliB: 564..620
Y_PODB, H_PODB = 700, 60     # 700..760

# 1) 상단 열 헤더 및 외곽 프레임 (배경층)
for col_x, cx, title, col in (
    (LX, LCX, "L2 브리지 배선 (docker0 · cni0)", INFO),
    (RX, RCX, "Calico L3 배선 (브리지 없음)", OK),
):
    d.box(col_x, HDR_Y, CW, HDR_H, PAPER2, col, 1.1, 6)
    d.t(cx, HDR_Y + 23, title, 14, col, KR, "middle", 600)
    d.box(col_x, FRAME_Y, CW, FRAME_H, "#ffffff04", RULE, 1.0, 8)

# 2) 호스트 커널 존 (점선 경계, 노드·화살표보다 먼저 그림)
for col_x in (LX, RX):
    zx = col_x + 16
    d.o.append(
        f'<rect x="{zx}" y="{HY}" width="{ZW}" height="{HH}" rx="8" '
        f'fill="#ffffff06" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="6 4"/>'
    )
    d.t(zx + 12, HY + 20, "호스트 커널 (root netns)", 13, MUTED, KR, "start", 600)

# 3) 수직 직각 화살표 (노드 아래에 놓이도록 노드보다 먼저 그림)
ARROW_SPANS = (
    (Y_PODA + H_PODA, Y_IF_A - 2),
    (Y_IF_A + H_IF_A, Y_CORE - 2),
    (Y_CORE + H_CORE, Y_IF_B - 2),
    (Y_IF_B + H_IF_B, Y_PODB - 2),
)

for ya, yb in ARROW_SPANS:
    d.arrow([(LCX, ya), (LCX, yb)], INFO, "info", 1.6)
    d.arrow([(RCX, ya), (RCX, yb)], OK, "ok", 1.6)


def draw_box_lines(cx, y, h, lines, fill=PAPER2, stroke=RULE, sw=1.1, tone_col=None, tone_op="14"):
    x = cx - NW // 2
    if tone_col is not None:
        d.tone(x, y, NW, h, tone_col, 6, tone_op, sw)
    else:
        d.box(x, y, NW, h, fill, stroke, sw, 6)
    for dy, txt, size, col, fam, weight in lines:
        d.t(cx, y + dy, txt, size, col, fam, "middle", weight)


# 4) 좌측 열 노드 — L2 브리지 배선
draw_box_lines(
    LCX, Y_PODA, H_PODA,
    [
        (26, "Pod A 네임스페이스 · eth0", 13, INK, KR, 600),
        (50, "10.244.242.66 · 같은 서브넷", 13, MUTED, KR, 400),
    ],
    stroke=MUTED, sw=1.1,
)
draw_box_lines(
    LCX, Y_IF_A, H_IF_A,
    [
        (22, "vethA", 13, INFO, MONO, 600),
        (44, "브리지 슬레이브 포트", 13, MUTED, KR, 400),
    ],
    stroke=INFO, sw=1.2,
)
draw_box_lines(
    LCX, Y_CORE, H_CORE,
    [
        (24, "L2 브리지 (docker0 · cni0)", 14, INFO, KR, 600),
        (48, "같은 서브넷 L2 스위칭", 13, INK, KR, 400),
        (70, "호스트 IP 라우팅 미경유", 13, MUTED, KR, 400),
    ],
    tone_col=INFO, tone_op="14", sw=1.3,
)
draw_box_lines(
    LCX, Y_IF_B, H_IF_B,
    [
        (22, "vethB", 13, INFO, MONO, 600),
        (44, "브리지 슬레이브 포트", 13, MUTED, KR, 400),
    ],
    stroke=INFO, sw=1.2,
)
draw_box_lines(
    LCX, Y_PODB, H_PODB,
    [
        (24, "Pod B 네임스페이스 · eth0", 13, INK, KR, 600),
        (46, "10.244.242.67", 12, INFO, MONO, 600),
    ],
    stroke=MUTED, sw=1.1,
)

# 5) 우측 열 노드 — Calico L3 배선 (브리지 없음, focal = 호스트 커널 L3 라우팅)
draw_box_lines(
    RCX, Y_PODA, H_PODA,
    [
        (26, "Pod A 네임스페이스 · eth0", 13, INK, KR, 600),
        (50, "10.244.242.66 · 기본 게이트웨이 169.254.1.1", 13, MUTED, KR, 400),
    ],
    stroke=MUTED, sw=1.1,
)
draw_box_lines(
    RCX, Y_IF_A, H_IF_A,
    [
        (22, "caliA", 13, OK, MONO, 600),
        (44, "proxy_arp=1 · IP 없음", 13, MUTED, KR, 400),
    ],
    stroke=OK, sw=1.2,
)
draw_box_lines(
    RCX, Y_CORE, H_CORE,
    [
        (24, "호스트 커널 L3 라우팅", 14, ACC, KR, 600),
        (48, "FIB /32 조회 (LPM)", 13, INK, KR, 400),
        (70, "10.244.242.67/32 → caliB", 12, ACC, MONO, 600),
    ],
    tone_col=ACC, tone_op="16", sw=1.6,
)
draw_box_lines(
    RCX, Y_IF_B, H_IF_B,
    [
        (22, "caliB", 13, OK, MONO, 600),
        (44, "호스트 veth · IP 없음", 13, MUTED, KR, 400),
    ],
    stroke=OK, sw=1.2,
)
draw_box_lines(
    RCX, Y_PODB, H_PODB,
    [
        (24, "Pod B 네임스페이스 · eth0", 13, INK, KR, 600),
        (46, "10.244.242.67", 12, OK, MONO, 600),
    ],
    stroke=MUTED, sw=1.1,
)

# 6) 단계 번호 배지(1~4)와 짧은 이동 라벨
BADGE_Y = (236, 384, 528, 664)
LEFT_STEPS = ("veth 전송", "브리지 입력", "vethB 출력", "veth 수신")
RIGHT_STEPS = ("ARP · 송신", "커널 IP 전달", "caliB 출력", "veth 수신")


def step_badge(cx, cy, num, label, col):
    d.o.append(
        f'<circle cx="{cx}" cy="{cy}" r="12" fill="{PAPER}" stroke="{col}" stroke-width="1.4"/>'
    )
    d.t(cx, cy + 4, str(num), 12, col, MONO, "middle", 600)
    d.t(cx + 20, cy + 4, label, 13, col, KR, "start", 600)


for idx, (by, llab, rlab) in enumerate(zip(BADGE_Y, LEFT_STEPS, RIGHT_STEPS), 1):
    step_badge(LCX, by, idx, llab, INFO)
    step_badge(RCX, by, idx, rlab, OK)

d.legend(788, [
    ("L2 브리지 경로", INFO),
    ("Calico L3 경로", OK),
    ("호스트 L3 라우팅 (focal)", ACC),
])
d.save("04-02.l2-bridge-vs-calico-l3.svg")
print("ok l2-bridge-vs-calico-l3")

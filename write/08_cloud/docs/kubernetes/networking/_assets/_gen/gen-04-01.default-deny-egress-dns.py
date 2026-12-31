#!/usr/bin/env python3
# 타입 스펙: type-architecture — Default Deny Egress 적용 후 허용 경로(DNS 53, DB 5432, 외부 TCP 443)와 차단 경로(IMDS TCP 80 기본 거부, TCP 443 외 외부 포트) 대조.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 660
d = D(
    W,
    H,
    "KUBERNETES · DEFAULT DENY EGRESS & DNS",
    "Default Deny Egress 허용·차단 경로",
    "app 네임스페이스 파드에 Default Deny Egress 를 적용한 뒤 CoreDNS UDP/TCP 53·db 5432·외부 TCP 443(CNI 따라 내부 IP 포함 가능)은 허용하고, TCP 80 클라우드 메타데이터 169.254.169.254 와 TCP 443 외 외부 접속은 필터에서 기본 거부로 차단하는 흐름.",
    "Egress 를 격리하면 CoreDNS 53 예외를 함께 열어야 이름 풀이가 동작하고, 미허용 포트·대역은 기본 거부로 차단한다",
)


def draw_zone(x, y, w, h, label, size=13, c=MUTED):
    """dd.py 를 수정하지 않고 diagram-draw 규약(13px muted)에 맞는 영역 테두리를 그린다."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = sum((size * 0.94 if "가" <= ch <= "힣" else size * 0.60) for ch in str(label)) + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - size * 0.72}" width="{round(tw, 1)}" height="{round(size * 1.44, 1)}" fill="{PAPER}"/>')
    d.t(x + 20, y + round(size * 0.36, 1), label, size, c, KR if kr else MONO, "start", 600)


def draw_drop_x(cx, cy, r=6, c=BAD, sw=2.0):
    """차단선 끝단에 X 표지를 그려 패킷이 대상에 도달하지 않음을 표시한다."""
    d.line(cx - r, cy - r, cx + r, cy + r, c, sw)
    d.line(cx - r, cy + r, cx + r, cy - r, c, sw)


# Zone coordinates (4px grid)
# CNI Egress 필터를 ns: app 경계 바깥(출구 문지기)에 두어 네임스페이스 내부 부품으로 오독되지 않게 배치
Z_APP_X, Z_APP_Y, Z_APP_W, Z_APP_H = 20, 108, 204, 460
draw_zone(Z_APP_X, Z_APP_Y, Z_APP_W, Z_APP_H, "ns: app (Default Deny)", 13, MUTED)

RX = 664
RW = 276
ZH = 76
Z_GAP = 20

Z1_Y = 108
Z2_Y = Z1_Y + ZH + Z_GAP  # 204
Z3_Y = Z2_Y + ZH + Z_GAP  # 300
Z4_Y = Z3_Y + ZH + Z_GAP  # 396
Z5_Y = Z4_Y + ZH + Z_GAP  # 492

draw_zone(RX, Z1_Y, RW, ZH, "ns: kube-system", 13, MUTED)
draw_zone(RX, Z2_Y, RW, ZH, "ns: db", 13, MUTED)
draw_zone(RX, Z3_Y, RW, ZH, "외부 HTTPS 대역", 13, MUTED)
draw_zone(RX, Z4_Y, RW, ZH, "클라우드 메타데이터", 13, MUTED)
draw_zone(RX, Z5_Y, RW, ZH, "외부 기타 포트", 13, MUTED)

# Source pod inside ns: app (vertically aligned with Z3 target center y=344)
POD_X, POD_Y, POD_W, POD_H = 36, 296, 128, 96
d.t(POD_X + POD_W // 2, POD_Y - 16, "시작: Egress 송신", 13, INFO, KR, "middle", 600)
d.tone(POD_X, POD_Y, POD_W, POD_H, INFO, r=8, op="14", sw=1.2)
d.t(POD_X + POD_W // 2, POD_Y + 28, "pod/api", 13, INFO, MONO, weight=600)
d.t(POD_X + POD_W // 2, POD_Y + 52, "app=api", 12, INK, MONO)
d.t(POD_X + POD_W // 2, POD_Y + 76, "10.244.1.15", 12, MUTED, MONO)

# Focal node (1 spot): CNI Egress Policy Filter right outside ns: app exit boundary
CNI_X, CNI_Y, CNI_W, CNI_H = 240, 280, 160, 128
d.tone(CNI_X, CNI_Y, CNI_W, CNI_H, ACC, r=8, op="14", sw=1.4)
d.t(CNI_X + CNI_W // 2, CNI_Y + 28, "CNI Egress 필터", 13, ACC, KR, weight=600)
d.t(CNI_X + CNI_W // 2, CNI_Y + 54, "default-deny", 12, INK, MONO)
d.t(CNI_X + CNI_W // 2, CNI_Y + 78, "+ 허용 합집합", 13, MUTED, KR)
d.t(CNI_X + CNI_W // 2, CNI_Y + 104, "conntrack 응답 허용", 13, MUTED, KR)

# Arrow: pod/api -> CNI filter (crosses ns: app boundary at x=224)
mid_y = POD_Y + POD_H // 2  # 344
d.arrow([(POD_X + POD_W, mid_y), (CNI_X - 4, mid_y)], INFO, "info", 1.5)

# Right target boxes inside each zone
TB_X, TB_W, TB_H = RX + 16, RW - 32, 48

# 1. CoreDNS (ALLOW)
B1_Y = Z1_Y + 20
d.tone(TB_X, B1_Y, TB_W, TB_H, OK, r=6, op="14", sw=1.2)
d.t(TB_X + TB_W // 2, B1_Y + 20, "CoreDNS · UDP·TCP 53", 13, OK, MONO, weight=600)
d.t(TB_X + TB_W // 2, B1_Y + 38, "k8s-app=kube-dns", 12, INK, MONO)

# 2. PostgreSQL (ALLOW)
B2_Y = Z2_Y + 20
d.tone(TB_X, B2_Y, TB_W, TB_H, OK, r=6, op="14", sw=1.2)
d.t(TB_X + TB_W // 2, B2_Y + 20, "pod/postgres · TCP 5432", 13, OK, MONO, weight=600)
d.t(TB_X + TB_W // 2, B2_Y + 38, "app=postgres", 12, INK, MONO)

# 3. External HTTPS (ALLOW, 0.0.0.0/0 may include internal IPs depending on CNI)
B3_Y = Z3_Y + 20
d.tone(TB_X, B3_Y, TB_W, TB_H, OK, r=6, op="14", sw=1.2)
d.t(TB_X + TB_W // 2, B3_Y + 20, "외부 HTTPS · 0.0.0.0/0", 13, OK, KR, weight=600)
d.t(TB_X + TB_W // 2, B3_Y + 38, "TCP 443 · 내부 IP 포함 가능", 13, INK, KR)

# 4. Cloud Metadata IMDS (DROP — TCP 80 blocked by default deny when only 443 is allowed)
B4_Y = Z4_Y + 20
d.tone(TB_X, B4_Y, TB_W, TB_H, BAD, r=6, op="14", sw=1.2)
d.t(TB_X + TB_W // 2, B4_Y + 20, "IMDS · 169.254.169.254", 13, BAD, MONO, weight=600)
d.t(TB_X + TB_W // 2, B4_Y + 38, "TCP 80 · 80 허용 시 except", 13, INK, KR)

# 5. External non-443 (DROP)
B5_Y = Z5_Y + 20
d.tone(TB_X, B5_Y, TB_W, TB_H, BAD, r=6, op="14", sw=1.2)
d.t(TB_X + TB_W // 2, B5_Y + 20, "외부 호스트 · 0.0.0.0/0", 13, BAD, KR, weight=600)
d.t(TB_X + TB_W // 2, B5_Y + 38, "TCP 443 외 포트 · 차단", 13, INK, KR)

# Orthogonal arrows from CNI filter right edge to 5 targets (no crossings!)
CNI_R = CNI_X + CNI_W  # 400
BUS_X1 = 424
BUS_X2 = 440
X_DROP = RX - 24  # 640 (stops outside right zone with X mark)

Y_PORTS = (304, 324, 344, 364, 384)
Y_TGTS = (B1_Y + TB_H // 2, B2_Y + TB_H // 2, B3_Y + TB_H // 2, B4_Y + TB_H // 2, B5_Y + TB_H // 2)

# Arrow 1: ALLOW DNS 53
d.arrow([(CNI_R, Y_PORTS[0]), (BUS_X1, Y_PORTS[0]), (BUS_X1, Y_TGTS[0]), (TB_X - 4, Y_TGTS[0])], OK, "ok", 1.5)
d.t((BUS_X1 + RX) // 2, Y_TGTS[0] - 12, "1 UDP·TCP 53 ALLOW", 12, OK, MONO, "middle", 600)

# Arrow 2: ALLOW DB 5432
d.arrow([(CNI_R, Y_PORTS[1]), (BUS_X2, Y_PORTS[1]), (BUS_X2, Y_TGTS[1]), (TB_X - 4, Y_TGTS[1])], OK, "ok", 1.5)
d.t((BUS_X2 + RX) // 2, Y_TGTS[1] - 12, "2 TCP 5432 ALLOW", 12, OK, MONO, "middle", 600)

# Arrow 3: ALLOW External TCP 443 (straight horizontal)
d.arrow([(CNI_R, Y_PORTS[2]), (TB_X - 4, Y_TGTS[2])], OK, "ok", 1.5)
d.t((BUS_X2 + RX) // 2, Y_TGTS[2] - 12, "3 TCP 443 ALLOW", 12, OK, MONO, "middle", 600)

# Path 4: DROP IMDS (stopped at X_DROP with X mark, does not reach target box)
d.path(f"M {CNI_R} {Y_PORTS[3]} L {BUS_X2} {Y_PORTS[3]} L {BUS_X2} {Y_TGTS[3]} L {X_DROP} {Y_TGTS[3]}", BAD, 1.5, m=None, dash="5 4")
draw_drop_x(X_DROP, Y_TGTS[3], r=6, c=BAD, sw=2.0)
d.t((BUS_X2 + X_DROP) // 2, Y_TGTS[3] - 12, "4 443 만 허용 → 기본 거부", 13, BAD, KR, "middle", 600)

# Path 5: DROP External non-443 (stopped at X_DROP with X mark)
d.path(f"M {CNI_R} {Y_PORTS[4]} L {BUS_X1} {Y_PORTS[4]} L {BUS_X1} {Y_TGTS[4]} L {X_DROP} {Y_TGTS[4]}", BAD, 1.5, m=None, dash="5 4")
draw_drop_x(X_DROP, Y_TGTS[4], r=6, c=BAD, sw=2.0)
d.t((BUS_X1 + X_DROP) // 2, Y_TGTS[4] - 12, "5 기본 거부 DROP", 13, BAD, KR, "middle", 600)

# Legend
d.legend(
    604,
    [
        ("출발 파드", INFO),
        ("CNI 정책 평가", ACC),
        ("허용 (ALLOW)", OK),
        ("차단 (DROP · X 중단)", BAD),
    ],
)

out = os.path.join(ASSETS, "04-01.default-deny-egress-dns.svg")
d.save(out)
print("wrote", out, W, H)

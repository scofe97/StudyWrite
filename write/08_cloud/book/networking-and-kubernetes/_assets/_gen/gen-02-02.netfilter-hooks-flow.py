# 02-02.netfilter-hooks-flow — 훅마다 바뀌는 필드 (DNAT 가 라우팅보다 먼저인 이유)
# 2026-12-28 수정: sys.path 복구, 노드 IP 192.168.0.10 통일, src(출발지)·dst(목적지) 한글 보조어 및
#            :51000 포트 유지 힌트 보강, 링 라벨 내부 배치로 text-box 제거.
# 타입 스펙: type-dp-security-matrix — 단계마다 같은 필드를 세로로 맞춰 변경 지점을 드러낸다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 640
d = D(W, H, "NETFILTER HOOKS · WHICH FIELD CHANGES",
      "훅마다 패킷의 어느 필드가 바뀌는가 — DNAT 가 라우팅보다 먼저인 이유",
      "라우팅 이전(PRE_ROUTING)에는 목적지(dst)를 바꿀 수 있고, 이후(POST_ROUTING)에는 출발지(src)만 바뀐다. 노드 IP 192.168.0.10 기준 실제 값의 변화를 세로 열로 대조한다.",
      lead="라우팅 이전에는 목적지를, 이후에는 출발지를 바꾼다 · 노드 IP 192.168.0.10 기준")

BW, BH = 132, 92
GUTTER_X = 76
X0, CORRIDOR = 104, [44, 52, 52, 44]
XL = [X0]
for g in CORRIDOR:
    XL.append(XL[-1] + BW + g)                                   # 104 280 464 648 824
CX = [x + BW // 2 for x in XL]                                   # 170 346 530 714 890
NODE_CY, SRC_Y, DST_Y, CELL_H = 264, 384, 480, 48
NODES = [("요청 도착", "외부 유입"),
         ("PRE_ROUTING", "nat DNAT"),
         ("라우팅 판단", "바뀐 dst 조회"),
         ("FORWARD", "filter 판정"),
         ("POST_ROUTING", "nat MASQUERADE")]
SRC = ["203.0.113.9:51000"] * 4 + ["192.168.0.10:51000"]
DST = ["192.168.0.10:30080"] + ["10.244.1.66:8080"] * 4
CHANGED = {("dst", 1), ("src", 4)}

def split_port(v):
    i = v.rfind(":")
    return (v[:i], v[i:]) if i > 0 else (v, "")

ddx.band(d, 100, 568, "라우팅 판단 기준 · 앞은 목적지 변경, 뒤는 출발지 변경", x=12, w=976)
d.t(28, 146, "사례 B · 클라이언트 203.0.113.9 → NodePort 192.168.0.10:30080 → Pod 10.244.1.66:8080", 12, SOFT, KR, "start")

BTOP, BBOT = 168, 548
for x0, x1, lab, c in [(XL[0] - 12, XL[1] + BW + 12, "라우팅 이전 · 목적지 변경", WARN),
                       (XL[3] - 12, XL[4] + BW + 12, "라우팅 이후 · 출발지 변경", INFO)]:
    d.o.append(f'<rect x="{x0}" y="{BTOP}" width="{x1-x0}" height="{BBOT-BTOP}" rx="8" '
               f'fill="{c}08" stroke="{c}" stroke-width="1.2" stroke-dasharray="7 6"/>')
    d.t(x0 + 14, BTOP + 22, lab, 12, c, KR, "start", 600)

for cx, (l, s) in zip(CX, NODES):
    d.box(cx - BW // 2, NODE_CY - BH // 2, BW, BH, PAPER2, RULE, 1.1, 6)
    d.t(cx, NODE_CY - 12, ddx.fit(l, 13, BW - 12, l), 13, INK,
        MONO if all(ord(ch) < 128 or ch == '_' for ch in l) else KR, "middle", 600)
    d.t(cx, NODE_CY + 16, ddx.fit(s, 12, BW - 10, s), 12, MUTED,
        MONO if all(ord(ch) < 128 or ch in '· ' for ch in s) else KR)
for a, b in zip(CX, CX[1:]):
    d.path(f"M {a+BW//2+5} {NODE_CY} L {b-BW//2-7} {NODE_CY}", MUTED, 1.4, m="ar")

# 좌측 필드 라벨 — 영문 필드명 + 한글 보조어
d.t(GUTTER_X, SRC_Y - 2, "src", 12, INK, MONO, "end", 600)
d.t(GUTTER_X, SRC_Y + 16, "(출발지)", 12, SOFT, KR, "end")
d.t(GUTTER_X, DST_Y - 2, "dst", 12, INK, MONO, "end", 600)
d.t(GUTTER_X, DST_Y + 16, "(목적지)", 12, SOFT, KR, "end")

for i, cx in enumerate(CX):
    for key, y, vals in (("src", SRC_Y, SRC), ("dst", DST_Y, DST)):
        hit = (key, i) in CHANGED
        c = ACC if hit else RULE
        d.o.append(f'<rect x="{cx-BW//2}" y="{y-CELL_H//2}" width="{BW}" height="{CELL_H}" rx="5" '
                   f'fill="{ACC+"14" if hit else PAPER}" stroke="{c}" stroke-width="{1.4 if hit else 1.0}"/>')
        host, port = split_port(vals[i])
        vc = ACC if hit else MUTED
        d.t(cx, y - 5, ddx.fit(host, 12, BW - 10, f"{key}{i}"), 12, vc, MONO)
        if port:
            d.t(cx, y + 14, port, 12, vc, MONO)
        if hit and key == "dst":
            d.t(cx, y + CELL_H // 2 + 20, "DNAT 변경 지점", 12, ACC, KR, "middle", 600)
        elif hit and key == "src":
            d.t(cx, y - CELL_H // 2 - 12, "IP 변경 · :51000 유지", 12, ACC, KR, "middle", 600)

d.legend(584, [("변경 지점", ACC), ("라우팅 이전", WARN), ("라우팅 이후", INFO)])
d.save(str(Path(__file__).resolve().parent.parent / "02-02.netfilter-hooks-flow.svg"))
print("ok 02-02.netfilter-hooks-flow")

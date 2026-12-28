# 02-02.conntrack-nat-tuples — NAT 가 걸리면 응답 튜플이 뒤집기가 아니다
# 2026-12-28 수정(#11):
#   - sys.path 복구
#   - 'conntrack 엔트리 생성' → 'conntrack 엔트리 확정(confirm)' (초기 -200 할당 메모 병기)
#   - 중간 SYN / SYN-ACK 화살표에 :51000 · :8080 포트 명시 및 노드 IP 192.168.0.10 통일
#   - 라벨 12~13px 상향 및 명사구 정리(dd-prose-check longlabel/종결어미 0건)
# 타입 스펙: type-sequence — 참여자 3(≤5), 메시지 8(≤12). 응답은 점선. focal 은 실제 응답 방향 튜플 1곳.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, INFO, PAPER, PAPER2, KR, MONO

W, H = 980, 888
d = D(W, H, "CONNTRACK × NAT · ENTRY SHAPE",
      "conntrack 엔트리 한 줄에 튜플이 둘 — NAT 뒤에서는 응답 줄이 뒤집기가 아니다",
      "PRE_ROUTING(-200)에서 미확정 엔트리가 할당되고 DNAT(-100)·MASQUERADE(+100)가 응답 튜플을 갱신한 뒤 "
      "POST_ROUTING 끝 nf_confirm(INT_MAX)에서 최종 확정된다. 응답 패킷은 두 번째 튜플로 조회돼 두 변환이 한 번에 되돌려진다.",
      lead="응답 방향 튜플은 원본 뒤집기가 아니라 DNAT·MASQUERADE 반영 주소다")

LX = ddx.lanes(d, [("클라이언트", "203.0.113.9:51000"),
                   ("노드 커널", "192.168.0.10 · conntrack+nat"),
                   ("Pod", "10.244.1.66:8080")], y0=100, lane_w=228)
Y = [184, 240, 296, 352, 412, 472, 532, 592]
RAIL_BOT = 620
for x in LX.values():
    d.line(x, d.lane_top + 6, x, RAIL_BOT, RULE, 1.0, "3 6")
d.o.append(f'<rect x="{LX["노드 커널"]-4}" y="{Y[0]}" width="8" height="{Y[-1]-Y[0]}" '
           f'fill="{MUTED}18" stroke="{SOFT}" stroke-width="0.8"/>')

def msg(a, b, label, sub, y, dash=None):
    x1, x2 = LX[a], LX[b]
    dr = 1 if x2 > x1 else -1
    d.path(f"M {x1+10*dr} {y} L {x2-12*dr} {y}", MUTED, 1.5, m="ar", dash=dash)
    mx = (x1 + x2) // 2
    d.t(mx, y - 10, label, 13, MUTED if dash else INK, MONO, "middle", 600)
    d.t(mx, y + 18, sub, 12, MUTED, MONO)

def selfmsg(a, label, sub, y, c=MUTED):
    x = LX[a]
    d.path(f"M {x+10} {y-12} L {x+56} {y-12} L {x+56} {y+12} L {x+13} {y+12}", c, 1.4, m="ar")
    d.t(x + 68, y - 4, label, 13, c, KR, "start", 600)
    d.t(x + 68, y + 16, sub, 12, SOFT, KR, "start")

msg("클라이언트", "노드 커널", "SYN", "dst=192.168.0.10:30080 · :51000", Y[0])
selfmsg("노드 커널", "PRE_ROUTING (-200 → -100)", "DNAT → 10.244.1.66:8080", Y[1])
selfmsg("노드 커널", "POST_ROUTING (+100)", "MASQUERADE → 192.168.0.10:51000", Y[2])
selfmsg("노드 커널", "conntrack 엔트리 확정(confirm)", "초기 -200 할당 · INT_MAX 확정", Y[3], INFO)
msg("노드 커널", "Pod", "SYN", "192.168.0.10:51000 → 10.244.1.66:8080", Y[4])
msg("Pod", "노드 커널", "SYN-ACK", "10.244.1.66:8080 → 192.168.0.10:51000", Y[5], dash="5 4")
selfmsg("노드 커널", "응답 방향 튜플 조회", "DNAT·MASQUERADE 역변환", Y[6])
msg("노드 커널", "클라이언트", "SYN-ACK", "192.168.0.10:30080 → 203.0.113.9:51000", Y[7], dash="5 4")

# ── 엔트리의 실제 모양 — 뒤집기라면 어땠을지를 가운데 줄로 끼워 대조 ──
PX0, PX1, PY0, PY1 = 36, 944, 644, 816
d.box(PX0, PY0, PX1 - PX0, PY1 - PY0, PAPER2, RULE, 1.0, 8)
d.t(PX0 + 24, PY0 + 26, "conntrack 확정 엔트리 (nf_confirm)", 13, SOFT, KR, "start", 600)
ROWS = [(684, "원본 방향", "src=203.0.113.9:51000", "dst=192.168.0.10:30080", INFO, False),
        (726, "뒤집기라면", "src=192.168.0.10:30080", "dst=203.0.113.9:51000", SOFT, True),
        (768, "실제 응답 방향", "src=10.244.1.66:8080", "dst=192.168.0.10:51000", ACC, False)]
for y0, lab, src, dst, c, ghost in ROWS:
    d.o.append(f'<rect x="{PX0+16}" y="{y0}" width="{PX1-PX0-32}" height="34" rx="5" '
               f'fill="{"none" if ghost else c+"12"}" stroke="{c}" stroke-width="{1.4 if c is ACC else 1.0}"'
               f'{" stroke-dasharray=\"6 5\"" if ghost else ""}/>')
    tc = SOFT if ghost else (INK if c is ACC else MUTED)
    d.t(PX0 + 36, y0 + 22, lab, 13, c, KR, "start", 600)
    d.t(PX0 + 176, y0 + 22, ddx.fit(src, 13, 330, src), 13, tc, MONO, "start")
    d.t(PX0 + 524, y0 + 22, ddx.fit(dst, 13, 340, dst), 13, tc, MONO, "start")

d.legend(836, [("원본 방향 · 확정 단계", INFO), ("실제 응답 방향 (뒤집기 아님)", ACC)])
d.save(str(Path(__file__).resolve().parent.parent / "02-02.conntrack-nat-tuples.svg"))
print("ok 02-02.conntrack-nat-tuples")

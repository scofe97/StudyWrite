# 타입 스펙: type-architecture
# 13-01 클러스터 외부 노출 3계층(NodePort -> LoadBalancer -> Ingress) 홉 경로와 IP·포트 소비 구조
# 원서 근거: Ch13 Fig 13-5~13-7(p.12-18), Ex 13-6(:30036), Ex 13-7(146.148.47.155), Ex 13-8/13-9(/, /cluster-status).
# 정합 수정: LoadBalancer -> NodePort(:30036) 기본 경유 홉 표시, Local: 클라이언트 IP 보존 명시, 3a/3b 간격 확대.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 576

d = D(W, H, "KUBERNETES PATTERNS · 13-01",
      "외부 트래픽 진입 3계층 — NodePort · LoadBalancer · Ingress",
      "외부 클라이언트가 NodePort(:30036), 기본적으로 NodePort(:30036)를 경유하는 클라우드 L4 LoadBalancer(146.148.47.155), "
      "단일 L7 Ingress Controller(/ Prefix와 /cluster-status Exact 경로 분기)를 거쳐 "
      "내부 random-generator(Service :80)와 cluster-status(Service :80)로 진입하는 구조",
      lead="LoadBalancer는 기본적으로 NodePort(:30036)를 거치며, Ingress는 단일 IP로 여러 Service를 분기합니다")

def zone(x, y, w, h, label, stroke=RULE, dash="6 4"):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INK}" fill-opacity="0.02" stroke="{stroke}" stroke-width="1.0" stroke-dasharray="{dash}"/>')
    d.t(x + 16, y + 24, label, 13, MUTED, KR, "start", 600)

def is_ascii(s): return all(ord(c) < 128 or c in '·:/-()' for c in s)

def card(x, y, w, h, title, sub, tag=None, c=None, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
        tc, sc = ACC, INK
    elif c:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        tc, sc = c, MUTED
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
        tc, sc = INK, MUTED
    cx = x + w // 2
    t_fam = MONO if is_ascii(title) else KR
    if tag:
        d.t(cx, y + 24, title, 14, tc, t_fam, "middle", 600)
        d.t(cx, y + 48, sub, 12 if is_ascii(sub) else 13, sc,
            MONO if is_ascii(sub) else KR, "middle")
        d.t(cx, y + 72, tag, 11 if is_ascii(tag) else 13, MUTED,
            MONO if is_ascii(tag) else KR, "middle")
    else:
        d.t(cx, y + 26, title, 14, tc, t_fam, "middle", 600)
        d.t(cx, y + 50, sub, 12 if is_ascii(sub) else 13, sc,
            MONO if is_ascii(sub) else KR, "middle")

# ── Z-Order 1: 영역 3개 (flat zones <= 3) ───────────────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 152, 404
zone(Z1_X, Z1_Y, Z1_W, Z1_H, "클러스터 밖", INFO)

Z2_X, Z2_Y, Z2_W, Z2_H = 256, 96, 320, 404
zone(Z2_X, Z2_Y, Z2_W, Z2_H, "외부 진입 계층 (L4 → L7)", WARN)

Z3_X, Z3_Y, Z3_W, Z3_H = 708, 96, 228, 404
zone(Z3_X, Z3_Y, Z3_W, Z3_H, "내부 Service · Pod", OK)

# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
EXT_X, EXT_Y, EXT_W, EXT_H = 36, 272, 128, 88

NP_X,  NP_Y,  NP_W,  NP_H  = 272, 136, 288, 92
LB_X,  LB_Y,  LB_W,  LB_H  = 272, 272, 288, 84
IG_X,  IG_Y,  IG_W,  IG_H  = 272, 380, 288, 100

SA_X,  SA_Y,  SA_W,  SA_H  = 720, 140, 204, 132
SB_X,  SB_Y,  SB_W,  SB_H  = 720, 380, 204, 100

# ── Z-Order 2: 직각 화살표 (노드보다 먼저, 교차 0, 대각선 0) ──────────────────
# 좌측 코리도어 (꺾임 x=220)
C1 = 220
# 1a. 외부 클라이언트 -> NodePort (y=292 -> y=180)
d.path(f"M {EXT_X + EXT_W + 4} 292 H {C1 - 8} Q {C1} 292 {C1} 284 V 188 Q {C1} 180 {C1 + 8} 180 H {NP_X - 4}",
       WARN, 1.5, m="warn")
d.t(216, 170, "1a L4", 12, WARN, MONO, "middle", 600)

# 2a. 외부 클라이언트 -> LoadBalancer (직선 y=316)
d.arrow([(EXT_X + EXT_W + 4, 316), (LB_X - 4, 316)], WARN, "warn", 1.5)
d.t(196, 306, "2a L4", 12, WARN, MONO, "middle", 600)

# 3. 외부 클라이언트 -> Ingress (y=340 -> y=432)
d.path(f"M {EXT_X + EXT_W + 4} 340 H {C1 - 8} Q {C1} 340 {C1} 348 V 424 Q {C1} 432 {C1 + 8} 432 H {IG_X - 4}",
       ACC, 1.6, m="acc")
d.t(C1 - 8, 448, "3 L7", 12, ACC, MONO, "end", 600)

# 2b. LoadBalancer -> NodePort (:30036 기본 경유, 존 내부 수직 상향)
LB_CX = LB_X + LB_W // 2     # 416
d.arrow([(LB_CX, LB_Y - 4), (LB_CX, NP_Y + NP_H + 4)], WARN, "warn", 1.5)
d.t(LB_CX + 12, 254, "2b :30036 (기본 경유)", 12, WARN, KR, "start", 600)

# 우측 코리도어 (Z2 끝 576 .. Z3 시작 708, 폭 132px)
# 1b·2c. NodePort -> random-generator (직선 y=180)
d.arrow([(NP_X + NP_W + 4, 180), (SA_X - 4, 180)], WARN, "warn", 1.5)
d.t(640, 166, "1b·2c SNAT", 12, WARN, MONO, "middle", 600)
d.t(640, 198, "(기본 Cluster)", 11, MUTED, KR, "middle")

# 3a. Ingress -> random-generator (y=404 -> x=648 -> y=236)
C2_IG = 648
d.path(f"M {IG_X + IG_W + 4} 404 H {C2_IG - 8} Q {C2_IG} 404 {C2_IG} 396 V 244 Q {C2_IG} 236 {C2_IG + 8} 236 H {SA_X - 4}",
       ACC, 1.6, m="acc")
d.t(C2_IG - 8, 314, "3a /", 12, ACC, MONO, "end", 600)
d.t(C2_IG - 8, 330, "(Prefix)", 11, ACC, MONO, "end")

# 3b. Ingress -> cluster-status (직선 y=448)
d.arrow([(IG_X + IG_W + 4, 448), (SB_X - 4, 448)], OK, "ok", 1.5)
d.t(640, 436, "3b Exact", 12, OK, MONO, "middle", 600)
d.t(640, 464, "/cluster-status", 11, OK, MONO, "middle")

# ── Z-Order 3: 노드 카드 ────────────────────────────────────────────────────
card(EXT_X, EXT_Y, EXT_W, EXT_H, "외부 클라이언트", "시작: 외부 요청", "TCP · HTTP(S)", c=INFO)

card(NP_X, NP_Y, NP_W, NP_H, "NodePort (:30036)", "모든 노드 개방 · 기본 SNAT", "Local: 클라이언트 IP 보존", c=WARN)
card(LB_X, LB_Y, LB_W, LB_H, "클라우드 LoadBalancer", "공인 IP 146.148.47.155", "서비스당 공인 LB 1개 소비", c=WARN)
card(IG_X, IG_Y, IG_W, IG_H, "Ingress Controller (L7)", "앞단 단일 LB · IP 1개 공유 · TLS", "경로 규칙으로 Service 분기", focal=True)

card(SA_X, SA_Y, SA_W, SA_H, "random-generator", "Service :80 → Pod :8080", "1b·2c: L4 · 3a: / (Prefix)", c=OK)
card(SB_X, SB_Y, SB_W, SB_H, "cluster-status", "Service :80 → Pod :80", "3b: /cluster-status (Exact)", c=OK)

# ── 범례 ───────────────────────────────────────────────────────────────────
LEG_Y = Z2_Y + Z2_H + 20     # 520
d.legend(LEG_Y, [
    ("외부 클라이언트", INFO),
    ("L4 노출 · LB 소비", WARN),
    ("L7 진입", ACC),
    ("내부 Service 분기", OK),
])

d.save("13-01.external-exposure.svg")
print("ok gen-13-01.external-exposure")

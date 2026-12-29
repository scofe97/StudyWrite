# 타입 스펙: type-architecture
# 24-01 전체 토폴로지 — 시나리오 A(chili-shop L3/L4 NetworkPolicy)와 시나리오 B(istio-system L7 AuthorizationPolicy)
# 원서 근거: Ch24 Figure 24-1(p.5), Example 24-2(p.6-7), Example 24-3(p.7),
#   Example 24-4/24-5(p.10-11), Example 24-6/24-7(p.15-16).
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 580

d = D(W, H, "KUBERNETES PATTERNS · 24-01",
      "L3/L4 망 분할과 L7 서비스 메시 인가 토폴로지",
      "시나리오 A의 chili-shop 네임스페이스 L3/L4 NetworkPolicy 경계(역할 라벨 허용, 횡이동 차단, "
      "NS 전체 내부 CoreDNS Egress와 backend Pod 한정 외부 ipBlock.except 차단·허용 분리)와 "
      "시나리오 B의 istio-system 전역 L7 AuthorizationPolicy 경계(GET /metrics 및 하위 경로 허용, POST /admin 403 Envoy 인가 거부)를 "
      "별개 경로로 구획한 아키텍처 도식",
      lead="상단 시나리오 A(chili-shop L3/L4)와 하단 시나리오 B(istio-system L7)를 별개 경로로 분리해 보입니다")

# ── 헬퍼: 영역(zone) — 상단 내부 여백(36px)에 13px 라벨 배치(경계선 겹침 0) ──
def zone(x, y, w, h, label, stroke=RULE, dash="6 4"):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INK}" fill-opacity="0.02" stroke="{stroke}" stroke-width="1.0" stroke-dasharray="{dash}"/>')
    d.t(x + 16, y + 24, label, 13, MUTED, KR, "start", 600)

def node_card(x, y, w, h, title, sub, tag=None, c=None, focal=False, title_size=14, sub_size=None):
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
    title_fam = MONO if all(ord(ch) < 128 or ch in '·:/-*' for ch in title) else KR
    sub_fam = MONO if all(ord(ch) < 128 or ch in '·:/-*" ' for ch in sub) else KR
    ss = sub_size or (11 if sub_fam == MONO else 13)
    if tag:
        ty = y + 22
        sy = y + (44 if h <= 76 else 46)
        gy = y + (64 if h <= 76 else 68)
        d.t(cx, ty, title, title_size, tc, title_fam, "middle", 600)
        d.t(cx, sy, sub, ss, sc, sub_fam, "middle")
        tag_fam = MONO if all(ord(ch) < 128 or ch in '·:/-*" ' for ch in tag) else KR
        d.t(cx, gy, tag, 11 if tag_fam == MONO else 13, MUTED, tag_fam, "middle")
    else:
        ty = y + (20 if h <= 52 else 24)
        sy = y + (38 if h <= 52 else 46)
        d.t(cx, ty, title, title_size, tc, title_fam, "middle", 600)
        d.t(cx, sy, sub, ss, sc, sub_fam, "middle")

# ── Z-Order 1: 영역(Zones) 3개 (flat zones <= 3) ────────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 532, 224
zone(Z1_X, Z1_Y, Z1_W, Z1_H, "시나리오 A · chili-shop NS (L3/L4 NetworkPolicy)", INFO)

Z2_X, Z2_Y, Z2_W, Z2_H = 712, 96, 224, 224
zone(Z2_X, Z2_Y, Z2_W, Z2_H, "Egress 목적지 (내부 · 외부)", WARN)

Z3_X, Z3_Y, Z3_W, Z3_H = 24, 344, 912, 168
zone(Z3_X, Z3_Y, Z3_W, Z3_H, "시나리오 B · istio-system 전역 AuthorizationPolicy (L7)", ACC)

# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
# 상단 Band 1 (L3/L4): backend를 좌상, database를 우하에 두어 backend Egress(A3·A4b)를 상단으로 직선 분리
BE_X, BE_Y, BE_W, BE_H = 36, 136, 208, 76
AT_X, AT_Y, AT_W, AT_H = 36, 232, 208, 64
DB_X, DB_Y, DB_W, DB_H = 384, 232, 160, 64

EX_X, EX_Y, EX_W, EX_H = 720, 136, 208, 48
AL_X, AL_Y, AL_W, AL_H = 720, 196, 208, 48
DN_X, DN_Y, DN_W, DN_H = 720, 256, 208, 48

# 하단 Band 2 (L7)
PR_X, PR_Y, PR_W, PR_H = 40, 396, 208, 84
EN_X, EN_Y, EN_W, EN_H = 368, 392, 212, 92
OK_X, OK_Y, OK_W, OK_H = 712, 380, 208, 52
NG_X, NG_Y, NG_W, NG_H = 712, 444, 208, 52

# ── Z-Order 2: 직각 화살표 (노드보다 먼저, 대각선 금지) ──────────────────────
# A1. backend -> database (L3/L4 허용 :5432, 직각 2꺾임)
A1_Y0, A1_Y1, A1_MX = 196, 248, 304
d.path(f"M {BE_X + BE_W + 4} {A1_Y0} H {A1_MX - 8} Q {A1_MX} {A1_Y0} {A1_MX} {A1_Y0 + 8} "
       f"V {A1_Y1 - 8} Q {A1_MX} {A1_Y1} {A1_MX + 8} {A1_Y1} H {DB_X - 4}",
       OK, 1.5, m="ok")
d.t(A1_MX + 10, 214, "A1 허용", 13, OK, KR, "start", 600)
d.t(A1_MX + 10, 232, ":5432", 11, OK, MONO, "start", 600)

# A2. 침해된 무관 Pod -> database (횡이동 차단, 수평 직선)
A2_Y = 276
d.arrow([(AT_X + AT_W + 4, A2_Y), (DB_X - 4, A2_Y)], BAD, "bad", 1.4, dash="5 4")
d.t((AT_X + AT_W + DB_X) // 2, A2_Y - 12, "A2 횡이동 차단", 13, BAD, KR, "middle", 600)
d.t((AT_X + AT_W + DB_X) // 2, A2_Y + 18, "default-deny", 11, MUTED, MONO, "middle")

# backend 한정 외부 Egress 출발 표식 (A3·A4b는 backend Pod에서 직접 출발)
EG_MX = 640
d.t(460, 146, "backend 한정 Egress", 13, WARN, KR, "middle", 600)

# A3. backend Pod -> 제외 사설·IMDS 대역 (ipBlock.except 차단, 수평 직선)
Y3 = EX_Y + EX_H // 2  # 160
d.arrow([(BE_X + BE_W + 4, Y3), (EX_X - 4, Y3)], BAD, "bad", 1.4, dash="5 4")
d.t((EG_MX + Z2_X) // 2 - 42, Y3 - 12, "A3 차단", 13, BAD, KR, "middle", 600)

# A4b. backend Pod -> 허용 외부 대역 (ipBlock 허용 IP, 직각 2꺾임)
Y4B_SRC, Y4B_DST = 176, AL_Y + AL_H // 2  # 220
d.path(f"M {BE_X + BE_W + 4} {Y4B_SRC} H {EG_MX - 8} Q {EG_MX} {Y4B_SRC} {EG_MX} {Y4B_SRC + 8} "
       f"V {Y4B_DST - 8} Q {EG_MX} {Y4B_DST} {EG_MX + 8} {Y4B_DST} H {AL_X - 4}",
       OK, 1.4, m="ok")
d.t((EG_MX + Z2_X) // 2, Y4B_DST - 12, "A4b 외부", 13, OK, KR, "middle", 600)

# A4a. chili-shop NS 전체(podSelector: {}) -> 클러스터 내부 CoreDNS (UDP·TCP 53 허용)
Y4A = DN_Y + DN_H // 2  # 280
d.o.append(f'<circle cx="{Z1_X + Z1_W}" cy="{Y4A}" r="4" fill="{WARN}" stroke="{PAPER}" stroke-width="1"/>')
d.arrow([(Z1_X + Z1_W + 4, Y4A), (DN_X - 4, Y4A)], OK, "ok", 1.4)
d.t((Z1_X + Z1_W + DN_X) // 2, Y4A - 12, "A4a 내부", 13, OK, KR, "middle", 600)
d.t((Z1_X + Z1_W + DN_X) // 2, Y4A + 18, "NS 전체", 13, WARN, KR, "middle", 600)
d.t((Z1_X + Z1_W + DN_X) // 2, Y4A + 34, "podSelector: {}", 11, WARN, MONO, "middle")

# B1. prometheus-scraper -> Envoy 사이드카 (mTLS L7 요청)
L7_Y = PR_Y + PR_H // 2
d.arrow([(PR_X + PR_W + 4, L7_Y), (EN_X - 4, L7_Y)], INFO, "info", 1.5)
d.t((PR_X + PR_W + EN_X) // 2, L7_Y - 12, "B1 mTLS 요청", 13, INFO, KR, "middle", 600)

# B2a. Envoy -> GET /metrics · /metrics/* (허용, 직각 2꺾임)
M6_X = (EN_X + EN_W + OK_X) // 2
Y6A_SRC, Y6A_DST = EN_Y + 32, OK_Y + OK_H // 2
d.path(f"M {EN_X + EN_W + 4} {Y6A_SRC} H {M6_X - 8} Q {M6_X} {Y6A_SRC} {M6_X} {Y6A_SRC - 8} "
       f"V {Y6A_DST + 8} Q {M6_X} {Y6A_DST} {M6_X + 8} {Y6A_DST} H {OK_X - 4}",
       OK, 1.5, m="ok")
d.t(M6_X, Y6A_DST - 12, "B2a 허용", 13, OK, KR, "middle", 600)

# B2b. Envoy -> POST /admin (403 Envoy 인가 거부, 직각 2꺾임)
Y6B_SRC, Y6B_DST = EN_Y + 60, NG_Y + NG_H // 2
d.path(f"M {EN_X + EN_W + 4} {Y6B_SRC} H {M6_X - 8} Q {M6_X} {Y6B_SRC} {M6_X} {Y6B_SRC + 8} "
       f"V {Y6B_DST - 8} Q {M6_X} {Y6B_DST} {M6_X + 8} {Y6B_DST} H {NG_X - 4}",
       BAD, 1.4, m="bad", dash="5 4")
d.t(M6_X, Y6B_DST + 22, "B2b 거부", 13, BAD, KR, "middle", 600)

# ── Z-Order 3: 노드 상자 ────────────────────────────────────────────────────
node_card(BE_X, BE_Y, BE_W, BE_H, "backend Pod", "id: backend", 'role-database-client: "true"', c=INFO, sub_size=11)
node_card(AT_X, AT_Y, AT_W, AT_H, "침해된 무관 Pod", "역할 라벨 없음", c=BAD)
node_card(DB_X, DB_Y, DB_W, DB_H, "database Pod", "id: database · :5432", c=OK)

node_card(EX_X, EX_Y, EX_W, EX_H, "제외 사설·IMDS", "ipBlock.except", c=BAD, title_size=13)
node_card(AL_X, AL_Y, AL_W, AL_H, "허용 외부 대역", "ipBlock 허용 IP", c=OK, title_size=13)
node_card(DN_X, DN_Y, DN_W, DN_H, "클러스터 내부 CoreDNS", "kube-system · UDP·TCP 53", c=OK, title_size=13)

node_card(PR_X, PR_Y, PR_W, PR_H, "prometheus-scraper", "prometheus NS · mTLS", "목적지 :8080 요청", c=INFO)
node_card(EN_X, EN_Y, EN_W, EN_H, "Envoy L7 인가", 'has-metrics: "true"', "istio-system 정책", focal=True)
node_card(OK_X, OK_Y, OK_W, OK_H, "GET /metrics · /metrics/*", "200 OK 통과", c=OK, title_size=11)
node_card(NG_X, NG_Y, NG_W, NG_H, "POST /admin", "403 Envoy 인가 거부", c=BAD, title_size=13)

# ── 범례 (하단 여유 >= 16px, 내부 메타 용어 미노출) ─────────────────────────
LEG_Y = Z3_Y + Z3_H + 20
d.legend(LEG_Y, [
    ("허용 경로", OK),
    ("차단 · 403 거부", BAD),
    ("L7 인가 지점", ACC),
    ("발신 워크로드", INFO),
    ("Egress 경계", WARN),
])

d.save("24-01.network-segmentation.svg")
print("ok gen-24-01.network-segmentation")

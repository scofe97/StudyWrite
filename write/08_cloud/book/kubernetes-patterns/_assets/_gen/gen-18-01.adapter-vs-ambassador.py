# 타입 스펙: type-architecture
# 18-01 Adapter · Ambassador · Service Mesh Sidecar 트래픽 방향·Pod 경계 비교 (3단 상·중·하 트랙)
# 일반 Sidecar(16장)와 상세 축 대조는 본문 Markdown 표가 맡고, 이 도식은 프록시 3종의 방향 반전과 제어 경계를 보인다.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 592

d = D(W, H, "KUBERNETES PATTERNS · 18-01",
      "프록시 3종의 트래픽 방향과 Pod 경계 비교",
      "Pod 경계를 같은 열에 정렬해 Adapter(외부→앱 Inbound 정규화), Ambassador(앱→외부 Outbound 명시 호출), "
      "Service Mesh Sidecar(Envoy 양방향 투명 가로채기와 istiod 중앙 제어)의 화살표 방향 차이를 보여주는 아키텍처 도식",
      lead="실선=요청·진입 흐름, 점선=응답 반환입니다(Service Mesh 행의 역방향 응답선은 생략)")

# ── 열 머리 ──────────────────────────────────────────────────────────────────
d.t(112, 112, "패턴 · 관리 주체", 13, SOFT, KR, "middle", 600)
d.t(452, 112, "Pod 경계 · 공유 네트워크 네임스페이스", 13, SOFT, KR, "middle", 600)
d.t(848, 112, "Pod 바깥 대상", 13, SOFT, KR, "middle", 600)

# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
TR_Y = [128, 248, 368]
TR_H = 104

LBL_X, LBL_W = 24, 176
POD_X, POD_W = 220, 464   # 220..684
M_X, M_W = 232, 160       # 232..392 (cx=312)
P_X, P_W = 508, 160       # 508..668 (cx=588)
E_X, E_W = 776, 160       # 776..936 (cx=856)
BOX_H = 72
BOX_OFF = 16

MID_IN = (M_X + M_W + P_X) // 2       # 450 (116px 간격)
MID_OUT = (POD_X + POD_W + E_X) // 2  # 730 (Pod 우측 684 밖, 92px 간격)

# ── Z-Order 1: Pod 경계 3개 & 패턴 라벨 열 ──────────────────────────────────
tracks = [
    ("Adapter · Ch17", "Inbound 정규화", "앱 팀 Pod 정의", INFO, False),
    ("Ambassador · Ch18", "Outbound 프록시", "앱 팀 Pod 정의", ACC, True),
    ("Service Mesh", "양방향 투명 가로채기", "istiod 자동 주입", OK, False),
]
for i, (name, sub, owner, c, focal) in enumerate(tracks):
    ty = TR_Y[i]
    d.tone(LBL_X, ty, LBL_W, TR_H, c, 6, "12" if focal else "0C", 1.4 if focal else 1.0)
    d.t(LBL_X + LBL_W // 2, ty + 30, ddx.fit(name, 14, LBL_W - 14, name), 14, c, KR, "middle", 600)
    d.t(LBL_X + LBL_W // 2, ty + 54, ddx.fit(sub, 13, LBL_W - 12, sub), 13, INK, KR, "middle")
    d.t(LBL_X + LBL_W // 2, ty + 78, ddx.fit(owner, 13, LBL_W - 12, owner), 13, MUTED, KR, "middle")

    d.o.append(f'<rect x="{POD_X}" y="{ty}" width="{POD_W}" height="{TR_H}" rx="8" '
               f'fill="{INK}" fill-opacity="0.02" stroke="{c if focal else RULE}" stroke-width="{1.2 if focal else 1.0}" stroke-dasharray="6 4"/>')

# ── Z-Order 2: 직각 화살표 (노드보다 먼저) ───────────────────────────────────
# Track 0: Adapter (Inbound — 외부 -> Adapter -> main)
ty0 = TR_Y[0]
y0_top, y0_bot = ty0 + 40, ty0 + 68
d.arrow([(E_X - 4, y0_top), (P_X + P_W + 4, y0_top)], INFO, "info", 1.5)
d.t(MID_OUT, y0_top - 10, "1 수집", 13, INFO, KR, "middle", 600)
d.arrow([(P_X + P_W + 4, y0_bot), (E_X - 4, y0_bot)], INFO, "info", 1.3, dash="5 4")
d.t(MID_OUT, y0_bot + 16, "정규화", 13, INFO, KR, "middle")

d.arrow([(P_X - 4, y0_top), (M_X + M_W + 4, y0_top)], INFO, "info", 1.5)
d.t(MID_IN, y0_top - 10, "2 읽기", 13, INFO, KR, "middle", 600)
d.arrow([(M_X + M_W + 4, y0_bot), (P_X - 4, y0_bot)], INFO, "info", 1.3, dash="5 4")
d.t(MID_IN, y0_bot + 16, "원본 출력", 13, INFO, KR, "middle")

# Track 1: Ambassador (Outbound — main -> Ambassador -> 외부) [FOCAL]
ty1 = TR_Y[1]
y1_top, y1_bot = ty1 + 40, ty1 + 68
d.arrow([(M_X + M_W + 4, y1_top), (P_X - 4, y1_top)], ACC, "acc", 1.6)
d.t(MID_IN, y1_top - 10, "1 명시 호출", 13, ACC, KR, "middle", 600)
d.arrow([(P_X - 4, y1_bot), (M_X + M_W + 4, y1_bot)], ACC, "acc", 1.3, dash="5 4")
d.t(MID_IN, y1_bot + 16, "응답 반환", 13, ACC, KR, "middle")

d.arrow([(P_X + P_W + 4, y1_top), (E_X - 4, y1_top)], ACC, "acc", 1.6)
d.t(MID_OUT, y1_top - 10, "2 전송", 13, ACC, KR, "middle", 600)
d.arrow([(E_X - 4, y1_bot), (P_X + P_W + 4, y1_bot)], ACC, "acc", 1.3, dash="5 4")
d.t(MID_OUT, y1_bot + 16, "외부 응답", 13, ACC, KR, "middle")

# Track 2: Service Mesh Sidecar (양방향 투명 가로채기 + istiod 제어; 4개 화살표 모두 요청·진입 실선)
ty2 = TR_Y[2]
y2_top, y2_bot = ty2 + 40, ty2 + 68
d.arrow([(M_X + M_W + 4, y2_top), (P_X - 4, y2_top)], OK, "ok", 1.5)
d.t(MID_IN, y2_top - 10, "1 Out 가로채기", 13, OK, KR, "middle", 600)
d.arrow([(P_X - 4, y2_bot), (M_X + M_W + 4, y2_bot)], OK, "ok", 1.5)
d.t(MID_IN, y2_bot + 16, "4 In 전달", 13, OK, KR, "middle", 600)

d.arrow([(P_X + P_W + 4, y2_top), (E_X - 4, y2_top)], OK, "ok", 1.5)
d.t(MID_OUT, y2_top - 10, "2 Out 요청", 13, OK, KR, "middle", 600)
d.arrow([(E_X - 4, y2_bot), (P_X + P_W + 4, y2_bot)], OK, "ok", 1.5)
d.t(MID_OUT, y2_bot + 16, "3 In 진입", 13, OK, KR, "middle", 600)

# istiod -> Envoy (수직 점선 화살표)
IST_X, IST_Y, IST_W, IST_H = 490, 492, 196, 36
ist_cx = IST_X + IST_W // 2  # 588 (Envoy 중심과 정렬!)
d.arrow([(ist_cx, IST_Y), (ist_cx, ty2 + BOX_OFF + BOX_H + 4)], OK, "ok", 1.3, dash="4 3")
d.t(ist_cx + 12, 486, "정책 · 인증서 배포", 13, MUTED, KR, "start")

# ── Z-Order 3: 노드 상자 ────────────────────────────────────────────────────
nodes = [
    # (track_idx, main_title, main_sub, proxy_title, proxy_sub, ext_title, ext_sub, color, focal)
    (0, "main 앱", "Adapter 존재 모름", "Adapter", "/metrics 변환", "Prometheus", "외부 수집기", INFO, False),
    (1, "main 앱", "localhost:<포트>", "Ambassador", "mTLS · 재시도 · 샤딩", "DB · 캐시 · API", "원격 서비스", ACC, True),
    (2, "main 앱", "원래 목적지 호출", "Envoy 사이드카", "전역 mTLS · 관측", "타 Pod · 외부", "양방향 대상", OK, False),
]

for idx, mt, ms, pt, ps, et, es, c, focal in nodes:
    by = TR_Y[idx] + BOX_OFF
    # main 앱
    d.box(M_X, by, M_W, BOX_H, PAPER2, RULE, 1.0, 6)
    d.t(M_X + M_W // 2, by + 28, ddx.fit(mt, 13, M_W - 12, mt), 13, INK, KR, "middle", 600)
    ms_fam = MONO if all(ord(ch) < 128 or ch in "<>:" for ch in ms) else KR
    d.t(M_X + M_W // 2, by + 52, ddx.fit(ms, 13 if ms_fam == KR else 11, M_W - 12, ms), 13 if ms_fam == KR else 11, MUTED, ms_fam, "middle")

    # 보조 프록시
    d.tone(P_X, by, P_W, BOX_H, c, 6, "14" if focal else "0E", 1.5 if focal else 1.1)
    d.t(P_X + P_W // 2, by + 28, ddx.fit(pt, 13, P_W - 12, pt), 13, c, KR, "middle", 600)
    d.t(P_X + P_W // 2, by + 52, ddx.fit(ps, 13, P_W - 12, ps), 13, MUTED, KR, "middle")

    # 외부 대상
    d.box(E_X, by, E_W, BOX_H, PAPER2, c, 1.0, 6)
    d.t(E_X + E_W // 2, by + 28, ddx.fit(et, 13, E_W - 12, et), 13, INK, KR, "middle", 600)
    d.t(E_X + E_W // 2, by + 52, ddx.fit(es, 13, E_W - 12, es), 13, MUTED, KR, "middle")

# istiod 컨트롤 플레인 노드
d.tone(IST_X, IST_Y, IST_W, IST_H, OK, 6, "0C", 1.0)
d.t(ist_cx, IST_Y + 23, ddx.fit("istiod 컨트롤 플레인", 13, IST_W - 14, "istiod"), 13, OK, KR, "middle", 600)

# ── 범례 ────────────────────────────────────────────────────────────────────
LEG_Y = 544
d.legend(LEG_Y, [
    ("Adapter (Inbound)", INFO),
    ("Ambassador (핵심)", ACC),
    ("서비스 메시 (양방향)", OK),
])

d.save("18-01.adapter-vs-ambassador.svg")
print("ok gen-18-01.adapter-vs-ambassador")

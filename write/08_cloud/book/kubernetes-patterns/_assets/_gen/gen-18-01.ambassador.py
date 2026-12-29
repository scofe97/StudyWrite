# 타입 스펙: type-architecture
# 18-01 Ambassador 패턴의 Pod 경계와 외부 호출 경로 (장 전체 개념 합성도: 2a/2b 택1 용례)
# 원서 근거: Ch18 Example 18-1(p.3, stdout 로그 출력), Solution(p.1-2, etcd/분산 캐시), Discussion(p.3-4).
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 456

d = D(W, H, "KUBERNETES PATTERNS · 18-01",
      "Ambassador 패턴의 Pod 경계와 외부 호출 경로",
      "Pod 내부 main 컨테이너가 localhost:9009로 평문 요청을 보내면 ambassador 컨테이너가 용례에 따라 "
      "외부 로그·API 서버(2a) 또는 원격 분산 저장소(2b)와 통신하고 응답(3a/3b, 4)을 돌려주는 개념 합성 아키텍처 도식",
      lead="개념 합성도: 2a(로그·API 중계)와 2b(분산 저장소)는 용례별 택1이며, 기본 예제는 stdout 출력입니다")

def zone(x, y, w, h, label, stroke=RULE, dash="6 4"):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
               f'fill="{INK}" fill-opacity="0.02" stroke="{stroke}" stroke-width="1.0" stroke-dasharray="{dash}"/>')
    d.t(x + 16, y + 24, label, 13, MUTED, KR, "start", 600)

# ── Z-Order 1: 영역(Zones) 2개 ──────────────────────────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 540, 284
zone(Z1_X, Z1_Y, Z1_W, Z1_H, "Pod 경계 · 공유 네트워크 네임스페이스 (localhost)", INFO)

Z2_X, Z2_Y, Z2_W, Z2_H = 704, 96, 232, 284
zone(Z2_X, Z2_Y, Z2_W, Z2_H, "Pod 바깥 외부 서비스", WARN)

# ── 좌표 상수 (모두 4의 배수) ────────────────────────────────────────────────
MN_X, MN_Y, MN_W, MN_H = 40, 148, 188, 212
AM_X, AM_Y, AM_W, AM_H = 356, 148, 192, 212
E1_X, E1_Y, E1_W, E1_H = 720, 148, 200, 96
E2_X, E2_Y, E2_W, E2_H = 720, 264, 200, 96

# ── Z-Order 2: 직각 화살표 (노드보다 먼저, 대각선 금지) ──────────────────────
MID_IN = (MN_X + MN_W + AM_X) // 2    # 292
MID_EXT = (Z1_X + Z1_W + Z2_X) // 2   # 634

# 1. main -> ambassador (평문 localhost:9009)
Y1 = 196
d.arrow([(MN_X + MN_W + 4, Y1), (AM_X - 4, Y1)], INFO, "info", 1.5)
d.t(MID_IN, Y1 - 14, "1 평문 :9009", 13, INFO, KR, "middle", 600)

# 4. ambassador -> main (응답 반환)
Y4 = 300
d.arrow([(AM_X - 4, Y4), (MN_X + MN_W + 4, Y4)], INFO, "info", 1.4, dash="5 4")
d.t(MID_IN, Y4 + 22, "4 응답 반환", 13, INFO, KR, "middle", 600)

# 2a. ambassador -> 외부 로그·API 서버 (택1)
Y2A = 176
d.arrow([(AM_X + AM_W + 4, Y2A), (E1_X - 4, Y2A)], OK, "ok", 1.5)
d.t(MID_EXT, Y2A - 12, "2a mTLS · 재시도", 12, OK, KR, "middle", 600)

# 3a. 외부 로그·API 서버 -> ambassador (응답 수신)
Y3A = 216
d.arrow([(E1_X - 4, Y3A), (AM_X + AM_W + 4, Y3A)], OK, "ok", 1.4, dash="5 4")
d.t(MID_EXT, Y3A + 20, "3a 응답 수신", 12, OK, KR, "middle", 600)

# 2b. ambassador -> 원격 분산 저장소 (택1)
Y2B = 292
d.arrow([(AM_X + AM_W + 4, Y2B), (E2_X - 4, Y2B)], WARN, "warn", 1.5)
d.t(MID_EXT, Y2B - 12, "2b 분산 요청 (택1)", 12, WARN, KR, "middle", 600)

# 3b. 원격 분산 저장소 -> ambassador (응답 수신)
Y3B = 332
d.arrow([(E2_X - 4, Y3B), (AM_X + AM_W + 4, Y3B)], WARN, "warn", 1.4, dash="5 4")
d.t(MID_EXT, Y3B + 20, "3b 응답 수신", 12, WARN, KR, "middle", 600)

# ── Z-Order 3: 노드 상자 ────────────────────────────────────────────────────
# main 컨테이너
d.tone(MN_X, MN_Y, MN_W, MN_H, INFO, 6, "10", 1.1)
mn_cx = MN_X + MN_W // 2
d.t(mn_cx, MN_Y + 30, ddx.fit("main 컨테이너", 14, MN_W - 16, "main"), 14, INFO, KR, "middle", 600)
d.t(mn_cx, MN_Y + 56, ddx.fit("random-generator:1.0", 11, MN_W - 12, "img"), 11, MUTED, MONO, "middle")
d.t(mn_cx, MN_Y + 88, ddx.fit("포트 8080 · 앱 로직", 13, MN_W - 14, "port"), 13, INK, KR, "middle")
d.t(mn_cx, MN_Y + 118, ddx.fit("LOG_URL 대상", 13, MN_W - 14, "env"), 13, MUTED, KR, "middle")
d.t(mn_cx, MN_Y + 144, ddx.fit("http://localhost:9009", 11, MN_W - 12, "url"), 11, INFO, MONO, "middle", 600)
d.t(mn_cx, MN_Y + 184, ddx.fit("시작: 외부 호출 요청", 13, MN_W - 14, "trig"), 13, INFO, KR, "middle", 600)

# ambassador 컨테이너 (focal 1곳)
d.tone(AM_X, AM_Y, AM_W, AM_H, ACC, 6, "14", 1.5)
am_cx = AM_X + AM_W // 2
d.t(am_cx, AM_Y + 30, ddx.fit("ambassador 컨테이너", 14, AM_W - 16, "amb"), 14, ACC, KR, "middle", 600)
d.t(am_cx, AM_Y + 58, ddx.fit("127.0.0.1:9009 바인드", 12, AM_W - 12, "p9009"), 12, INK, KR, "middle")
d.t(am_cx, AM_Y + 92, ddx.fit("mTLS · 인증 위임", 13, AM_W - 14, "mtls"), 13, MUTED, KR, "middle")
d.t(am_cx, AM_Y + 122, ddx.fit("타임아웃 · 재시도", 13, AM_W - 14, "retry"), 13, MUTED, KR, "middle")
d.t(am_cx, AM_Y + 152, ddx.fit("서킷 브레이커 · 보호", 13, AM_W - 14, "cb"), 13, MUTED, KR, "middle")
d.t(am_cx, AM_Y + 182, ddx.fit("샤딩 · 디스커버리", 13, AM_W - 14, "shard"), 13, MUTED, KR, "middle")

# 외부 로그·API 서버 (택1 용례)
d.tone(E1_X, E1_Y, E1_W, E1_H, OK, 6, "10", 1.1)
e1_cx = E1_X + E1_W // 2
d.t(e1_cx, E1_Y + 28, ddx.fit("외부 로그 · API (택1)", 14, E1_W - 14, "ext1"), 14, OK, KR, "middle", 600)
d.t(e1_cx, E1_Y + 54, ddx.fit("HTTPS · mTLS 연결", 13, E1_W - 14, "e1s1"), 13, INK, KR, "middle")
d.t(e1_cx, E1_Y + 78, ddx.fit("동적 주소 · 로드밸런싱", 12, E1_W - 14, "e1s2"), 12, MUTED, KR, "middle")

# 원격 분산 저장소 (택1 용례)
d.tone(E2_X, E2_Y, E2_W, E2_H, WARN, 6, "10", 1.1)
e2_cx = E2_X + E2_W // 2
d.t(e2_cx, E2_Y + 28, ddx.fit("원격 분산 저장소 (택1)", 14, E2_W - 14, "ext2"), 14, WARN, KR, "middle", 600)
d.t(e2_cx, E2_Y + 54, ddx.fit("etcd(Raft) · 캐시(샤딩)", 13, E2_W - 14, "e2s1"), 13, INK, KR, "middle")
d.t(e2_cx, E2_Y + 78, ddx.fit("합의 복제 · 키 해시 분산", 12, E2_W - 14, "e2s2"), 12, MUTED, KR, "middle")

# ── 범례 (하단 여유 >= 16px) ────────────────────────────────────────────────
LEG_Y = Z1_Y + Z1_H + 24  # 404
d.legend(LEG_Y, [
    ("Pod 평문 호출", INFO),
    ("Ambassador (핵심)", ACC),
    ("로그·API (택1)", OK),
    ("분산 저장소 (택1)", WARN),
])

d.save("18-01.ambassador.svg")
print("ok gen-18-01.ambassador")

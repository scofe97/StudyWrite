# 2026-09-08 B 문항 · 문제 소개 — 어떤 구조에서 일어난 일인가.
# 논지는 팬아웃과 공유 범위다. 집계 계층 하나가 하위 서비스 여럿을 부르며,
# 호출 전에 공용 CoreDNS 로 호스트명을 해석한다. 부가 정보 하나가 느려져도
# 클러스터 전체가 공유하는 CoreDNS 가 무너지면 장애 범위가 전체로 번진다.
# 타입 스펙: type-architecture — 구성요소와 연결. 팬아웃과 공유 의존을 함께 보인다.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dd import D, ACC, MUTED, SOFT, INK, BAD, WARN, PAPER2, RULE, KR, MONO

W, H = 840, 496
d = D(W, H, "TROUBLESHOOTING DRILL · 2026-09-08 B",
      "집계 계층이 부르는 것들",
      "집계 계층 하나가 하위 서비스 여럿을 모아 페이지를 만드는 구조. "
      "호출 전에 CoreDNS 로 호스트명을 해석하며, 약한 의존은 비핵심 부가 정보 하나이지만 "
      "CoreDNS 복수 Pod 는 클러스터 내 모든 Pod 가 공유한다.",
      lead="약한 의존은 하나이고 공용 CoreDNS 는 클러스터 전체가 함께 씁니다")

# 클라이언트 · CDN
d.box(36, 124, 164, 60, PAPER2, RULE, 0.9, 6)
d.t(118, 148, "사용자 · CDN", 13, INK, KR, "middle", 600)
d.t(118, 168, "404 응답 · 재시도 유입", 11, WARN, KR)

# 집계 계층
d.box(244, 124, 200, 60, PAPER2, RULE, 0.9, 6)
d.t(344, 148, "집계 계층 (Node.js)", 13, INK, KR, "middle", 600)
d.t(344, 168, "짧은 커넥션 수명 · 캐시 없음", 11, MUTED, KR)
d.arrow([(200, 154), (240, 154)], MUTED, "ar", 1.3)

# 하위 서비스 팬아웃 (공통 간선은 정상색 MUTED, 장애 분기 1개만 BAD)
BX = 616
BUS_X = 528
LEAVES = [("상품 정보", False), ("가격", False), ("재고", False), ("부가 정보", True)]
d.t(BX + 88, 100, "하위 서비스 (가상 예시)", 12, MUTED, KR, "middle")

d.line(444, 154, BUS_X, 154, MUTED, 1.3)
d.line(BUS_X, 130, BUS_X, 226, MUTED, 1.3)

for i, (nm, weak) in enumerate(LEAVES):
    yy = 112 + i * 48
    cy = yy + 18
    if weak:
        d.tone(BX, yy, 176, 36, BAD, 6)
        d.t(BX + 88, yy + 23, nm, 12, BAD, KR, "middle", 600)
        d.arrow([(BUS_X, 226), (BUS_X, cy), (BX - 4, cy)], BAD, "bad", 1.3)
    else:
        d.box(BX, yy, 176, 36, PAPER2, RULE, 0.9, 6)
        d.t(BX + 88, yy + 23, nm, 12, INK, KR)
        d.arrow([(BUS_X, cy), (BX - 4, cy)], MUTED, "ar", 1.3)

d.t(BX + 88, 308, "비핵심 의존 · 타임아웃", 11, BAD, KR)

# CoreDNS — 공용 병목 (focal 1곳)
d.tone(244, 268, 200, 64, ACC, 6)
d.t(344, 294, "CoreDNS (복수 Pod)", 13, ACC, KR, "middle", 600)
d.t(344, 314, "requests/limits 100Mi", 11, MUTED, MONO)
d.arrow([(344, 184), (344, 264)], ACC, "acc", 1.3)
d.t(356, 220, "호출 전 이름 해석", 11, ACC, KR, "start")
d.t(356, 236, "ClusterFirst · ndots:5", 11, MUTED, MONO, "start")

# 공유 범위 — 클러스터 전체 Pod 에서 CoreDNS 로 이어지는 연결 표시
d.box(36, 384, 756, 48, PAPER2, RULE, 0.9, 6)
d.t(414, 413, "클러스터 내 다른 모든 Pod · 내부 모니터링 (동일 CoreDNS 공유)", 12, MUTED, KR, "middle")
d.arrow([(344, 384), (344, 336)], ACC, "acc", 1.3, dash="4 3")
d.t(356, 364, "전체 클러스터 DNS 질의 공유", 11, MUTED, KR, "start")

d.legend(H - 44, [
    ("공용 DNS 병목(범위 전체)", ACC),
    ("재시도 증폭 구간", WARN),
    ("비핵심 약한 의존", BAD),
])
d.save(os.path.join(os.path.dirname(__file__), "..", "2026-09-08.aggregator-topology.svg"))
print("ok aggregator")

"""GAIE 추론 라우팅과 LeaderWorkerSet 멀티노드 서빙·가중치 적재 전체 조감도."""
# 타입 스펙: type-architecture
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 568
d = D(
    W, H,
    "K8S LLM SERVING · GAIE + LWS OVERVIEW",
    "GAIE 추론 라우팅과 LWS 멀티노드 서빙 조감도",
    "클라이언트 요청이 Envoy Gateway와 Endpoint Picker의 ext_proc 결정을 거쳐 복수 LeaderWorkerSet 레플리카 중 최적 그룹으로 라우팅되고, Leader와 Worker 파드가 하단 가중치 적재 계층에서 대안 방식 중 하나로 기동 적재하는 전체 구조",
    lead="Envoy가 Endpoint Picker에 질의해 KV 캐시·대기 큐가 유리한 LWS 그룹을 고르며, 하단 계층은 §4 대안 중 하나를 택일합니다",
)

def badge(cx, cy, num, c):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 600)

# 1. 존 구획 (z-order: 최하단, flat 3 zones, 두 상단 존 사이 84px 통로)
d.zone(20, 104, 384, 288, "INGRESS · ROUTING", 12, MUTED)
d.zone(488, 104, 452, 288, "INFERENCEPOOL · LWS REPLICA ×N", 12, MUTED)
d.zone(20, 416, 920, 84, "WEIGHT LAYER", 12, MUTED)

# 2. 직교 화살표 (z-order: 존 다음, 노드 이전)
# 1: Client -> Envoy Gateway (52px gap)
d.arrow([(192, 172), (244, 172)], INFO, "info", 1.5)
# 2: Envoy Gateway -> EPP (ext_proc)
d.arrow([(276, 204), (276, 288)], ACC, "acc", 1.5)
# 3: EPP -> Envoy Gateway (대상 파드 반환)
d.arrow([(332, 288), (332, 204)], ACC, "acc", 1.5)
# 4: Envoy Gateway -> LWS Leader 파드
d.arrow([(392, 172), (500, 172)], OK, "ok", 1.5)
# 5: LWS Leader <-> Worker (NCCL 분산 연산, 76px gap)
d.arrow([(676, 168), (752, 168)], OK, "ok", 1.5)
d.arrow([(752, 192), (676, 192)], OK, "ok", 1.2, dash="4 3")

# 비동기 상태 수집 (순번 제외, 점선, 교차 없음: Leader 좌하단 -> 중앙 84px 통로 -> EPP 우측)
d.arrow([(500, 212), (446, 212), (446, 328), (392, 328)], MUTED, "ar", 1.2, dash="4 3")

# 하단 가중치 적재 계층 -> Leader 및 Worker 공통 기동 적재 (양쪽 모두, Replica 2..M 좌우 통로 통과)
d.arrow([(528, 436), (528, 224)], WARN, "warn", 1.3, dash="4 3")
d.arrow([(904, 436), (904, 224)], WARN, "warn", 1.3, dash="4 3")

# 3. 노드 박스 (z-order: 최상단)
# Zone 1: Client, Envoy Gateway, EPP (focal)
d.tone(32, 140, 160, 64, INFO, r=6, op="14", sw=1.2)
d.t(112, 166, "Client", 13, INFO, MONO, "middle", 600)
d.t(112, 188, "POST /v1/chat/completions", 9.5, MUTED, MONO, "middle")

d.tone(244, 140, 148, 64, INFO, r=6, op="14", sw=1.2)
d.t(318, 166, "Envoy Gateway", 13, INFO, MONO, "middle", 600)
d.t(318, 188, "HTTPRoute · ext_proc", 10.5, MUTED, MONO, "middle")

d.tone(232, 288, 160, 76, ACC, r=6, op="1A", sw=1.5)
d.t(312, 318, "Endpoint Picker", 13, ACC, MONO, "middle", 600)
d.t(312, 344, "KV 캐시 · 큐 · LoRA", 13, INK, KR, "middle")

# Zone 2: LWS Replica 1 (Leader + Worker) + Replica 2..M 후보 암시
d.tone(500, 144, 176, 80, OK, r=6, op="14", sw=1.2)
d.t(588, 174, "LWS Leader 파드", 13, OK, KR, "middle", 600)
d.t(588, 200, "vLLM API · Rank 0", 11, MUTED, MONO, "middle")

d.tone(752, 144, 176, 80, OK, r=6, op="14", sw=1.2)
d.t(840, 174, "LWS Worker 파드", 13, OK, KR, "middle", 600)
d.t(840, 200, "Rank 1..N · NCCL", 11, MUTED, MONO, "middle")

# 복수 레플리카 후보 박스 (좌우 x=528, x=904 통로에서 36px 이상 이격)
d.o.append(f'<rect x="564" y="292" width="304" height="56" rx="6" fill="{PAPER2}" stroke="{OK}" stroke-width="1" stroke-dasharray="4 3" opacity="0.85"/>')
d.t(716, 316, "LWS Replica 2..M (동일 그룹 후보)", 13, OK, KR, "middle", 600)
d.t(716, 336, "EPP가 복수 그룹 중 1곳 선택", 13, MUTED, KR, "middle")

# Zone 3: 하단 단일 가로 풀-스팬 공통 바 (직렬 화살표 없음 — §4 대안 택일)
d.tone(36, 436, 888, 52, WARN, r=6, op="12", sw=1.1)
d.t(480, 458, "가중치 적재 계층 — §4 대안 택일 (직렬 파이프라인 아님)", 13, WARN, KR, "middle", 600)
d.t(480, 478, "runai_streamer (S3)  ·  ModelPack + ImageVolume + Dragonfly  ·  공유 PVC", 11, MUTED, MONO, "middle")

# 4. 시작 요청, 순서 번호 배지, 라벨
d.t(112, 130, "시작 요청", 13, INFO, KR, "middle", 600)

badge(218, 152, 1, INFO)

badge(256, 236, 2, ACC)
d.t(264, 260, "ext_proc", 11, ACC, MONO, "end", 600)

badge(352, 236, 3, ACC)
d.t(342, 260, "대상 파드", 13, ACC, KR, "start", 600)

badge(446, 152, 4, OK)
d.t(446, 194, "라우팅", 13, OK, KR, "middle", 600)

badge(714, 148, 5, OK)
d.t(714, 218, "NCCL", 11, OK, MONO, "middle", 600)
d.t(714, 240, "분산 연산", 13, OK, KR, "middle")

# 비동기 상태 수집 라벨 (순번 없음, 중앙 84px 통로 안에 3줄 스택)
d.t(446, 350, "비동기 수집", 13, MUTED, KR, "middle")
d.t(446, 367, "/metrics", 10, MUTED, MONO, "middle")
d.t(446, 381, "ZMQ", 10, MUTED, MONO, "middle")

# 기동 적재 라벨 (좌우 화살표 옆)
d.t(540, 260, "기동 적재", 13, WARN, KR, "start", 600)
d.t(892, 260, "기동 적재", 13, WARN, KR, "end", 600)

# 5. 범례 (바닥 여유 >= 24px, focal 표기 제거)
Y_LEG = 520
d.legend(Y_LEG, [
    ("요청 진입", INFO),
    ("EPP 결정", ACC),
    ("LWS 추론 경로", OK),
    ("기동 적재 대안", WARN),
])

d.save(str(_HERE.parent / "01-02.gaie-lws-serving.svg"))

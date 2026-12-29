# 타입 스펙: type-flowchart
# 13-01 Service Discovery 전체 결정 흐름도 (chapter-overview)
# 원서 근거: Ch13 Problem/Solution/Table 13-1(p.1-20).
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 764

d = D(W, H, "KUBERNETES PATTERNS · 13-01",
      "호출자와 대상이 정하는 Service Discovery 결정 흐름",
      "호출자 위치(클러스터 밖·안), HTTP(S) 경로 분기 여부, 대상 위치(외부·내부), "
      "고정 IP·이관 필요 여부, 개별 Pod 지목 여부에 따라 Ingress, NodePort·LoadBalancer, "
      "수동 EndpointSlice, ExternalName, Headless Service, ClusterIP로 분기하는 전체 요약 흐름도",
      lead="질문 다섯 개를 위에서 아래로 따라가면 상황에 맞는 디스커버리 메커니즘에 닿습니다")

def oval(cx, cy, w, h, txt, c=INFO):
    x, y = cx - w // 2, cy - h // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" '
               f'fill="{c}14" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, txt, 13, c, KR, "middle", 600)

def diamond(cx, cy, hw, hh, txt, c=MUTED):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.1"/>')
    d.t(cx, cy + 5, txt, 13, INK, KR, "middle", 600)

def result(cx, cy, w, h, title, sub, c=INFO, focal=False):
    x, y = cx - w // 2, cy - h // 2
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.4)
        tc = ACC
    else:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        tc = c
    d.t(cx, cy - 4, title, 14, tc, KR, "middle", 600)
    d.t(cx, cy + 17, sub, 13, MUTED, KR, "middle")

# ── 좌표 상수 (모든 좌표 4의 배수) ───────────────────────────────────────────
C1, C2, C3 = 180, 508, 820
HW, HH = 88, 36
RW, RH = 216, 52

START_Y = 116
Y1 = 200   # D1 호출자 위치? | D2 HTTP(S) 분기? | Ingress (L7)
Y2 = 300   # NodePort · LoadBalancer
Y3 = 384   # D3 대상 위치?   | D4 고정 IP·이관? | 수동 EndpointSlice
Y4 = 484   # ExternalName
Y5 = 568   # D5 개별 Pod?    | Headless Service
Y6 = 668   # ClusterIP

# ── Z-Order 1: 직각 화살표 (노드보다 먼저, 대각선 0, 교차 0) ───────────────────
# 시작 -> D1
d.arrow([(C1, START_Y + 20), (C1, Y1 - HH - 2)], INFO, "info", 1.5)

# D1 -> D2 (외부) / D1 -> D3 (내부)
d.arrow([(C1 + HW + 2, Y1), (C2 - HW - 2, Y1)], WARN, "warn", 1.5)
d.t((C1 + HW + C2 - HW) // 2, Y1 - 12, "클러스터 밖", 13, WARN, KR, "middle", 600)

d.arrow([(C1, Y1 + HH + 2), (C1, Y3 - HH - 2)], INFO, "info", 1.5)
d.t(C1 + 12, (Y1 + HH + Y3 - HH) // 2 + 4, "클러스터 안", 13, INFO, KR, "start", 600)

# D2 -> Ingress (예) / D2 -> NodePort · LoadBalancer (아니오)
d.arrow([(C2 + HW + 2, Y1), (C3 - RW // 2 - 4, Y1)], ACC, "acc", 1.6)
d.t((C2 + HW + C3 - RW // 2) // 2, Y1 - 12, "예", 13, ACC, KR, "middle", 600)

d.arrow([(C2, Y1 + HH + 2), (C2, Y2 - RH // 2 - 4)], WARN, "warn", 1.5)
d.t(C2 + 12, (Y1 + HH + Y2 - RH // 2) // 2 + 4, "아니오", 13, WARN, KR, "start", 600)

# D3 -> D4 (외부) / D3 -> D5 (내부)
d.arrow([(C1 + HW + 2, Y3), (C2 - HW - 2, Y3)], WARN, "warn", 1.5)
d.t((C1 + HW + C2 - HW) // 2, Y3 - 12, "외부 대상", 13, WARN, KR, "middle", 600)

d.arrow([(C1, Y3 + HH + 2), (C1, Y5 - HH - 2)], INFO, "info", 1.5)
d.t(C1 + 12, (Y3 + HH + Y5 - HH) // 2 + 4, "내부 Pod", 13, INFO, KR, "start", 600)

# D4 -> 수동 EndpointSlice (예) / D4 -> ExternalName (아니오)
d.arrow([(C2 + HW + 2, Y3), (C3 - RW // 2 - 4, Y3)], INFO, "info", 1.5)
d.t((C2 + HW + C3 - RW // 2) // 2, Y3 - 12, "예", 13, INFO, KR, "middle", 600)

d.arrow([(C2, Y3 + HH + 2), (C2, Y4 - RH // 2 - 4)], WARN, "warn", 1.5)
d.t(C2 + 12, (Y3 + HH + Y4 - RH // 2) // 2 + 4, "아니오", 13, WARN, KR, "start", 600)

# D5 -> Headless (예) / D5 -> ClusterIP (아니오)
d.arrow([(C1 + HW + 2, Y5), (C2 - RW // 2 - 4, Y5)], INFO, "info", 1.5)
d.t((C1 + HW + C2 - RW // 2) // 2, Y5 - 12, "예", 13, INFO, KR, "middle", 600)

d.arrow([(C1, Y5 + HH + 2), (C1, Y6 - RH // 2 - 4)], OK, "ok", 1.5)
d.t(C1 + 12, (Y5 + HH + Y6 - RH // 2) // 2 + 4, "아니오", 13, OK, KR, "start", 600)

# ── Z-Order 2: 시작 타원 · 조건 마름모 · 결과 상자 ───────────────────────────
oval(C1, START_Y, 216, 40, "시작: 연결 방식 선택", INFO)

diamond(C1, Y1, HW, HH, "호출자 위치?", MUTED)
diamond(C2, Y1, HW, HH, "HTTP(S) 분기?", ACC)
result(C3, Y1, RW, RH, "Ingress (L7)", "3절 · 단일 LB 공유", focal=True)
result(C2, Y2, RW + 8, RH, "NodePort · LoadBalancer", "3절 · L4 외부 노출", c=WARN)

diamond(C1, Y3, HW, HH, "대상 위치?", MUTED)
diamond(C2, Y3, HW, HH, "고정 IP · 이관?", MUTED)
result(C3, Y3, RW, RH, "수동 EndpointSlice", "2절 · VIP · 리매핑", c=INFO)
result(C2, Y4, RW + 8, RH, "ExternalName", "2절 · DNS CNAME", c=WARN)

diamond(C1, Y5, HW, HH, "개별 Pod?", MUTED)
result(C2, Y5, RW + 8, RH, "Headless Service", "3절 · A · AAAA 목록", c=INFO)
result(C1, Y6, RW, RH, "ClusterIP", "1절 · 기본 가상 IP", c=OK)

# ── 범례 ───────────────────────────────────────────────────────────────────
LEG_Y = 712
d.legend(LEG_Y, [
    ("내부 · 기본 VIP", OK),
    ("DNS · 수동 VIP", INFO),
    ("외부 노출 · 별칭", WARN),
    ("L7 단일 진입", ACC),
])

d.save("13-01.chapter-overview.svg")
print("ok gen-13-01.chapter-overview")

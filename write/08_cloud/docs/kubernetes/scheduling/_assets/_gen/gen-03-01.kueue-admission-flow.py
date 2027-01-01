# -*- coding: utf-8 -*-
"""Kueue 작업 큐 Admission 흐름과 kube-scheduler 경계.

# 타입 스펙: type-architecture
"""
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 560
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "ARCHITECTURE · KUEUE ADMISSION & SCHEDULING BOUNDARY",
    "Kueue 작업 큐 입실과 kube-scheduler 경계",
    "네임스페이스 Job 제출 후 LocalQueue, ClusterQueue, Cohort, ResourceFlavor를 거쳐 suspend 해제와 kube-scheduler 노드 바인딩으로 이어지는 흐름입니다.",
    lead="1~4는 Kueue 작업 큐 입실, 5는 kube-controller-manager와 kube-scheduler의 파드 배치입니다",
)

# 3 flat zones (z-order: zones -> arrows -> nodes -> badges -> legend)
d.zone(24, 104, 216, 384, "NAMESPACE · team-a", size=12, c=MUTED)
d.zone(280, 104, 296, 384, "KUEUE · CLUSTER SCOPE", size=12, c=MUTED)
d.zone(636, 104, 260, 384, "ADMITTED · K8S SCHEDULING", size=12, c=MUTED)

# Connectors (all strictly orthogonal, drawn before nodes)
# 1: Job 제출 -> LocalQueue (vertical)
d.arrow([(132, 224), (132, 278)], WARN, "warn", 1.5)
# 2: LocalQueue -> ClusterQueue (horizontal)
d.arrow([(224, 328), (294, 328)], INFO, "info", 1.5)
# 3a: Cohort -> ClusterQueue (dashed vertical down)
d.arrow([(428, 208), (428, 278)], INFO, "info", 1.2, dash="4,3")
# 3b: ResourceFlavor -> ClusterQueue (dashed vertical up)
d.arrow([(428, 412), (428, 378)], INFO, "info", 1.2, dash="4,3")
# 4: ClusterQueue -> Workload Admitted (orthogonal elbow in wide corridor x=576..636)
d.path("M 560 328 H 596 Q 604 328 604 320 V 184 Q 604 176 612 176 H 650", ACC, 1.6, m="acc")
# 5a: Workload Admitted -> kube-scheduler (vertical)
d.arrow([(766, 220), (766, 278)], OK, "ok", 1.5)
# 5b: kube-scheduler -> GPU Nodes (vertical)
d.arrow([(766, 360), (766, 402)], OK, "ok", 1.5)

def card(x, y, w, h, lines, stroke, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="16", sw=1.4)
    else:
        d.box(x, y, w, h, PAPER2, stroke, sw=1.1, r=6)
    cx = x + w // 2
    n = len(lines)
    start_y = y + (h - (n - 1) * 20) // 2 + 4
    for i, (txt, size, col, fam, wt) in enumerate(lines):
        d.t(cx, start_y + i * 20, txt, size, col, fam, "middle", wt)

# Zone 1 nodes
card(40, 136, 184, 88, [
    ("시작: Job 제출 (6 GPU)", 12, INK, KR, 600),
    ("queue-name: team-a-lq", 11, MUTED, MONO, 400),
    ("suspend: true", 12, WARN, MONO, 600),
], WARN)

card(40, 280, 184, 96, [
    ("LocalQueue", 13, INK, MONO, 600),
    ("team-a-lq → team-a-cq", 11, INFO, MONO, 400),
    ("Workload 생성·대기", 12, MUTED, KR, 400),
], INFO)

# Zone 2 nodes
card(296, 136, 264, 72, [
    ("Cohort (ai-research)", 13, INK, MONO, 600),
    ("team-b 유휴 +2 GPU 대여", 12, INFO, KR, 400),
], INFO)

card(296, 280, 264, 96, [
    ("ClusterQueue (team-a-cq)", 13, INK, MONO, 600),
    ("nominal: 4 + borrow: 2", 12, ACC, MONO, 600),
    ("Admission 승인 (6 / 8 GPU)", 12, INK, KR, 600),
], ACC, focal=True)

card(296, 412, 264, 60, [
    ("ResourceFlavor (gpu-h100)", 12, INK, MONO, 600),
    ("accelerator: nvidia-h100", 11, INFO, MONO, 400),
], INFO)

# Zone 3 nodes
card(652, 136, 228, 84, [
    ("Workload Admitted", 13, INK, MONO, 600),
    ("Job suspend: false", 12, OK, MONO, 600),
    ("nodeSelector 자동 주입", 12, MUTED, KR, 400),
], OK)

card(652, 280, 228, 80, [
    ("kube-scheduler", 13, INK, MONO, 600),
    ("Pod 6개 생성 후 바인딩", 12, MUTED, KR, 400),
], OK)

card(652, 404, 228, 68, [
    ("GPU 노드 2대 (H100)", 13, INK, KR, 600),
    ("6 / 8 GPU 실행", 12, OK, MONO, 600),
], OK)

# Step badges (r=10, offset cleanly from lines and zone borders)
def badge(cx, cy, txt, col):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{col}" stroke-width="1.2"/>')
    d.t(cx, cy + 4, txt, 11, col, MONO, "middle", 600)

badge(156, 252, "1", WARN)
badge(260, 304, "2", INFO)
badge(452, 244, "3", INFO)
badge(452, 396, "3", INFO)
badge(622, 252, "4", ACC)
badge(790, 248, "5", OK)

LEG_Y = 516
d.legend(LEG_Y, [
    ("웹훅 대기", WARN),
    ("큐 · 대여 · Flavor", INFO),
    ("Admission 승인", ACC),
    ("해제 · 바인딩", OK),
])

d.save("03-01.kueue-admission-flow.svg")

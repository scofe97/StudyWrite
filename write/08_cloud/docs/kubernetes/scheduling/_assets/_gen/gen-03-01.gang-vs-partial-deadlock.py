# -*- coding: utf-8 -*-
"""8-GPU 클러스터 6-GPU Job 2개 동시 진입 시 기본 스케줄러 대 Kueue 경로 비교.

# 타입 스펙: type-flowchart
"""
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 704
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "FLOWCHART · PARTIAL DEADLOCK VS KUEUE ALL-OR-NOTHING",
    "기본 스케줄러 교착 대 Kueue All-or-Nothing",
    "8-GPU 클러스터에 6-GPU Job A와 Job B가 동시 진입할 때 기본 스케줄러의 부분 점유 교착 경로와 Kueue 입실 및 waitForPodsReady 복구 경로를 수치로 비교합니다.",
    lead="왼쪽(A1~A4)은 파드 단위 배치 교착, 오른쪽(B1~B5)은 작업 단위 할당량 입실과 타임아웃 복구입니다",
)

# Track separator
d.line(332, 168, 332, 644, RULE, 1.0, "4 4")

# Connectors drawn before shapes (strictly orthogonal)
# Start oval -> left track A1 & right track B1
d.path("M 460 132 V 152 H 172 V 202", BAD, 1.4, m="bad")
d.path("M 460 132 V 152 H 524 V 202", OK, 1.4, m="ok")

# Left Track A (cx=172)
d.arrow([(172, 260), (172, 290)], WARN, "warn", 1.4)
d.arrow([(172, 368), (172, 402)], BAD, "bad", 1.4)
d.arrow([(172, 460), (172, 498)], BAD, "bad", 1.4)

# Right Track B (cx=524)
d.arrow([(524, 260), (524, 290)], INFO, "info", 1.4)
# B2 -> right (Job B wait)
d.arrow([(652, 328), (722, 328)], INFO, "info", 1.4)
# B2 -> down (Job A admitted)
d.arrow([(524, 368), (524, 402)], ACC, "acc", 1.5)
# B3 -> B4 diamond
d.arrow([(524, 460), (524, 486)], OK, "ok", 1.4)
# B4 -> down (B5 complete)
d.arrow([(524, 568), (524, 594)], OK, "ok", 1.5)
# B4 -> right (evict & requeue)
d.arrow([(656, 528), (722, 528)], WARN, "warn", 1.4)

def oval(x, y, w, h, lines, col, fill=PAPER2):
    r = h // 2
    d.box(x, y, w, h, fill, col, sw=1.3, r=r)
    cx = x + w // 2
    n = len(lines)
    sy = y + (h - (n - 1) * 18) // 2 + 4
    for i, (txt, sz, c, fam, wt) in enumerate(lines):
        d.t(cx, sy + i * 18, txt, sz, c, fam, "middle", wt)

def step(x, y, w, h, lines, col):
    d.box(x, y, w, h, PAPER2, col, sw=1.1, r=6)
    cx = x + w // 2
    n = len(lines)
    sy = y + (h - (n - 1) * 20) // 2 + 4
    for i, (txt, sz, c, fam, wt) in enumerate(lines):
        d.t(cx, sy + i * 20, txt, sz, c, fam, "middle", wt)

def diamond(cx, cy, hw, hh, lines, col, focal=False):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    fill = f"{col}18" if focal else PAPER2
    sw = 1.5 if focal else 1.2
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')
    n = len(lines)
    sy = cy - (n - 1) * 9 + 4
    for i, (txt, sz, c, fam, wt) in enumerate(lines):
        d.t(cx, sy + i * 18, txt, sz, c, fam, "middle", wt)

# Start Oval
oval(260, 92, 400, 40, [
    ("시작: 8-GPU 클러스터 · 6-GPU Job A·B 동시 제출", 13, INK, KR, 600),
], INFO)

# Branch labels cleanly offset to the right of each vertical drop (no arrow crossing!)
d.t(186, 180, "기본 kube-scheduler", 12, BAD, KR, "start", 600)
d.t(538, 180, "Kueue 큐 (할당량 8 GPU)", 12, OK, KR, "start", 600)

# Left Track A nodes
step(32, 204, 280, 56, [
    ("A1 · 파드 개별 바인딩", 13, INK, KR, 600),
    ("Job A 4 GPU + Job B 4 GPU 점유", 12, WARN, MONO, 400),
], WARN)

diamond(172, 328, 112, 38, [
    ("A2 · 잔여 GPU ≥ 2?", 12, INK, KR, 600),
    ("잔여: 0 / 8 GPU", 12, WARN, MONO, 600),
], WARN)
d.t(186, 388, "아니오 (0장)", 12, BAD, KR, "start", 600)

step(32, 404, 280, 56, [
    ("A3 · 잔여 파드 Pending", 13, INK, KR, 600),
    ("A 2개 · B 2개 무기한 대기", 12, MUTED, KR, 400),
], BAD)

oval(32, 500, 280, 56, [
    ("A4 · 부분 점유 교착", 13, BAD, KR, 600),
    ("8 / 8 GPU 유휴 · 학습 0", 12, MUTED, MONO, 400),
], BAD, fill=f"{BAD}14")

# Right Track B nodes
step(364, 204, 320, 56, [
    ("B1 · 웹훅 suspend: true 큐 적재", 13, INK, KR, 600),
    ("Job A (6 GPU) · Job B (6 GPU)", 12, INFO, MONO, 400),
], INFO)

diamond(524, 328, 128, 38, [
    ("B2 · 할당량 적합?", 13, INK, KR, 600),
    ("A: 6/8 · B: 잔여 2", 12, ACC, MONO, 600),
], ACC, focal=True)
d.t(538, 388, "예 · A (6 ≤ 8)", 12, ACC, KR, "start", 600)
d.t(686, 316, "B (6 > 2)", 11, INFO, MONO, "middle", 600)

step(724, 296, 172, 64, [
    ("Job B 대기 유지", 12, INK, KR, 600),
    ("suspend: true", 12, INFO, MONO, 600),
    ("생성 Pod 0개", 12, MUTED, KR, 400),
], INFO)

step(364, 404, 320, 56, [
    ("B3 · Job A 입실 (suspend: false)", 13, INK, KR, 600),
    ("6 / 8 GPU 예약 · 파드 6개 생성", 12, OK, MONO, 400),
], OK)

diamond(524, 528, 132, 40, [
    ("B4 · waitForPodsReady", 11, INK, MONO, 600),
    ("timeout 내 6/6 Ready?", 12, WARN, KR, 600),
], WARN)
d.t(538, 584, "예 · 6/6 Ready", 12, OK, KR, "start", 600)
d.t(688, 516, "타임아웃", 12, WARN, KR, "middle", 600)

oval(364, 596, 320, 48, [
    ("B5 · A 완료 후 B 순차 입실", 13, OK, KR, 600),
    ("All-or-Nothing 완료", 12, MUTED, MONO, 400),
], OK, fill=f"{OK}14")

step(724, 492, 172, 72, [
    ("축출 · 재대기열 투입", 12, WARN, KR, 600),
    ("suspend: true 복귀", 12, MUTED, MONO, 400),
    ("지수 백오프 재시도", 12, MUTED, KR, 400),
], WARN)

LEG_Y = 664
d.legend(LEG_Y, [
    ("교착·실패", BAD),
    ("분기·타임아웃", WARN),
    ("큐 대기", INFO),
    ("할당량 판정", ACC),
    ("정상 실행", OK),
])

d.save("03-01.gang-vs-partial-deadlock.svg")

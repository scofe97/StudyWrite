# 16-01 §1 — 복제본별 수동 구성 vs StatefulSet
# replica 하나를 늘릴 때 Deployment 수동 구성(오브젝트 9개)과 StatefulSet(오브젝트 2개)의
# 포함 구조와 관리 개수를 대조한다.
# 타입 스펙: type-nested — 왼쪽은 멤버별 중첩 상자 3벌(총 9개), 오른쪽은 단일 구성(2개 + 자동 PVC).
import sys
sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 508
d = D(
    W, H,
    "KUBERNETES IN ACTION · 16-01",
    "복제본별 수동 구성 vs StatefulSet",
    "각 파드에 전용 볼륨과 고유 주소를 주려면 Deployment는 멤버마다 오브젝트 3종을 수동 생성해야 하지만, StatefulSet은 오브젝트 2개로 자동화한다.",
    "MongoDB 3멤버 기준 오브젝트 개수 비교",
)

# 왼쪽 밴드: Deployment 수동 구성 (오브젝트 9개)
lx, ly, lw, lh = 24, 96, 548, 304
d.box(lx, ly, lw, lh, PAPER2, RULE, 0.9, 8)
d.t(lx + 16, ly + 24, "Deployment 수동 구성 · 오브젝트 9개", 13, SOFT, KR, "start", 600)

for i in range(3):
    mx = 42 + i * 176
    d.box(mx, 134, 160, 224, PAPER, RULE, 0.9, 8)
    d.t(mx + 80, 156, f"멤버 {i}", 12, SOFT, KR, "middle", 600)
    for j, nm in enumerate(("Deployment", "Service", "PVC")):
        ny = 170 + j * 60
        d.box(mx + 12, ny, 136, 48, PAPER2, INFO, 1.1, 6)
        d.t(mx + 80, ny + 21, nm, 12, INFO, MONO, "middle", 600)
        d.t(mx + 80, ny + 39, f"quiz-{i}", 11, MUTED, MONO, "middle")

d.t(lx + lw // 2, 384, "멤버 1개 추가 시 3종 수동 생성", 12, MUTED, KR, "middle")

# 오른쪽 밴드: StatefulSet 단일 구성 (오브젝트 2개)
rx, ry, rw, rh = 592, 96, 304, 304
d.box(rx, ry, rw, rh, PAPER2, RULE, 0.9, 8)
d.t(rx + 16, ry + 24, "StatefulSet 단일 구성 · 오브젝트 2개", 13, SOFT, KR, "start", 600)

rcx = rx + rw // 2
d.box(rx + 24, 142, 256, 56, PAPER2, OK, 1.2, 6)
d.t(rcx, 166, "headless Service", 13, OK, MONO, "middle", 600)
d.t(rcx, 186, "quiz-pods", 11, MUTED, MONO, "middle")

d.box(rx + 24, 214, 256, 56, PAPER2, OK, 1.2, 6)
d.t(rcx, 238, "StatefulSet", 13, OK, MONO, "middle", 600)
d.t(rcx, 258, "replicas: 3", 11, MUTED, MONO, "middle")

d.arrow([(rcx, 274), (rcx, 306)], OK, "ok", 1.5)

d.o.append(
    f'<rect x="{rx + 24}" y="310" width="256" height="68" rx="6" '
    f'fill="{OK}12" stroke="{OK}" stroke-width="1.1" stroke-dasharray="6 4"/>'
)
d.t(rcx, 338, "자동 생성 PVC 3개", 13, OK, KR, "middle", 600)
d.t(rcx, 360, "volumeClaimTemplates", 11, MUTED, MONO, "middle")

# 하단 focal 1곳 — 왼쪽 Deployment 수동 구성 패널 아래에 정렬
fx, fy, fw, fh = 40, 416, 516, 32
d.o.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(fx + fw // 2, fy + 21, "kubectl scale 불가 · 멤버마다 오브젝트 3종 추가", 12, ACC, KR, "middle", 600)

d.legend(464, [("수동 관리 (9개)", INFO), ("직접 작성 2개 + PVC 3개 자동 생성", OK), ("스케일 병목", ACC)])
d.save("16-01-per-replica-deployment.svg")
print("ok")

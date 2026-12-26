# 16-01 §2 — Cattle 대 Pets 교체 조건 비교
# 본문이 Pets vs Cattle 비유를 소프트웨어 신원 복원 조건으로 되받는 구조를 2x4 행렬로 보인다.
# 타입 스펙: type-dp-security-matrix — 행은 관점(Cattle·Pets), 열은 비교 축 4종, 마지막 열이 판정 축.
import sys
sys.path.insert(0, ".")
from dd import D, INFO, OK, INK, MUTED, SOFT, PAPER2, RULE, KR

W, H = 920, 404
d = D(
    W, H,
    "KUBERNETES IN ACTION · 16-01",
    "Cattle 대 Pets — 교체 조건 비교",
    "Deployment 파드는 구별 없이 교체되는 소(Cattle)이고, StatefulSet 파드는 이름·PVC·DNS를 되돌려 받는 애완동물(Pets)이다.",
    "StatefulSet은 원래 PetSet이라 불렸습니다",
)

cols = [
    (168, "관점"),
    (200, "교체 영향"),
    (212, "쿠버네티스 대상"),
    (256, "대체 성립 조건"),
]
rows = [
    (
        [
            ("Cattle (소)", "구별 없는 개체"),
            ("영향 없음", "다른 개체로 대체"),
            ("Deployment 파드", "stateless 워크로드"),
            ("조건 없음", "즉시 교체 가능"),
        ],
        INFO,
    ),
    (
        [
            ("Pets (애완동물)", "고유 이름 · 상태"),
            ("단순 대체 불가", "기존 상태 유실"),
            ("StatefulSet 파드", "stateful 워크로드"),
            ("신원 3요소 복원", "ordinal · PVC · DNS 유지"),
        ],
        OK,
    ),
]

x0, hdr_y, row_h, gap, focal_col = 24, 120, 96, 12, 3
xs = []
cx = x0
for cw, name in cols:
    xs.append((cx, cw))
    d.t(cx + cw // 2, hdr_y, name, 12, SOFT, KR, "middle", 600)
    cx += cw + gap

for r, (cells, rc) in enumerate(rows):
    yy = hdr_y + 20 + r * (row_h + gap)
    for i, (bx, bw) in enumerate(xs):
        hit = (i == focal_col)
        d.o.append(
            f'<rect x="{bx}" y="{yy}" width="{bw}" height="{row_h}" rx="6" '
            f'fill="{rc + "14" if hit else PAPER2}" stroke="{rc if hit else RULE}" '
            f'stroke-width="{1.4 if hit else 1.1}"/>'
        )
        t1, t2 = cells[i]
        d.t(bx + 18, yy + 38, t1, 13, rc if hit else INK, KR, "start", 600)
        d.t(bx + 18, yy + 64, t2, 12, MUTED, KR, "start")

d.legend(360, [("즉시 교체 (Cattle)", INFO), ("신원 복원 (Pets)", OK)])
d.save("16-01-pets-vs-cattle.svg")
print("ok")

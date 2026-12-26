# 16-01 전체 지도 — 파드에 신원을 주는 5단계
# 본문이 노란 띠(§3 headless Service 생성 순서)와 붉은 띠(§4 리플리카 셋 초기화 누락)
# 두 경고만 색으로 강조하고 나머지는 중립 회색으로 둔다고 서술한다.
# 타입 스펙: type-process — 절마다 같은 의미 슬롯이 세로로 반복된다(semantic-patterns Stage framework).
import sys
sys.path.insert(0, ".")
from dd import D, WARN, BAD, INK, MUTED, PAPER2, RULE, KR

W, H = 920, 560
d = D(
    W, H,
    "KUBERNETES IN ACTION · 16-01",
    "파드에 신원을 주는 5단계",
    "Deployment의 스케일 한계에서 출발해 이름·전용 PVC·DNS 신원이 완성되는 5단계 흐름 지도.",
    "§1 막다른 길 · §2 관점 전환 · §3 선언 · §4 확인 · §5 완성",
)

rows = [
    ("§1  막다른 길", "공유 볼륨(RWO) 충돌 · 수동 N벌 한계", None, None),
    ("§2  관점 전환", "Cattle → Pets · ordinal · OrderedReady", None, None),
    ("§3  선언·생성", "headless Service 먼저 · StatefulSet 선언", "Service 없으면 초기화 때 조회 실패", WARN),
    ("§4  생성 확인", "quiz-0~2 · db-data-quiz-N · rs.initiate", "미초기화 시 Ready 정체", BAD),
    ("§5  신원 완성", "A/AAAA · SRV · mongodb+srv 피어 탐색", None, None),
]

x, w, y0, bh, gap = 24, 872, 96, 70, 12
for i, (sec, point, warn, col) in enumerate(rows):
    yy = y0 + i * (bh + gap)
    d.box(x, yy, w, bh, PAPER2, RULE, 0.9, 8)
    if col:
        d.o.append(f'<rect x="{x}" y="{yy}" width="4" height="{bh}" rx="2" fill="{col}"/>')
    d.t(x + 24, yy + 28, sec, 14, col or INK, KR, "start", 600)
    d.t(x + 24, yy + 52, point, 12, MUTED, KR, "start")
    if warn:
        d.t(x + w - 24, yy + 41, warn, 12, col, KR, "end", 600)

d.legend(516, [("생성 순서 경고", WARN), ("초기화 누락 경고", BAD)])
d.save("16-01.chapter-overview.svg")
print("ok")

# 타입 스펙: type-flowchart — 격리 경계를 맡은 쪽이 프로세스 간 공유 통로를 기본 허용하는가에서 갈라지는 흐름. 커널(프로세스 격리)은 합법적 공유 통로 셋 → 전체 소스 트리 4천만 줄(주석·드라이버 포함) → 상대적으로 약한 격리, 하이퍼바이저(VM 격리)는 기본 비공유(명시적 최소 채널만 허용) → 초기 Xen 코어 5만 줄(운영 TCB엔 dom0·QEMU 포함) → 상대적으로 강한 격리. focal 은 갈림 마름모.
# 사실 출처: 노트 §5(ps · /proc · IPC 공유 메모리 통로 셋, VM 기본 비공유 + Xen grant tables·virtio 명시적 최소 채널, Linux 6.14-rc1 2025.01 전체 소스 트리 4천만 줄 vs 초기 Xen 코어 5만 줄·운영 TCB, 상대적 격리 강도와 사이드채널 예외)
# Layout conventions: 시작 타원 y=96 h=36, 마름모 y=172 h=96 폭 256, 가지 열 중심 x=224·696 폭 400, 상자 h=84 · stride 120(y=308·428·548). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, BAD, KR, MONO

W, H = 920, 704
CXS = [224, 696]
BW, BH = 400, 84
BY = [308, 428, 548]
MID = 460


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "FLOWCHART · 05-01 §5",
    "공유 통로가 많은 커널은 코드가 크고, 기본 비공유인 하이퍼바이저는 작습니다",
    "격리 경계를 맡은 쪽이 프로세스 간 공유 통로를 기본 허용하는가에서 갈라지는 흐름도. "
    "커널은 ps, /proc, IPC(공유 메모리 포함) 세 통로를 기본 허용하고 Linux 전체 소스 트리(주석·문서·빈 줄·드라이버 포함, 2025.01 6.14-rc1)는 4천만 줄 규모여서 상대적으로 약한 격리가 된다. "
    "하이퍼바이저는 기본 비공유(Xen grant tables·virtio 같은 명시적 최소 채널만 허용)이고 초기 Xen 코어는 약 5만 줄(운영 TCB에는 dom0·QEMU 포함)이어서 공격 표면이 작아 상대적으로 강한 격리를 얻는다.",
    lead="비교 단서: Linux 4천만 줄은 전체 소스 트리 기준이며, 실제 VM 운영 TCB 에는 하이퍼바이저 코어 외 dom0·QEMU 가 포함됩니다.",
)

# 시작 타원 (트리거)
d.o.append(
    f'<rect x="{MID - 128}" y="92" width="256" height="36" rx="18" '
    f'fill="#161B22" stroke="#BFC0C038" stroke-width="0.9"/>'
)
d.t(MID, 115, "시작: 격리 경계 비교", 14, INK, KR, "middle", 600)

# 갈림 마름모 (focal)
cy = 220
d.arrow([(MID, 130), (MID, 168)], SOFT, "soft", 1.3)
d.o.append(
    f'<polygon points="{MID},172 {MID + 128},{cy} {MID},268 {MID - 128},{cy}" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(MID, cy - 3, "서로 볼 통로를", 13, INK, KR, "middle", 600)
d.t(MID, cy + 16, "기본 허용하는가", 13, INK, KR, "middle", 600)

# 갈래 화살표
for k, (label, cx) in enumerate((("예 (허용)", CXS[0]), ("아니오 (비공유)", CXS[1]))):
    xs = MID - 130 if k == 0 else MID + 130
    d.arrow([(xs, cy), (cx, cy), (cx, BY[0] - 4)], SOFT, "soft", 1.3)
    d.t((xs + cx) / 2, cy - 10, label, 13, MUTED, KR, "middle", 600)

# 가지별 단계 (1 · 2 · 3)
BRANCH_TITLE = ["커널 — 프로세스 격리", "하이퍼바이저 — VM 격리"]
BOXES = [
    [  # 커널
        (None, "합법적 공유 통로 셋", ["ps · /proc · IPC (공유 메모리 포함)", "프로세스 간 정보·메모리 공유 허용"]),
        (None, "전체 소스 트리 규모", ["Linux 4천만 줄 (6.14-rc1 · 2025.01)", "주석·문서·빈 줄·전체 드라이버 포함"]),
        (BAD, "상대적으로 약한 격리", ["의도치 않은 접근 허용 결함 가능성", "커널 취약점이 호스트 전체로 확산"]),
    ],
    [  # 하이퍼바이저
        (None, "기본 비공유 경계", ["다른 VM 프로세스·메모리 기본 비가시", "명시적 최소 채널만 허용 (grant tables·virtio)"]),
        (None, "초기 하이퍼바이저 코어", ["초기 Xen 코어 약 5만 줄 (단순한 역할)", "운영 TCB 에는 dom0 · QEMU 포함"]),
        (OK, "상대적으로 강한 격리", ["좁은 공격 표면 · 낮은 결함 가능성", "단, CPU 사이드채널·하이퍼바이저 버그 예외"]),
    ],
]

for k in range(2):
    cx = CXS[k]
    x = cx - BW // 2
    d.t(cx + 12, 280, BRANCH_TITLE[k], 13, INK, KR, "start", 600)
    for n in range(2):
        d.arrow([(cx, BY[n] + BH + 2), (cx, BY[n + 1] - 4)], SOFT, "soft", 1.3)
        d.t(cx + 12, BY[n] + BH + 23, ("코드 규모", "공격 표면")[n], 13, MUTED, KR, "start", 600)
    for n, (col, title, subs) in enumerate(BOXES[k]):
        y = BY[n]
        fit(title, 14, BW - 24)
        if col:
            d.tone(x, y, BW, BH, col, 6, "14", 1.2)
        else:
            d.box(x, y, BW, BH)
        d.t(x + 14, y + 22, str(n + 1), 12, SOFT, MONO, "start", 600)
        d.t(cx, y + 26, title, 14, col or INK, kr(title), "middle", 600)
        for m, s in enumerate(subs):
            fit(s, 13, BW - 20)
            d.t(cx, y + 49 + m * 20, s, 13, MUTED, kr(s), "middle")

d.legend(660, [("격리 분기", ACC), ("상대적 약한 격리", BAD), ("상대적 강한 격리", OK)])
d.save(str(ASSETS / "05-01.isolation-strength.svg"))
print("ok 05-01 isolation-strength")

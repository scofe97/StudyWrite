# 타입 스펙: type-architecture — 일반 VM(기준선)과 VM 격리 세 방식(Kata Containers · Firecracker · Unikernel/Nabla)의 실행 계층을 4열로 대조한다. 왼쪽 일반 VM의 범용 OS·전체 장치 열거에서 오른쪽으로 갈수록 경량 VM, 최소 장치 모델(≤125ms), 앱+라이브러리 OS 단일 이미지(Nabla 7 syscall)로 어느 계층을 덜어 내는지 보인다. focal 은 Firecracker 의 최소 장치 모델.
# 사실 출처: 노트 §5(일반 VM 펌웨어 초기화·PCI 장치 열거·느린 부팅, Kata 표준 OCI·전용 게스트 커널·경량 VM·Dragonball·중첩 가상화, Firecracker 최소 장치 모델·100ms 안팎 ≤125ms·Lambda/Fargate·KVM 필수, Unikernel 단일 이미지·빠른 시작·재빌드, Nabla 라이브러리 OS·호스트 7 syscall·runnc 아카이브)
# Layout conventions: 4열(X0=24 · CW=220 · GAP=16 · NW=204 · W=984), 열 구역 y=96 h=408, Tier 1 y=160 h=64, Tier 2 y=264 h=80(Col 3 은 Tier 1+2 병합 h=184), Tier 3 y=400 h=88, 범례 y=532, H=576. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, WARN, INFO, KR, MONO, RULE

W, H = 984, 576
X0, CW, GAP = 24, 220, 16
NW = 204


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def node(d, x, y, w, h, title, subs, col=None, op="14", sw=1.2, tsize=13, ssize=13):
    fit(title, tsize, w - 12)
    if col:
        d.tone(x, y, w, h, col, 6, op, sw)
    else:
        d.box(x, y, w, h)
    n = len(subs)
    step = 22 if h >= 140 else 20
    tb = round(y + h / 2 - (step * n) / 2 + 4)
    d.t(x + w / 2, tb, title, tsize, col or INK, kr(title), "middle", 600)
    for i, s in enumerate(subs):
        fit(s, ssize, w - 12)
        d.t(x + w / 2, tb + 22 + step * i, s, ssize, MUTED, kr(s), "middle")


d = D(W, H, "ARCHITECTURE · 08-01 §5",
      "VM 격리 세 방식은 일반 VM에서 서로 다른 계층을 덜어 냅니다",
      "왼쪽에서 오른쪽으로 일반 VM, Kata Containers, Firecracker, Unikernel/Nabla 네 열의 실행 계층 비교. "
      "일반 VM은 범용 OS와 게스트 커널·전체 PCI 장치 열거 때문에 수십 초 걸린다. "
      "Kata Containers는 표준 OCI 이미지를 전용 게스트 커널 경량 VM(Dragonball)에서 돌린다. "
      "Firecracker는 레거시 장치를 없앤 최소 장치 모델로 부팅을 100ms 안팎(≤125ms)으로 줄인다. "
      "Unikernel/Nabla는 앱과 라이브러리 OS를 단일 이미지로 합쳐 범용 OS 계층을 제거하며 Nabla는 호스트 7 syscall만 허용한다.",
      lead="같은 커널 비공유 경계 위에서 어느 층을 깎아내는지에 따라 부팅 시간, 공격 표면, OCI 호환성이 갈립니다.")

ZY, ZH = 96, 408
T1Y, T1H = 160, 64
T2Y, T2H = 264, 80
T3Y, T3H = 400, 88

COLS = [
    dict(
        head="일반 VM",
        tag="기준선 · 풀 OS",
        t1=("앱 + 범용 OS", ["안 쓰는 코드 다수"], WARN, "12", 1.1),
        t2=("게스트 커널 + 전체 장치", ["펌웨어 · PCI 장치 열거"], WARN, "12", 1.1),
        boot=("수십 초", WARN, "warn", 1.4),
        t3=("하이퍼바이저", ["커널 비공유", "공격 표면 · 자원 무거움"], None, "14", 1.2),
    ),
    dict(
        head="Kata Containers",
        tag="OCI 그대로 · 경량 VM",
        t1=("컨테이너 앱", ["표준 OCI 이미지 그대로"], None, "14", 1.2),
        t2=("전용 게스트 커널", ["경량 VM · Dragonball"], INFO, "14", 1.2),
        boot=("경량 VM 부팅", MUTED, "ar", 1.4),
        t3=("KVM 하이퍼바이저", ["커널 비공유", "중첩 가상화 필요"], INFO, "14", 1.2),
    ),
    dict(
        head="Firecracker",
        tag="최소 장치 모델",
        t1=("워크로드 앱", ["Lambda · Fargate 검증"], None, "14", 1.2),
        t2=("경량 커널 + 최소 장치", ["레거시 장치 제거"], ACC, "1F", 1.6),
        boot=("≤ 125ms", ACC, "acc", 1.8),
        t3=("KVM 하이퍼바이저", ["커널 비공유 · 100ms 안팎", "중첩 가상화 필요"], INFO, "14", 1.2),
    ),
    dict(
        head="Unikernel / Nabla",
        tag="재빌드 · runnc 아카이브",
        merged=("앱 + 라이브러리 OS", ["단일 이미지 컴파일", "범용 OS 계층 제거", "공격 표면 극소화"], OK, "14", 1.2),
        boot=("빠른 시작", OK, "ok", 1.4),
        t3=("하이퍼바이저 · Nabla", ["Unikernel: 직부팅", "Nabla: 호스트 7 syscall"], None, "14", 1.2),
    ),
]

# 1) 열 구역 (화살표·노드보다 먼저)
for i in range(len(COLS)):
    zx = X0 + i * (CW + GAP)
    d.o.append(f'<rect x="{zx}" y="{ZY}" width="{CW}" height="{ZH}" rx="8" fill="none" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="6 5"/>')

# 2) 화살표 (노드보다 먼저)
for i, c in enumerate(COLS):
    zx = X0 + i * (CW + GAP)
    cx = zx + CW // 2
    if "merged" not in c:
        d.arrow([(cx, T1Y + T1H + 2), (cx, T2Y - 4)], MUTED, "ar", 1.3)
    blbl, bcol, bmk, bsw = c["boot"]
    d.arrow([(cx, T2Y + T2H + 2), (cx, T3Y - 4)], bcol, bmk, bsw)
    fit(blbl, 13, CW // 2 - 14)
    d.t(cx + 10, T2Y + T2H + 32, blbl, 13, bcol, kr(blbl), "start", 600 if bcol == ACC else 400)

# 3) 열 헤더 및 실행 계층 노드
for i, c in enumerate(COLS):
    zx = X0 + i * (CW + GAP)
    bx = zx + 8
    cx = zx + CW // 2
    fit(c["head"], 13, CW - 12)
    fit(c["tag"], 13, CW - 12)
    d.t(cx, 120, c["head"], 13, INK, kr(c["head"]), "middle", 600)
    d.t(cx, 140, c["tag"], 13, MUTED, kr(c["tag"]), "middle")

    if "merged" in c:
        t, s, col, op, sw = c["merged"]
        node(d, bx, T1Y, NW, T2Y + T2H - T1Y, t, s, col, op, sw)
    else:
        t, s, col, op, sw = c["t1"]
        node(d, bx, T1Y, NW, T1H, t, s, col, op, sw)
        t, s, col, op, sw = c["t2"]
        node(d, bx, T2Y, NW, T2H, t, s, col, op, sw)

    t, s, col, op, sw = c["t3"]
    node(d, bx, T3Y, NW, T3H, t, s, col, op, sw)

d.legend(532, [
    ("제거 대상 (풀 OS·장치)", WARN),
    ("전용 커널 · KVM", INFO),
    ("최소 장치 모델", ACC),
    ("단일 이미지", OK),
])
d.save(str(ASSETS / "08-01.vm-isolation-modes.svg"))
print("ok 08-01 vm-isolation-modes")

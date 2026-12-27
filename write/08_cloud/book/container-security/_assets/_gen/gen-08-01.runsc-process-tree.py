# 타입 스펙: type-tree — 호스트 ps fax 에서 관찰되는 runsc 프로세스 트리(runsc run my-box → runsc-gofer + runsc-sandbox → 자식 1개 → 손자 3개, 2020 ptrace 기준·현행 Systrap)와 샌드박스 내부 runsc ps my-box 의 프로세스 트리(PID 1: sh → PID 2: sleep 300)를 좌우로 대조한다. focal 은 호스트 ps 에 안 보이는 내부 PID 2: sleep 300.
# 사실 출처: 노트 §4 > runsc 실습과 프로세스 격리 관찰(sudo runsc run my-box, sleep 300 &, runsc ps my-box 의 PID 1 sh · PID 2 sleep 300, 호스트 ps -eaf | grep sleep 에 grep 자신만 잡힘, 2020 ptrace 기준 ps fax 의 runsc run 아래 Gofer·Sentry 및 sandbox 자식 1개·손자 3개 모두 runsc 실행 파일, 2023년 중반 이후 기본 Systrap 변경 단서, 호스트 root 의 runsc exec my-box sh 예외)
# Layout conventions: 좌측 호스트 구역 x=24 w=612(4단계 트리: Depth 0 y=148 · Depth 1 y=228 · Depth 2 y=308 · Depth 3 y=388, 노드 폭 2종 NW1=184 · NW2=120, h=48), 우측 샌드박스 구역 x=656 w=304(Depth 0 y=196 · Depth 1 y=320, NW1=184, h=52), 하단 확인 카드 y=460 h=52, 범례 y=552, W=984 H=596. 직각 버스 선(1.2px). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, WARN, INFO, KR, MONO, RULE

W, H = 984, 596
NW1, NW2 = 184, 120
NH = 48


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def node(d, cx, y, w, h, title, sub, col=None, op="14", sw=1.2, tmono=False):
    x = cx - w // 2
    fit(title, 13, w - 12)
    fit(sub, 13, w - 12)
    if col:
        d.tone(x, y, w, h, col, 6, op, sw)
    else:
        d.box(x, y, w, h)
    d.t(cx, y + h // 2 - 4, title, 13, col or INK, MONO if tmono else kr(title), "middle", 600)
    d.t(cx, y + h // 2 + 16, sub, 13, MUTED, kr(sub), "middle")


def tree_bus(d, px, py_bot, children_cx, cy_top, c=SOFT):
    """부모 하단 → 수평 버스 → 각 자식 상단 (직각 계층 연결선)."""
    ym = (py_bot + cy_top) // 2
    d.line(px, py_bot, px, ym, c, 1.2)
    xs = [px] + list(children_cx)
    d.line(min(xs), ym, max(xs), ym, c, 1.2)
    for cx in children_cx:
        d.line(cx, ym, cx, cy_top, c, 1.2)


d = D(W, H, "TREE · 08-01 §4",
      "호스트 ps 에는 runsc 트리만 보이고, sleep 300 은 샌드박스 안에서만 보입니다",
      "왼쪽 호스트 시야(ps fax, 2020 ptrace 기준·현행 기본 Systrap)는 runsc run my-box 부모 아래 runsc-gofer 와 "
      "runsc-sandbox(Sentry) 가 뜨고, sandbox 아래 자식 1개와 손자 3개까지 모두 runsc 실행 파일만 나타나며 "
      "ps -eaf | grep sleep 에 컨테이너 sleep 이 잡히지 않는다. "
      "오른쪽 샌드박스 내부 시야(runsc ps my-box)에서는 PID 1: sh 아래 PID 2: sleep 300 이 보인다. "
      "단 호스트 root 는 runsc exec my-box sh 로 진입할 수 있는 예외가 있다.",
      lead="호스트와 샌드박스 내부의 프로세스 시야가 분리되지만, 호스트 root 의 runsc exec 진입 예외는 남습니다.")

# 1) 좌우 구역 틀 (연결선·노드보다 먼저)
LZ_X, LZ_W = 24, 612
RZ_X, RZ_W = 656, 304
ZY, ZH = 92, 436
d.o.append(f'<rect x="{LZ_X}" y="{ZY}" width="{LZ_W}" height="{ZH}" rx="8" fill="#161B2240" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="6 5"/>')
d.o.append(f'<rect x="{RZ_X}" y="{ZY}" width="{RZ_W}" height="{ZH}" rx="8" fill="#161B2240" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="6 5"/>')

# 구역 헤더
d.t(LZ_X + 16, ZY + 24, "호스트 시야 (ps fax)", 13, INK, KR, "start", 600)
d.t(LZ_X + LZ_W - 16, ZY + 24, "2020 ptrace 기준 · 현행 Systrap", 13, MUTED, KR, "end")
d.t(RZ_X + 16, ZY + 24, "샌드박스 내부 시야", 13, INK, KR, "start", 600)
d.t(RZ_X + RZ_W - 16, ZY + 24, "runsc ps my-box", 12, MUTED, MONO, "end")

# 좌측 호스트 트리 좌표
CX_ROOT = 280
CX_GOFER, CX_SBOX = 132, 428
CX_CHILD = 428
CX_LEAVES = [296, 428, 560]
Y0, Y1, Y2, Y3 = 148, 228, 308, 388

# 우측 샌드박스 트리 좌표
RCX = 808
RY0, RY1 = 196, 320
RNH = 52

# 2) 직각 트리 연결선 (노드보다 먼저)
tree_bus(d, CX_ROOT, Y0 + NH, [CX_GOFER, CX_SBOX], Y1)
d.line(CX_SBOX, Y1 + NH, CX_CHILD, Y2, SOFT, 1.2)
tree_bus(d, CX_CHILD, Y2 + NH, CX_LEAVES, Y3)
d.line(RCX, RY0 + RNH, RCX, RY1, SOFT, 1.2)

# 3) 좌측 호스트 트리 노드
node(d, CX_ROOT, Y0, NW1, NH, "runsc run my-box", "호스트 부모 프로세스", tmono=True)
node(d, CX_GOFER, Y1, NW1, NH, "runsc-gofer", "파일 경계 프로세스", INFO, tmono=True)
node(d, CX_SBOX, Y1, NW1, NH, "runsc-sandbox", "Sentry (앱 커널)", INFO, tmono=True)
node(d, CX_CHILD, Y2, NW1, NH, "runsc", "sandbox 자식 1개", tmono=True)
for idx, lcx in enumerate(CX_LEAVES, 1):
    # 말단 리프는 얇은 테두리(0.8)로 종단 계층 구분
    lx = lcx - NW2 // 2
    d.box(lx, Y3, NW2, NH, stroke=RULE, sw=0.8)
    d.t(lcx, Y3 + 20, "runsc", 13, INK, MONO, "middle", 600)
    d.t(lcx, Y3 + 40, f"손자 {idx}", 13, MUTED, KR, "middle")

# 좌측 하단 관찰 요약 카드
d.box(40, 460, 580, 52)
d.t(330, 482, "ps -eaf | grep sleep  →  grep sleep", 12, INK, MONO, "middle", 600)
d.t(330, 502, "호스트 프로세스 트리에 컨테이너 sleep 미노출", 13, MUTED, KR, "middle")

# 4) 우측 샌드박스 트리 노드
node(d, RCX, RY0, NW1, RNH, "PID 1: sh", "PPID 0 · 컨테이너 셸", tmono=True)
node(d, RCX, RY1, NW1, RNH, "PID 2: sleep 300", "PPID 1 · 호스트 미노출", ACC, "1F", 1.6, tmono=True)

# 우측 하단 예외 카드
d.tone(672, 460, 272, 52, WARN, 6, "12", 1.1)
d.t(808, 482, "호스트 root 진입 예외", 13, WARN, KR, "middle", 600)
d.t(808, 502, "runsc exec my-box sh", 12, MUTED, MONO, "middle")

d.legend(552, [
    ("gVisor 런타임 프로세스", INFO),
    ("내부 대상 (sleep 300)", ACC),
    ("호스트 root 예외", WARN),
])
d.save(str(ASSETS / "08-01.runsc-process-tree.svg"))
print("ok 08-01 runsc-process-tree")

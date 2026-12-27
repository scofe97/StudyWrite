# 02-01 §오버헤드·시작 시간 — 게스트 OS 가 서버 공간과 기동 시간을 먹는다
# 타입 스펙: type-gantt — 하단 기동 타임라인(t=0 출발선·비선형 축 · VM 부팅 대 컨테이너 프로세스 시작)이 핵심이고,
#           상단에 같은 물리 서버의 개념 자원 배분(하이퍼바이저 + VM 1/VM 2 묶음)을 병치해 게스트 OS 비용을 연결한다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 560
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 02-01",
      "게스트 OS 가 서버 공간과 기동 시간을 먹는다",
      "같은 물리 서버의 개념 비교에서 VM 2개는 하이퍼바이저와 게스트 OS 2개가 자원을 차지해 앱 2개가 들어가고 "
      "게스트 OS 부팅에 수십 초가 걸린다. 컨테이너는 호스트 OS 하나를 공유해 앱 4개를 올리고 부팅 없이 "
      "프로세스를 초 이하로 시작한다(JVM 등 앱 준비 시간 별도).",
      lead="비실측 개념도 — 오토스케일링과 장애 복구처럼 새 인스턴스를 빨리 띄울 때 차이가 벌어집니다")

# ── 1) 상단 밴드: 같은 물리 서버 개념 자원 배분 ─────────────────────────
d.box(24, 96, 912, 184, PAPER2, RULE, 0.9, 8)
d.t(40, 120, "1. 같은 물리 서버 자원 배분 (비실측 개념도)", 13, SOFT, KR, "start", 600)
d.t(916, 120, "칸 폭은 개념 비중 · 실측 비례 아님", 13, MUTED, KR, "end")

# 행 1: VM 2개 (x=176..904, 총 폭 728px)
RY1 = 154
d.t(152, RY1 + 16, "VM 2개", 13, INK, KR, "end", 600)
d.t(152, RY1 + 36, "앱 2개 수용", 13, BAD, KR, "end")

# 호스트 OS + 하이퍼바이저 (타입 2 기준 개념 배치)
d.box(176, RY1, 96, 40, PAPER, RULE, 1.0, 6)
d.t(176 + 48, RY1 + 25, "호스트 OS", 13, MUTED, KR, "middle", 600)

d.tone(280, RY1, 104, 40, INFO, r=6, op="14", sw=1.1)
d.t(280 + 52, RY1 + 25, "하이퍼바이저", 13, INFO, KR, "middle", 600)

# VM 1 · VM 2 점선 묶음
for vx, vname, gname, aname in (
    (396, "VM 1", "게스트 OS 1", "App A"),
    (656, "VM 2", "게스트 OS 2", "App B"),
):
    d.o.append(f'<rect x="{vx}" y="132" width="248" height="72" rx="7" '
               f'fill="none" stroke="{RULE}" stroke-width="1.1" stroke-dasharray="5 4"/>')
    d.t(vx + 10, 146, vname, 11, SOFT, MONO, "start", 600)
    d.tone(vx + 8, RY1, 128, 40, BAD, r=6, op="16", sw=1.2)
    d.t(vx + 8 + 64, RY1 + 25, gname, 13, BAD, KR, "middle", 600)
    d.tone(vx + 144, RY1, 96, 40, OK, r=6, op="16", sw=1.2)
    d.t(vx + 144 + 48, RY1 + 25, aname, 13, OK, MONO, "middle", 600)

# 행 2: 컨테이너 (동일 물리 서버 폭 x=176..904)
RY2 = 224
d.t(152, RY2 + 16, "컨테이너", 13, INK, KR, "end", 600)
d.t(152, RY2 + 36, "앱 4개 수용", 13, OK, KR, "end")

d.box(176, RY2, 96, 40, PAPER, RULE, 1.0, 6)
d.t(176 + 48, RY2 + 25, "호스트 OS", 13, MUTED, KR, "middle", 600)

for i, aname in enumerate(("App A", "App B", "App C", "App D")):
    ax = 280 + i * 158
    d.tone(ax, RY2, 150, 40, OK, r=6, op="16", sw=1.2)
    d.t(ax + 75, RY2 + 25, aname, 13, OK, MONO, "middle", 600)

# ── 2) 하단 밴드: 기동 시간 흐름 (Gantt · 비선형 축) ─────────────────────
d.box(24, 296, 912, 200, PAPER2, RULE, 0.9, 8)
d.t(40, 320, "2. 기동 시간 흐름 (실행 명령 → 프로세스 시작 · 축 비선형)", 13, SOFT, KR, "start", 600)

TX0, TX_FAST, TX_SLOW = 176, 356, 604
AXIS_Y, RAIL_BOT = 356, 480
Y_VM_TOP = 372
d.line(TX0, AXIS_Y, 908, AXIS_Y, RULE, 0.8)

# 비선형 축 생략 기호 (//) — TX_FAST 와 TX_SLOW 사이
BRK_X = 480
d.o.append(f'<rect x="{BRK_X - 8}" y="{AXIS_Y - 6}" width="16" height="12" fill="{PAPER2}"/>')
d.line(BRK_X - 4, AXIS_Y + 6, BRK_X, AXIS_Y - 6, MUTED, 1.2)
d.line(BRK_X + 1, AXIS_Y + 6, BRK_X + 5, AXIS_Y - 6, MUTED, 1.2)
d.t(BRK_X, AXIS_Y - 12, "비선형 축 (//)", 13, MUTED, KR, "middle")

# 시간 눈금선 (TX_SLOW 는 게스트 OS 부팅 종료선과 정확히 정렬)
# TX_FAST 점선은 VM 부팅 막대(Y_VM..Y_VM+40) 구간을 건너뛰어 막대 라벨과 겹치지 않게 한다
for tx, lab, c in (
    (TX0, "t=0 실행", MUTED),
    (TX_FAST, "초 이하", OK),
    (TX_SLOW, "수십 초", ACC),
):
    lc = c if c != MUTED else RULE
    if tx == TX_FAST:
        d.line(tx, AXIS_Y, tx, Y_VM_TOP, lc, 1.0, "4 4")
        d.line(tx, Y_VM_TOP + 40, tx, RAIL_BOT, lc, 1.0, "4 4")
    else:
        d.line(tx, AXIS_Y, tx, RAIL_BOT, lc, 1.0, "4 4")
    fam = MONO if all(ord(ch) < 128 for ch in lab) else KR
    d.t(tx, AXIS_Y - 12, lab, 13, c, fam, "middle", 600 if c != MUTED else 400)

# 트랙 1: VM 기동 (focal: 게스트 OS 부팅 — TX0..TX_SLOW 정확 정렬)
Y_VM = 372
d.t(152, Y_VM + 25, "VM 기동", 13, INK, KR, "end", 600)
d.tone(TX0, Y_VM, TX_SLOW - TX0, 40, ACC, r=6, op="18", sw=1.4)
d.t((TX0 + TX_SLOW) // 2, Y_VM + 25, "1. 게스트 OS 부팅 (수십 초)", 13, ACC, KR, "middle", 600)

d.path(f"M {TX_SLOW + 4} {Y_VM + 20} L {TX_SLOW + 32} {Y_VM + 20}", MUTED, 1.5, m="ar")

APP_VM_X = TX_SLOW + 36
d.tone(APP_VM_X, Y_VM, 148, 40, OK, r=6, op="16", sw=1.2)
d.t(APP_VM_X + 74, Y_VM + 25, "2. 프로세스 시작", 13, OK, KR, "middle", 600)
d.t(APP_VM_X + 160, Y_VM + 25, "부팅 뒤 실행", 13, MUTED, KR, "start")

# 트랙 2: 컨테이너 기동 (TX0..TX_FAST 정확 정렬)
Y_CTR = 428
d.t(152, Y_CTR + 25, "컨테이너", 13, INK, KR, "end", 600)
d.tone(TX0, Y_CTR, TX_FAST - TX0, 40, OK, r=6, op="16", sw=1.2)
d.t((TX0 + TX_FAST) // 2, Y_CTR + 25, "1. 프로세스 시작", 13, OK, KR, "middle", 600)
d.t(TX_FAST + 16, Y_CTR + 25, "부팅 없음 (JVM 등 앱 준비 별도)", 13, OK, KR, "start", 600)

d.legend(512, [
    ("호스트 OS", MUTED),
    ("하이퍼바이저", INFO),
    ("게스트 OS 비용", BAD),
    ("부팅 지연 (핵심)", ACC),
    ("앱 · 프로세스 몫", OK),
])
d.save("02-01-overhead-startup.svg")
print("ok overhead-startup")

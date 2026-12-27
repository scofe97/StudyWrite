# 02-01 §셋 비교 — 베어메탈·VM·컨테이너의 커널 배치와 격리 경계
# 타입 스펙: type-layers — 세 격리 방식의 층 구조와 호출 흐름을 같은 바닥선(물리 하드웨어)에 맞춰
#           세 열로 비교한다. 컨테이너 열의 namespace·cgroup 은 호스트 커널 내부 격리 기능으로 배치한다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 640
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 02-01",
      "커널 개수와 격리 경계 — 베어메탈 · VM · 컨테이너",
      "베어메탈은 세 앱이 기본 프로세스 격리만 갖춘 채 단일 커널과 전역 시야를 공유한다. "
      "VM 두 개는 게스트 커널을 분리해 타입 1 하이퍼바이저 위에 올린다. "
      "컨테이너 셋은 공유 호스트 커널 내부의 namespace 와 cgroup 으로 시야와 자원을 격리한다.",
      lead="아래쪽 물리 하드웨어를 같은 높이에 두어 커널 수와 격리 경계 위치를 비교합니다")

COLS = [24, 336, 648]   # 각 폭 288, 간격 24 → 960
COL_W = 288
IN_W = 256
HW_Y, HW_H = 488, 36
CHIP_Y = 548

for x0, title, sub in (
    (COLS[0], "1. 베어메탈", "커널 1개 · 기본 프로세스 격리만"),
    (COLS[1], "2. VM 두 개", "커널 2개 · 커널 완전 분리"),
    (COLS[2], "3. 컨테이너 셋", "커널 1개 · 커널 내 격리"),
):
    d.box(x0, 96, COL_W, 476, PAPER2, RULE, 0.9, 8)
    cx = x0 + COL_W // 2
    d.t(cx, 120, title, 14, INK, KR, "middle", 600)
    d.t(cx, 140, sub, 13, SOFT, KR, "middle")
    d.box(x0 + 16, HW_Y, IN_W, HW_H, PAPER, RULE, 1.0, 6)
    d.t(cx, HW_Y + 23, "물리 하드웨어", 13, MUTED, KR, "middle", 600)

# ── 열 1: 베어메탈 (기본 프로세스 격리만 · 전역 네임스페이스 공유) ────────
X1 = COLS[0] + 16
CX1 = COLS[0] + COL_W // 2
APP_W = 80
for i, nm in enumerate(("App A", "App B", "App C")):
    ax = X1 + i * (APP_W + 8)
    d.tone(ax, 176, APP_W, 44, INFO, r=6, op="14", sw=1.2)
    d.t(ax + APP_W // 2, 203, nm, 13, INFO, MONO, "middle", 600)
    d.line(ax + APP_W // 2, 224, ax + APP_W // 2, 260, MUTED, 1.4)

d.line(X1 + APP_W // 2, 260, X1 + 2 * (APP_W + 8) + APP_W // 2, 260, MUTED, 1.4)
d.path(f"M {CX1} 260 L {CX1} 328", MUTED, 1.5, m="ar")
d.t(CX1 + 10, 290, "기본 프로세스 격리만", 12, MUTED, KR, "start", 600)
d.t(CX1 + 10, 310, "(가상 주소·UID 분리)", 12, SOFT, KR, "start")

d.box(X1, 332, IN_W, 120, PAPER, RULE, 1.1, 6)
d.t(CX1, 372, "단일 호스트 커널", 13, INK, KR, "middle", 600)
d.t(CX1, 400, "파일·네트워크 전역 시야 공유", 13, MUTED, KR, "middle")
d.t(CX1, 426, "물리 RAM 총량 공유", 13, MUTED, KR, "middle")

d.path(f"M {CX1} 456 L {CX1} {HW_Y - 4}", MUTED, 1.5, m="ar")
d.chip(CX1, CHIP_Y, "커널 1 · 전역 시야 공유", MUTED, 13)

# ── 열 2: VM 두 개 (타입 1 하이퍼바이저 예시 · 우측 우회 버스) ───────────
X2 = COLS[1] + 16
CX2 = COLS[1] + COL_W // 2
VM_W = 232              # 오른쪽 24px 우회 통로 확보 (X2+VM_W = 584, 통로 x=600)
VM_CX = X2 + VM_W // 2

def vm_zone(zy, label, apps_list, k_label):
    d.o.append(f'<rect x="{X2}" y="{zy}" width="{VM_W}" height="116" rx="8" '
               f'fill="{PAPER}" stroke="{RULE}" stroke-width="1.1" stroke-dasharray="6 4"/>')
    d.t(X2 + 12, zy + 18, label, 12, SOFT, MONO, "start", 600)
    n = len(apps_list)
    pad = 12
    aw = (VM_W - pad * 2 - (n - 1) * 8) // n
    ay = zy + 26
    for i, nm in enumerate(apps_list):
        ax = X2 + pad + i * (aw + 8)
        d.tone(ax, ay, aw, 28, INFO, r=5, op="14", sw=1.1)
        d.t(ax + aw // 2, ay + 19, nm, 12, INFO, MONO, "middle", 600)
        d.path(f"M {ax + aw // 2} {ay + 30} L {ax + aw // 2} {ay + 50}", BAD, 1.4, m="bad")
    ky = zy + 78
    d.tone(X2 + pad, ky, VM_W - pad * 2, 28, BAD, r=5, op="14", sw=1.2)
    d.t(VM_CX, ky + 19, k_label, 13, BAD, KR, "middle", 600)

vm_zone(156, "VM 1", ["App A", "App B"], "게스트 커널 1")
vm_zone(280, "VM 2", ["App C"], "게스트 커널 2")

# VM 1 → 우측 우회 → 하이퍼바이저 / VM 2 → 직하 → 하이퍼바이저 (간격 >= 22px 로 4배 규칙 준수)
BUS_X = X2 + VM_W + 16   # 600
d.path(f"M {X2 + VM_W + 2} 248 L {BUS_X} 248 L {BUS_X} 420", MUTED, 1.5, m="ar")
d.path(f"M {VM_CX} 398 L {VM_CX} 420", MUTED, 1.5, m="ar")

d.box(X2, 424, IN_W, 34, PAPER, RULE, 1.1, 6)
d.t(CX2, 446, "하이퍼바이저 (타입 1 예시)", 13, INK, KR, "middle", 600)
d.path(f"M {CX2} 462 L {CX2} {HW_Y - 4}", MUTED, 1.5, m="ar")
d.chip(CX2, CHIP_Y, "커널 2 · 강한 격리", BAD, 13)

# ── 열 3: 컨테이너 셋 (namespace·cgroup 을 호스트 커널 내부에 배치) ───────
X3 = COLS[2] + 16
CX3 = COLS[2] + COL_W // 2

# 각 컨테이너 점선 경계 안의 App 프로세스 (화살표 길이를 64px 로 정리, 겹치는 중간 라벨 제거)
for i, nm in enumerate(("App A", "App B", "App C")):
    ax = X3 + i * (APP_W + 8)
    d.o.append(f'<rect x="{ax}" y="176" width="{APP_W}" height="60" rx="6" '
               f'fill="{OK}10" stroke="{OK}" stroke-width="1.2" stroke-dasharray="5 3"/>')
    d.t(ax + APP_W // 2, 200, nm, 13, INFO, MONO, "middle", 600)
    d.t(ax + APP_W // 2, 222, "(컨테이너)", 12, OK, KR, "middle")
    d.path(f"M {ax + APP_W // 2} 240 L {ax + APP_W // 2} 304", OK, 1.4, m="ok")

# 호스트 커널 (공유, ACC focal) — 내부 상단에 namespace · cgroup 포함
d.tone(X3, 308, IN_W, 144, ACC, r=6, op="18", sw=1.4)
d.o.append(f'<rect x="{X3 + 12}" y="320" width="{IN_W - 24}" height="60" rx="5" '
           f'fill="{OK}14" stroke="{OK}" stroke-width="1.2" stroke-dasharray="5 3"/>')
d.t(CX3, 344, "namespace · cgroup", 13, OK, MONO, "middle", 600)
d.t(CX3, 366, "커널 내부 시야 · 자원 격리", 13, MUTED, KR, "middle")

d.t(CX3, 412, "호스트 커널 (공유)", 13, ACC, KR, "middle", 600)
d.t(CX3, 434, "단일 커널이 격리 제공", 13, MUTED, KR, "middle")

d.path(f"M {CX3} 456 L {CX3} {HW_Y - 4}", MUTED, 1.5, m="ar")
d.chip(CX3, CHIP_Y, "커널 1 · 격리 적용", OK, 13)

d.legend(592, [
    ("App 프로세스", INFO),
    ("게스트 커널 (VM)", BAD),
    ("컨테이너 격리 (커널 내)", OK),
    ("공유 호스트 커널 (핵심)", ACC),
])
d.save("02-01-baremetal-vm-container.svg")
print("ok baremetal-vm-container")

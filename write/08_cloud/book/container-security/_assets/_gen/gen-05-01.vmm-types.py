# 타입 스펙: type-architecture — VMM 세 배치(Type 1 · Type 2 · KVM+QEMU)의 실행 계층과 경계 비교. 게스트·호스트 유저 공간·호스트 커널/특권 계층·물리 하드웨어 네 대역으로 구획하고, KVM 열은 게스트 CPU↔KVM 모듈 직접 경로와 유저공간 QEMU(/dev/kvm) 측면 협업을 분리해 그린다. focal 은 호스트 Linux 커널 안의 KVM 모듈.
# 사실 출처: 노트 §3(Type 1 베어메탈 위 직접 · Type 2 Windows·macOS·Linux 호스트 위 유저공간 VMM과 특권 구성 요소 · KVM 호스트 Linux 커널 모듈 직접 실행 + 유저공간 QEMU 장치 에뮬레이션 /dev/kvm 협업)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, KR, MONO

W, H = 920, 624
# 열 배치 (좌측 대역 라벨 x=16..96, 3열 x=104..904)
COLS_X = [104, 332, 604]
COLS_W = [212, 256, 300]

HEAD_Y, HEAD_H = 96, 44
Y_GUEST, H_GUEST = 156, 60       # 156..216
Y_USER, H_USER = 264, 64         # 264..328 (gap 48 → 42px arrow, short 회피)
Y_BOUND = 356                    # 유저/커널 경계 점선 (gap 56 의 중심)
Y_KERN, H_KERN = 384, 64         # 384..448
Y_HW, H_HW = 496, 56             # 496..552 (gap 48)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE · 05-01 §3",
    "VMM 배치는 베어메탈 위, 호스트 유저 공간, 커널 KVM+QEMU 협업 셋으로 갈립니다",
    "Type 1, Type 2, KVM+QEMU 세 배치의 실행 계층 비교. "
    "Type 1 은 호스트 OS 없이 하이퍼바이저가 하드웨어 위에서 직접 게스트를 제어한다. "
    "Type 2 는 Windows·macOS·Linux 호스트 OS 위 유저 공간에 VMM 애플리케이션(VirtualBox·Parallels·QEMU)이 놓인다. "
    "KVM 은 호스트 Linux 커널 안의 모듈이 게스트 CPU·메모리를 유저공간 중계 없이 직접 가속하고, 유저공간 VMM 인 QEMU 가 /dev/kvm 으로 가상 장치 에뮬레이션을 협업한다.",
    lead="KVM 은 게스트 CPU 를 커널 모듈이 직접 가속하고, 유저공간 QEMU 가 /dev/kvm 으로 가상 장치 에뮬레이션을 맡아 Type 1·2 경계에 놓입니다.",
)

# 열 머리
HEADS = [("Type 1", "베어메탈"), ("Type 2", "호스티드"), ("KVM + QEMU", "경계 배치")]
for j, (name, sub) in enumerate(HEADS):
    x, w = COLS_X[j], COLS_W[j]
    d.box(x, HEAD_Y, w, HEAD_H, "#161B22")
    d.t(x + 14, HEAD_Y + 27, name, 14, INK, MONO, "start", 600)
    d.t(x + w - 14, HEAD_Y + 27, sub, 13, MUTED, KR, "end")

# 좌측 대역 라벨
TIERS = [
    (Y_GUEST + H_GUEST / 2 + 5, "게스트 VM"),
    (Y_USER + H_USER / 2 + 5, "유저 공간"),
    (Y_KERN + H_KERN / 2 + 5, "커널 계층"),
    (Y_HW + H_HW / 2 + 5, "하드웨어"),
]
for ty, name in TIERS:
    d.t(16, ty, name, 13, MUTED, KR, "start", 600)

# 유저 / 커널 경계 점선 (열 영역 전체 가로지름)
d.line(104, Y_BOUND, 904, Y_BOUND, SOFT, 1.0, "6 4")
d.o.append(f'<rect x="12" y="{Y_BOUND - 10}" width="84" height="20" rx="3" fill="{PAPER}"/>')
d.t(16, Y_BOUND + 4, "유저/커널 경계", 12, MUTED, KR, "start", 600)


def box_node(x, y, w, h, title, sub=None, c=None, focal=False, sub_size=13):
    fit(title, 14, w - 16)
    if sub:
        fit(sub, sub_size, w - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c
    else:
        d.box(x, y, w, h)
        tcol = INK
    if sub:
        d.t(x + w / 2, y + 25, title, 14, tcol, kr(title), "middle", 600)
        d.t(x + w / 2, y + 47, sub, sub_size, MUTED, kr(sub), "middle")
    else:
        d.t(x + w / 2, y + h / 2 + 5, title, 14, tcol, kr(title), "middle", 600)


# ── Col 0: Type 1 (베어메탈) ───────────────────────────────────────────────
x0, w0 = COLS_X[0], COLS_W[0]
box_node(x0, Y_GUEST, w0, H_GUEST, "게스트 OS 커널", "별도 커널 · VMM 격리", INFO)
ax0 = x0 + 52
d.arrow([(ax0, Y_GUEST + H_GUEST + 2), (ax0, Y_KERN - 4)], SOFT, "soft", 1.4)
d.t(ax0 + 12, Y_USER + 26, "호스트 OS 없음", 13, MUTED, KR, "start", 600)
d.t(ax0 + 12, Y_USER + 46, "베어메탈 직접 제어", 13, MUTED, KR, "start")
box_node(x0, Y_KERN, w0, H_KERN, "하이퍼바이저", "Hyper-V · Xen · ESXi", WARN, sub_size=12)
d.arrow([(x0 + w0 / 2, Y_KERN + H_KERN + 2), (x0 + w0 / 2, Y_HW - 4)], SOFT, "soft", 1.3)
box_node(x0, Y_HW, w0, H_HW, "물리 하드웨어", "CPU · 메모리 · 장치")

# ── Col 1: Type 2 (호스티드) ───────────────────────────────────────────────
x1, w1 = COLS_X[1], COLS_W[1]
box_node(x1, Y_GUEST, w1, H_GUEST, "게스트 OS 커널", "호스트와 다른 커널", INFO)
d.arrow([(x1 + w1 / 2, Y_GUEST + H_GUEST + 2), (x1 + w1 / 2, Y_USER - 4)], SOFT, "soft", 1.3)
box_node(x1, Y_USER, w1, H_USER, "VMM 애플리케이션", "VirtualBox · Parallels · QEMU", WARN, sub_size=12)
d.arrow([(x1 + w1 / 2, Y_USER + H_USER + 2), (x1 + w1 / 2, Y_KERN - 4)], SOFT, "soft", 1.3)
d.t(x1 + w1 / 2 + 10, Y_BOUND - 10, "특권 드라이버", 13, MUTED, KR, "start")
box_node(x1, Y_KERN, w1, H_KERN, "호스트 OS 커널", "Windows · macOS · Linux", sub_size=12)
d.arrow([(x1 + w1 / 2, Y_KERN + H_KERN + 2), (x1 + w1 / 2, Y_HW - 4)], SOFT, "soft", 1.3)
box_node(x1, Y_HW, w1, H_HW, "물리 하드웨어", "CPU · 메모리 · 장치")

# ── Col 2: KVM + QEMU (직결 양방향 + 측면 협업) ────────────────────────────
x2, w2 = COLS_X[2], COLS_W[2]
box_node(x2, Y_GUEST, w2, H_GUEST, "게스트 OS 커널", "호스트 유저공간 중계 없이 CPU 직결", INFO)

# 좌측 경로: 게스트 CPU ↔ KVM 모듈 직접 양방향 연결 (VM Entry / VM Exit)
ax_k1, ax_k2 = x2 + 18, x2 + 30
d.arrow([(ax_k1, Y_GUEST + H_GUEST + 2), (ax_k1, Y_KERN - 4)], ACC, "acc", 1.4)
d.arrow([(ax_k2, Y_KERN - 2), (ax_k2, Y_GUEST + H_GUEST + 4)], ACC, "acc", 1.4)
d.t(ax_k2 + 10, Y_USER + 24, "CPU·메모리", 13, ACC, KR, "start", 600)
d.t(ax_k2 + 10, Y_USER + 44, "직접 가속", 13, MUTED, KR, "start")

# 우측 협업: 유저공간 QEMU (VMM 색상 통일 = WARN)
qx, qw = x2 + 128, w2 - 128  # x=732, w=172
box_node(qx, Y_USER, qw, H_USER, "QEMU (VMM)", "가상 장치 에뮬레이션", WARN)

# QEMU ↔ KVM 모듈 (/dev/kvm 협업)
ax_q = qx + qw / 2  # 818
d.arrow([(ax_q - 8, Y_USER + H_USER + 2), (ax_q - 8, Y_KERN - 4)], WARN, "warn", 1.3)
d.arrow([(ax_q + 8, Y_KERN - 2), (ax_q + 8, Y_USER + H_USER + 4)], WARN, "warn", 1.3)
d.t(ax_q + 16, Y_BOUND - 10, "/dev/kvm", 12, WARN, MONO, "start", 600)

# KVM 커널 모듈 (focal)
box_node(x2, Y_KERN, w2, H_KERN, "KVM 모듈 (호스트 Linux)", "CPU·메모리 가상화 (커널 안)", focal=True)
d.arrow([(x2 + w2 / 2, Y_KERN + H_KERN + 2), (x2 + w2 / 2, Y_HW - 4)], SOFT, "soft", 1.3)
box_node(x2, Y_HW, w2, H_HW, "물리 하드웨어", "CPU · 메모리 · 장치")

d.legend(580, [("게스트 커널", INFO), ("VMM (하이퍼바이저 · QEMU)", WARN), ("커널 안 KVM (경계)", ACC)])
d.save(str(ASSETS / "05-01.vmm-types.svg"))
print("ok 05-01 vmm-types")

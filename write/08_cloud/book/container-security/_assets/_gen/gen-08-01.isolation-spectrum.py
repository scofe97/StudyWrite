# 타입 스펙: type-architecture — 세 갈래가 시스템 콜을 보내는 길. 보안 장치는 호스트 커널로 곧장, gVisor 는 Sentry·Gofer 를 거쳐 제한된 호출만 호스트 커널로, VM 격리는 전용 게스트 커널이나 단일 이미지에서 하이퍼바이저로 간다. 아래 축이 호스트 커널 공유에서 비공유로 간다. focal 은 보안 장치 열이 끝내 공유하는 호스트 커널.
# 사실 출처: 노트 핵심 요약·§1~§6(세 갈래와 커널 공유 여부, Dirty COW 못 막음, gVisor 애플리케이션 커널·Gofer/Directfs·제한된 호스트 syscall, Kata/Firecracker 전용 게스트 커널 KVM, Unikernel 앱+OS 단일 이미지)
# Layout conventions: 열 3개(폭 296 · 간격 16 · x=32), 열 안 상자 폭 272(x+12), 행 stride 앱 y=164 · 장치 y=264 · 목표 y=400, 아래 축 y=532. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, INFO, KR, MONO, RULE

W, H = 984, 616
CW, GAP, X0 = 296, 16, 32
NW = CW - 24


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def node(d, x, y, w, h, title, subs, col=None, op="14", sw=1.2):
    fit(title, 13, w - 16)
    if col:
        d.tone(x, y, w, h, col, 6, op, sw)
    else:
        d.box(x, y, w, h)
    n = len(subs)
    tb = round(y + h / 2 - 10 * n + 5)
    d.t(x + w / 2, tb, title, 13, col or INK, kr(title), "middle", 600)
    for i, s in enumerate(subs):
        fit(s, 13, w - 16)
        d.t(x + w / 2, tb + 22 + 20 * i, s, 13, MUTED, kr(s), "middle")


d = D(W, H, "ARCHITECTURE · 08-01 INTRO",
      "격리 강화 수단은 시스템 콜이 호스트 커널에 닿는 길로 나뉩니다",
      "왼쪽에서 오른쪽으로 일반 컨테이너와 보안 장치, gVisor, VM 격리 세 열. 보안 장치는 시스템 콜이 호스트 커널로 곧장 가고, "
      "gVisor 는 애플리케이션 커널 Sentry 와 Gofer/Directfs 를 거쳐 제한된 호스트 syscall 만 호출하며, "
      "Kata·Firecracker 는 전용 게스트 커널(KVM), Unikernel 은 앱+OS 단일 이미지로 하이퍼바이저 경계에서 게스트 커널을 비공유한다. "
      "아래 축은 호스트 커널 공유에서 비공유로 이어진다.",
      lead="seccomp·AppArmor·SELinux 는 커널을 공유하고, VM 격리는 커널을 비공유하며, gVisor 가 그 사이에 놓입니다.")

COLS = [
    dict(head="seccomp · AppArmor · SELinux", tag="일반 컨테이너 + 보안 장치",
         app="컨테이너 안 앱",
         mid_lbl="직접 진입",
         dev=("프로파일 단속", ["syscall · capability", "파일 · 라벨 접근 제어"], None),
         tgt=("호스트 커널", ["컨테이너와 공유", "커널 버그(Dirty COW) 못 막음"], ACC)),
    dict(head="gVisor", tag="컨테이너와 VM 사이",
         app="컨테이너 안 앱",
         mid_lbl="제한 호출",
         dev=("Sentry + Gofer", ["애플리케이션 커널 재구현", "Gofer/Directfs 파일 분리"], INFO),
         tgt=("호스트 커널", ["제한된 호스트 호출만 통과", "Sentry 도 seccomp 격리"], None)),
    dict(head="Kata · Firecracker · Unikernel", tag="가상머신 격리",
         app="VM 안의 앱",
         mid_lbl="하드웨어 경계",
         dev=("전용 게스트 · 단일 OS", ["Kata/FC: 전용 게스트 커널(KVM)", "Unikernel: 앱+OS 단일 이미지"], None),
         tgt=("하이퍼바이저", ["게스트 커널 비공유", "호스트 커널 직접 노출 없음"], OK)),
]

ZY, ZH = 96, 396
AY, AH = 164, 48
DY, DH = 264, 84
TY, TH = 400, 76

# 열 구역(상자보다 먼저)
for i, c in enumerate(COLS):
    zx = X0 + i * (CW + GAP)
    d.o.append(f'<rect x="{zx}" y="{ZY}" width="{CW}" height="{ZH}" rx="8" fill="none" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="6 5"/>')

for i, c in enumerate(COLS):
    zx = X0 + i * (CW + GAP)
    bx, cx = zx + 12, zx + CW / 2
    fit(c["head"], 13, CW - 16)
    d.t(cx, 120, c["head"], 13, INK, kr(c["head"]), "middle", 600)
    d.t(cx, 140, c["tag"], 13, MUTED, KR, "middle")
    # 화살표(상자보다 먼저)
    d.arrow([(cx, AY + AH + 2), (cx, DY - 4)], MUTED, "ar", 1.4)
    d.t(cx + 12, AY + AH + 30, "syscall", 12, MUTED, MONO, "start")
    is_acc = c["tgt"][2] == ACC
    d.arrow([(cx, DY + DH + 2), (cx, TY - 4)], ACC if is_acc else MUTED, "acc" if is_acc else "ar", 1.8 if is_acc else 1.4)
    d.t(cx + 12, DY + DH + 30, c["mid_lbl"], 13, ACC if is_acc else MUTED, KR, "start")
    node(d, bx, AY, NW, AH, c["app"], [])
    t, s, col = c["dev"]
    node(d, bx, DY, NW, DH, t, s, col)
    t, s, col = c["tgt"]
    node(d, bx, TY, NW, TH, t, s, col, "1F" if col == ACC else "14", 1.6 if col == ACC else 1.2)

# 아래 축: 호스트 커널 공유 → 비공유
AXY = 532
d.arrow([(X0, AXY), (X0 + 3 * CW + 2 * GAP, AXY)], MUTED, "ar", 1.4)
d.t(X0, AXY - 14, "호스트 커널 공유", 13, ACC, KR, "start", 600)
d.t(X0 + 3 * CW + 2 * GAP, AXY - 14, "호스트 커널 비공유", 13, OK, KR, "end", 600)

d.legend(H - 44, [("공유하는 호스트 커널", ACC), ("애플리케이션 커널", INFO), ("게스트 커널 비공유", OK)])
d.save(str(ASSETS / "08-01.isolation-spectrum.svg"))
print("ok 08-01 isolation-spectrum")

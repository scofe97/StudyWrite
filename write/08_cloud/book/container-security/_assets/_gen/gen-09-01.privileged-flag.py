# 타입 스펙: type-nested — UID 0 · root 고리 안에 --privileged 의 전체 capability + /dev + /sys·cgroup 쓰기 + 기본 seccomp·MAC 해제, 그 안에 Docker 기본 14개가 들어 있어 UID는 그대로이고 권한 경계만 통째로 열림을 보인다. focal 은 --privileged 가 더하는 cap_sys_admin.
# 사실 출처: 노트 §3(root UID 0 동일 · Docker 기본 14개 · cap_sys_admin 기본 미포함 · /dev 장치 마운트 탈출 · /sys·cgroup 쓰기 허용 · 기본 seccomp 해제 · MAC AppArmor/SELinux 해제)
# Layout conventions: W=920, 고리 셋 L1 x=24 · L2 x=52 · L3 x=80(일관된 28px 들여쓰기), 고리 라벨은 안쪽 좌상단, 오른쪽은 focal cap_sys_admin + 추가 capability 칩 + 추가 개방 카드. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, BAD, WARN, INFO, PAPER2, KR, MONO

W, H = 920, 584


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px로 상향."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(44 + w_lab)


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "NESTED · 09-01 §3",
    "--privileged는 UID가 아니라 권한 경계를 통째로 엽니다",
    "UID 0 root는 기본 실행과 --privileged 모두 같다. 비특권 Docker 기본 capability 14개가 --privileged에서는 전체로 커지고, "
    "기본에 없던 cap_sys_admin과 호스트 /dev 장치 접근, /sys·cgroup 쓰기 허용, 기본 seccomp 및 MAC(AppArmor·SELinux) 해제가 한꺼번에 열린다.",
    lead="UID 0(root)은 그대로이고, --privileged는 cap_sys_admin·/dev·/sys·cgroup·seccomp·MAC 경계를 엽니다.",
)

# 고리 셋 (일관된 28px 수평 패딩)
d.box(24, 96, 872, 412, PAPER2, "rgba(191,192,192,0.30)", 1.0, 8)
d.t(44, 122, "UID 0 · root — 비특권 기본 실행과 --privileged 모두 동일", 13, MUTED, KR, "start", 600)

d.o.append(f'<rect x="52" y="140" width="816" height="344" rx="8" fill="{MUTED}0F" stroke="{MUTED}" stroke-width="1.1"/>')
d.t(72, 166, "--privileged · 전체 cap + /dev·/sys·cgroup + seccomp·MAC 해제", 13, INK, KR, "start", 600)

d.o.append(f'<rect x="80" y="184" width="340" height="276" rx="8" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(96, 210, "비특권 기본 · Docker 14개", 13, INFO, KR, "start", 600)

# L3: Docker 기본 14개 (2열 × 7행, 12px MONO)
LEFT = [
    "cap_chown", "cap_dac_override", "cap_fowner", "cap_setuid",
    "cap_net_bind_service", "cap_net_raw", "cap_sys_chroot",
]
RIGHT = [
    "cap_audit_write", "cap_fsetid", "cap_kill", "cap_mknod",
    "cap_setfcap", "cap_setgid", "cap_setpcap",
]
for k, (a, b) in enumerate(zip(LEFT, RIGHT)):
    y = 244 + k * 30
    fit(a, 12, 154)
    fit(b, 12, 150)
    d.t(96, y, a, 12, INK, MONO, "start")
    d.t(264, y, b, 12, INK, MONO, "start")

# L2 오른쪽: focal cap_sys_admin + 추가 capability 6개 + 장치·seccomp·MAC·/sys 개방
RX, RW = 444, 400
d.o.append(f'<rect x="{RX}" y="184" width="{RW}" height="72" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
d.t(RX + 16, 212, "cap_sys_admin", 14, ACC, MONO, "start", 600)
d.t(RX + RW - 16, 212, "기본 미포함", 12, ACC, KR, "end", 600)
d.t(RX + 16, 240, "namespace 조작 · /dev 마운트 탈출", 13, MUTED, KR, "start")

ADDED = [
    "cap_sys_module", "cap_sys_rawio", "cap_sys_ptrace",
    "cap_sys_boot", "cap_mac_admin", "그 밖의 전부",
]
CHIP_W, CHIP_H, GAP_X, GAP_Y = 124, 36, 14, 12
for k, name in enumerate(ADDED):
    x = RX + (k % 3) * (CHIP_W + GAP_X)
    y = 272 + (k // 3) * (CHIP_H + GAP_Y)
    fit(name, 12, CHIP_W - 12)
    if k == len(ADDED) - 1:
        d.o.append(f'<rect x="{x}" y="{y}" width="{CHIP_W}" height="{CHIP_H}" rx="6" fill="none" stroke="{BAD}" stroke-width="1.0" stroke-dasharray="5 4"/>')
        d.t(x + CHIP_W / 2, y + 22, name, 12, MUTED, KR, "middle")
    else:
        d.tone(x, y, CHIP_W, CHIP_H, BAD, 6, "14", 1.1)
        d.t(x + CHIP_W / 2, y + 22, name, 12, INK, MONO, "middle")

# 장치·seccomp·MAC·/sys·cgroup 추가 개방 카드 (h=84, L3 바닥 y=460과 정렬)
d.tone(RX, 376, RW, 84, WARN, 6, "14", 1.1)
d.t(RX + 16, 402, "capability 외 추가 개방", 13, WARN, KR, "start", 600)
line1 = "호스트 /dev 전체 · /sys·cgroup 쓰기 허용"
line2 = "기본 seccomp 해제 · MAC(AppArmor·SELinux) 해제"
fit(line1, 12, RW - 32)
fit(line2, 12, RW - 32)
d.t(RX + 16, 424, line1, 12, MUTED, KR, "start")
d.t(RX + 16, 444, line2, 12, MUTED, KR, "start")

d.legend(528, [("기본 14개", INFO), ("추가 capability", BAD), ("장치·seccomp·MAC", WARN), ("cap_sys_admin (핵심)", ACC)])
d.save(str(ASSETS / "09-01.privileged-flag.svg"))
print("ok 09-01 privileged-flag")

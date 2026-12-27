# 타입 스펙: type-architecture — 04-01 전체 개념 지도. §1~2 namespace 8종·UTS 양방향 격리, §3 PID namespace 1차(sh 밖 잔존·-ENOMEM)·2차(ps 노출)·/proc 접점, §4 chroot 탈출 대 pivot_root + umount2(MNT_DETACH)·열린 fd 별도 폐쇄, §5 세 장치 결합과 실제 runc(v1.2.4) 10단계 시스템 콜을 절별 독립 행으로 배치한다. focal 은 §5 runc 10단계 시스템 콜.
# 사실 출처: 노트 §1(Plan 9·Linux 2.4.19~5.6·namespace 8종·sudo lsns), §2(UTS·unshare --uts --mount --fork·커널 공유), §3(--pid 단독 sh 밖 잔존/PID 1 종료 -ENOMEM·--fork ps 노출·/proc/<pid>), §4(chroot cwd/fd 탈출·pivot_root·umount2 MNT_DETACH·열린 fd 별도 폐쇄), §5(PID·Mount·루트·/proc 결합·docker -v·runc v1.2.4 10단계 시스템 콜)
# Layout conventions: W=920, 절별 4행 독립 배치, 모든 좌표 4의 배수. 제목 14px·부제 13px·화살표 12px.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 600


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE · 04-01 OVERVIEW",
    "namespace 8종·루트 전환·/proc 마운트를 결합해 격리를 만듭니다",
    "04-01 전체 지도. §1~2 는 Plan 9 기원의 namespace 8종(Linux 2.4.19~5.6)과 sudo lsns 조회 권한, UTS 양방향 호스트명 격리와 단독 격리 한계다. "
    "§3 은 unshare --pid 에서 sh 가 밖에 남아 첫 whoami 종료 뒤 -ENOMEM 으로 실패하는 원인과 --fork 뒤 ps 호스트 노출의 원인인 /proc 접점이다. "
    "§4 는 경로 기준만 바꿔 cwd·fd 탈출이 남는 chroot 와 옛 루트 마운트를 분리해 .. 상승을 차단하는 pivot_root + umount2(MNT_DETACH) 대비이며 열린 fd 는 별도 폐쇄가 필요하다. "
    "§5 는 PID·Mount·루트·/proc 결합과 실제 런타임 runc v1.2.4 의 10단계 시스템 콜(cgroup → unshare·clone → MS_SLAVE → /proc → pivot_root('.', '.') → umount2 → cap·seccomp → fd 폐쇄 → execve)이다.",
    lead="절별 독립 흐름입니다. §1~2 기본 격리, §3 PID 실패 추적, §4 루트 전환 보안, §5 결합과 runc 단계로 이어집니다.",
)


def sec_badge(yc, label):
    d.chip(48, yc, label, MUTED, 11, 6)


def card(x, y, w, h, title, subs, c=None, focal=False):
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, 13, w - 16)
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
    d.t(x + w / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
    for n, s in enumerate(subs):
        d.t(x + w / 2, y + 52 + n * 20, s, 13, MUTED, kr(s), "middle")


def row3_arrows(y, h, labels):
    yc = y + h / 2
    for j, lab in enumerate(labels):
        x1, x2 = X3[j] + W3, X3[j + 1]
        d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3)
        d.t((x1 + x2) / 2, yc - 12, lab, 12, MUTED, kr(lab), "middle", 600)


X3 = [92, 374, 656]
W3 = 236

# ── Row 1: §1~2 namespace 8종과 UTS 격리 ───────────────────────────────────
R1_Y, R1_H = 100, 84
sec_badge(R1_Y + R1_H / 2, "§1~2")
row3_arrows(R1_Y, R1_H, ("분리", "전제"))
card(X3[0], R1_Y, W3, R1_H, "namespace 8종", ["Plan 9 · Linux 2.4.19~5.6", "sudo lsns 전체 조회"])
card(X3[1], R1_Y, W3, R1_H, "UTS namespace", ["unshare --uts", "호스트명 양방향 격리"], OK)
card(X3[2], R1_Y, W3, R1_H, "단독 격리 한계", ["호스트 커널 공유", "자원별 조합 필요"])

d.line(12, 196, W - 24, 196, RULE, 0.8, "4 4")

# ── Row 2: §3 PID namespace 실패 추적과 /proc ──────────────────────────────
R2_Y, R2_H = 208, 84
sec_badge(R2_Y + R2_H / 2, "§3")
row3_arrows(R2_Y, R2_H, ("보완", "원인"))
card(X3[0], R2_Y, W3, R2_H, "1차: --pid 단독", ["sh 밖 잔존 · PID 1 종료", "-ENOMEM (Cannot fork)"], BAD)
card(X3[1], R2_Y, W3, R2_H, "2차: + --fork", ["sh = PID 1 유지", "ps 호스트 노출"], WARN)
card(X3[2], R2_Y, W3, R2_H, "접점: /proc", ["ps → /proc/<pid>", "별도 /proc 필요"])

d.line(12, 304, W - 24, 304, RULE, 0.8, "4 4")

# ── Row 3: §4 chroot 탈출 대 pivot_root + umount2 ──────────────────────────
R3_Y, R3_H = 316, 84
sec_badge(R3_Y + R3_H / 2, "§4")
row3_arrows(R3_Y, R3_H, ("대체", "분리"))
card(X3[0], R3_Y, W3, R3_H, "chroot (기준만)", ["cwd · fd 미변경", "중첩·fchdir 탈출"], WARN)
card(X3[1], R3_Y, W3, R3_H, "pivot_root", ["/ · cwd 새 루트 이동", "CAP_SYS_ADMIN"], OK)
card(X3[2], R3_Y, W3, R3_H, "umount2(MNT_DETACH)", ["옛 루트 분리 · .. 차단", "열린 fd 별도 폐쇄"], OK)

d.line(12, 412, W - 24, 412, RULE, 0.8, "4 4")

# ── Row 4: §5 세 장치 결합과 runc 10단계 ───────────────────────────────────
R4_Y, R4_H = 424, 96
sec_badge(R4_Y + R4_H / 2, "§5")
d.arrow([(462, R4_Y + R4_H / 2), (520, R4_Y + R4_H / 2)], SOFT, "soft", 1.3)
d.t(491, R4_Y + R4_H / 2 - 12, "런타임", 12, MUTED, KR, "middle", 600)
card(
    92, R4_Y, 368, R4_H,
    "PID · Mount · 루트 결합",
    ["unshare + 루트 + mount -t proc", "호스트 차단 · docker -v 원리"],
    OK,
)
card(
    524, R4_Y, 368, R4_H,
    "runc 10단계 (v1.2.4)",
    ["unshare·clone → MS_SLAVE → … → /proc", 'pivot_root(".",".") → umount2 → … → execve'],
    focal=True,
)

d.legend(552, [("실패 (-ENOMEM)", BAD), ("누수·탈출 위험", WARN), ("격리·차단 성공", OK), ("runc 결합 (핵심)", ACC)])
d.save(str(ASSETS / "04-01.chapter-overview.svg"))
print("ok 04-01 chapter-overview")

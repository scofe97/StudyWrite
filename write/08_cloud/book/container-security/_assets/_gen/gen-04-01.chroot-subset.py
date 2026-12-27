# 타입 스펙: type-architecture-delta — 좌측 chroot(경로 기준점만 변경·옛 루트 마운트와 cwd·열린 fd 잔존·중첩 chroot와 fchdir 탈출 성공)에서 우측 pivot_root + umount2(MNT_DETACH)(새 mount namespace 루트·cwd 동시 이동·옛 루트를 /old_root로 옮긴 뒤 분리·중첩 chroot 차단 ENOENT·열린 fd는 별도 폐쇄 필요)로의 보안 구조 차이를 중앙 변화 원장(Δ)과 함께 3패널로 동기화 대조한다. focal 은 중앙 변화 원장의 옛 루트 마운트 분리(REMOVED · umount2 MNT_DETACH). (dd-overflow-check 준수를 위해 SVG transform 대신 전역 좌표 직접 산출)
# 사실 출처: 노트 §4(chroot(2) 경로 기준점만 변경·cwd 미변경·열린 fd 미폐쇄·CAP_SYS_CHROOT, Debian 실측 중첩 chroot("/sub")+.. 및 fchdir(old_fd) → HOST_SECRET, pivot_root(2) 루트·cwd 동시 이동 + 옛 루트 /old_root 이동 + umount2(MNT_DETACH) + rmdir /old_root → ENOENT, 열린 fd는 MNT_DETACH 뒤에도 잔존해 O_CLOEXEC·runc UnsafeCloseFrom 별도 폐쇄 필요, CAP_SYS_ADMIN·MS_PRIVATE)
# Layout conventions: 3패널(좌 316 · 중 216 · 우 316 · 간격 16), 좌우 4개 수직 대역 동일 Y 정렬(화살표 길이 22px 통일). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 648
LX, PW = 20, 316
MX, MW = 352, 216
RX = 584


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE DELTA · 04-01 §4",
    "chroot 는 옛 루트를 남기고, pivot_root 는 마운트를 분리합니다",
    "chroot 와 pivot_root + umount2(MNT_DETACH) 의 3패널 구조 대비. "
    "좌측 chroot 는 경로 기준점만 /opt/chroot-lab/jail 로 바꾸고 옛 루트 마운트·cwd·열린 old_fd 를 그대로 남겨, "
    "CAP_SYS_CHROOT 보유 시 중첩 chroot('/sub') 후 .. 상승이나 fchdir(old_fd) 로 호스트의 host-secret.txt(HOST_SECRET) 탈출이 성공한다. "
    "우측 pivot_root + umount2(MNT_DETACH) 는 새 mount namespace 에서 / 와 cwd 를 newroot/ 로 옮기고 옛 루트를 /old_root 로 이동해 분리·삭제하므로 중첩 chroot .. 상승은 ENOENT 로 차단된다. "
    "단 미리 연 fd 는 MNT_DETACH 뒤에도 남으므로 O_CLOEXEC·runc UnsafeCloseFrom 등 별도 폐쇄가 필요하다.",
    lead="Debian·VM 실측 대비: chroot 는 2경로 탈출, pivot_root + umount2 는 .. 차단(열린 fd 는 별도 폐쇄 필요).",
)

# ── 상단 3패널 헤더 ────────────────────────────────────────────────────────
HEADERS = [
    (LX, PW, "chroot (경로 기준만)", WARN),
    (MX, MW, "구조 변화 (Δ)", INK),
    (RX, PW, "pivot_root + umount2", OK),
]
for px, pw, title, col in HEADERS:
    d.box(px, 96, pw, 40, PAPER2)
    fit(title, 14, pw - 16)
    d.t(px + pw / 2, 121, title, 14, col, kr(title), "middle", 600)

# 3패널 본체 외곽
for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, 144, pw, 436, "#ffffff04", RULE, 1.0, 8)

# ── 좌·우 동기화 4개 Y 대역 ───────────────────────────────────────────────
Y1, H1 = 156, 84   # Tier 1: 프로세스 진입
Y2, H2 = 268, 88   # Tier 2: 옛 루트 마운트 상태
Y3, H3 = 384, 88   # Tier 3: 탈출 시도 결과
Y4, H4 = 500, 68   # Tier 4: 격리 판정
FULL_W = 292


def draw_panel_arrows(px, specs):
    cx = px + PW / 2
    gaps = [(Y1 + H1, Y2), (Y2 + H2, Y3), (Y3 + H3, Y4)]
    for (ya, yb), (code, col, mk) in zip(gaps, specs):
        d.arrow([(cx, ya + 2), (cx, yb - 4)], col, mk, 1.4)
        d.t(cx + 12, (ya + yb) / 2 + 4, code, 12, col, MONO, "start", 600)


# ── 좌측 패널: chroot ──────────────────────────────────────────────────────
draw_panel_arrows(LX, [("A1", WARN, "warn"), ("A2", BAD, "bad"), ("A3", BAD, "bad")])

# Tier 1
d.tone(LX + 12, Y1, FULL_W, H1, WARN, 6, "14", 1.1)
fit("프로세스 (CAP_SYS_CHROOT)", 14, FULL_W - 16)
fit("/ → /opt/chroot-lab/jail", 12, FULL_W - 16)
d.t(LX + PW / 2, Y1 + 32, "프로세스 (CAP_SYS_CHROOT)", 14, WARN, KR, "middle", 600)
d.t(LX + PW / 2, Y1 + 58, "/ → /opt/chroot-lab/jail", 12, MUTED, MONO, "middle")

# Tier 2 (옛 루트 마운트 잔존 — 점선 경고)
d.o.append(
    f'<rect x="{LX + 12}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" '
    f'fill="{WARN}14" stroke="{WARN}" stroke-width="1.2" stroke-dasharray="5 4"/>'
)
fit("옛 루트 마운트 잔존", 14, FULL_W - 16)
fit("cwd /sub 밖 잔존", 13, FULL_W - 16)
fit("옛 / · old_fd 미폐쇄", 13, FULL_W - 16)
d.t(LX + PW / 2, Y2 + 26, "옛 루트 마운트 잔존", 14, WARN, KR, "middle", 600)
d.t(LX + PW / 2, Y2 + 50, "cwd /sub 밖 잔존", 13, MUTED, KR, "middle")
d.t(LX + PW / 2, Y2 + 72, "옛 / · old_fd 미폐쇄", 13, MUTED, KR, "middle")

# Tier 3 (탈출 성공)
d.tone(LX + 12, Y3, FULL_W, H3, BAD, 6, "14", 1.2)
fit("1) 중첩 chroot + .. → 호스트 /", 13, FULL_W - 16)
fit("2) fchdir(fd) → HOST_SECRET", 12, FULL_W - 16)
d.t(LX + PW / 2, Y3 + 26, "탈출 성공 (2경로)", 14, BAD, KR, "middle", 600)
d.t(LX + PW / 2, Y3 + 50, "1) 중첩 chroot + .. → 호스트 /", 13, MUTED, KR, "middle")
d.t(LX + PW / 2, Y3 + 72, "2) fchdir(fd) → HOST_SECRET", 12, BAD, MONO, "middle", 600)

# Tier 4 (판정)
d.box(LX + 12, Y4, FULL_W, H4, f"{BAD}0C", BAD, 1.0, 6)
fit("CAP_SYS_CHROOT 시 우회", 13, FULL_W - 16)
d.t(LX + PW / 2, Y4 + 28, "보안 샌드박스 불가", 13, BAD, KR, "middle", 600)
d.t(LX + PW / 2, Y4 + 50, "CAP_SYS_CHROOT 시 우회", 13, MUTED, KR, "middle")

# ── 우측 패널: pivot_root + umount2 ───────────────────────────────────────
draw_panel_arrows(RX, [("B1", OK, "ok"), ("B2", OK, "ok"), ("B3", OK, "ok")])

# Tier 1
d.tone(RX + 12, Y1, FULL_W, H1, OK, 6, "14", 1.1)
fit("pivot_root (새 mount NS)", 14, FULL_W - 16)
fit("/ · cwd → newroot/ 이동", 13, FULL_W - 16)
fit("옛 루트 → /old_root", 13, FULL_W - 16)
d.t(RX + PW / 2, Y1 + 26, "pivot_root (새 mount NS)", 14, OK, KR, "middle", 600)
d.t(RX + PW / 2, Y1 + 50, "/ · cwd → newroot/ 이동", 13, MUTED, KR, "middle")
d.t(RX + PW / 2, Y1 + 70, "옛 루트 → /old_root", 13, MUTED, KR, "middle")

# Tier 2 (옛 루트 분리 — 점선 제거 표시)
d.o.append(
    f'<rect x="{RX + 12}" y="{Y2}" width="{FULL_W}" height="{H2}" rx="6" '
    f'fill="{OK}14" stroke="{OK}" stroke-width="1.2" stroke-dasharray="5 4"/>'
)
fit("− /old_root 마운트 분리", 14, FULL_W - 16)
fit("umount2(MNT_DETACH)", 13, FULL_W - 16)
fit("rmdir /old_root 삭제", 13, FULL_W - 16)
d.t(RX + PW / 2, Y2 + 26, "− /old_root 마운트 분리", 14, OK, KR, "middle", 600)
d.t(RX + PW / 2, Y2 + 50, "umount2(MNT_DETACH)", 13, MUTED, MONO, "middle")
d.t(RX + PW / 2, Y2 + 72, "rmdir /old_root 삭제", 13, MUTED, KR, "middle")

# Tier 3 (차단 + fd 별도 폐쇄 명시)
d.tone(RX + 12, Y3, FULL_W, H3, OK, 6, "14", 1.2)
fit("경로 차단 · fd 별도 폐쇄", 14, FULL_W - 16)
fit("1) 중첩 chroot + .. → ENOENT", 13, FULL_W - 16)
fit("2) 열린 fd 별도 폐쇄", 13, FULL_W - 16)
d.t(RX + PW / 2, Y3 + 26, "경로 차단 · fd 별도 폐쇄", 14, OK, KR, "middle", 600)
d.t(RX + PW / 2, Y3 + 50, "1) 중첩 chroot + .. → ENOENT", 13, OK, KR, "middle")
d.t(RX + PW / 2, Y3 + 72, "2) 열린 fd 별도 폐쇄", 13, WARN, KR, "middle", 600)

# Tier 4 (판정)
d.box(RX + 12, Y4, FULL_W, H4, f"{OK}0C", OK, 1.0, 6)
fit("runc 표준 (경로+fd)", 13, FULL_W - 16)
fit("O_CLOEXEC · UnsafeCloseFrom", 12, FULL_W - 16)
d.t(RX + PW / 2, Y4 + 28, "runc 표준 (경로+fd)", 13, OK, KR, "middle", 600)
d.t(RX + PW / 2, Y4 + 50, "O_CLOEXEC · UnsafeCloseFrom", 12, MUTED, MONO, "middle")

# ── 중앙 패널: 변화 원장 (Delta Ledger) ───────────────────────────────────
CX0, CW = MX + 12, MW - 24  # x=364, w=192
CMID = CX0 + CW / 2         # 460

# 원장 1: CHANGED 루트 전환
d.box(CX0, Y1, CW, H1, PAPER2)
fit("CHANGED · 전환", 13, CW - 12)
fit("경로 기준 → 마운트 교체", 13, CW - 12)
d.t(CMID, Y1 + 32, "CHANGED · 전환", 13, INK, KR, "middle", 600)
d.t(CMID, Y1 + 58, "경로 기준 → 마운트 교체", 13, MUTED, KR, "middle")

# 원장 2: REMOVED 옛 루트 (focal)
d.o.append(
    f'<rect x="{CX0}" y="{Y2}" width="{CW}" height="{H2}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
fit("REMOVED · 옛 루트", 13, CW - 12)
fit("umount2(MNT_DETACH)", 12, CW - 12)
fit("호스트 트리 분리", 13, CW - 12)
d.t(CMID, Y2 + 26, "REMOVED · 옛 루트", 13, ACC, KR, "middle", 600)
d.t(CMID, Y2 + 50, "umount2(MNT_DETACH)", 12, INK, MONO, "middle", 600)
d.t(CMID, Y2 + 72, "호스트 트리 분리", 13, MUTED, KR, "middle")

# 원장 3: CHANGED cwd · ..
d.tone(CX0, Y3, CW, H3, OK, 6, "14", 1.1)
fit("CHANGED · cwd · ..", 13, CW - 12)
fit(".. 상승 새 / 정지", 13, CW - 12)
fit("열린 fd 별도 폐쇄", 13, CW - 12)
d.t(CMID, Y3 + 26, "CHANGED · cwd · ..", 13, OK, KR, "middle", 600)
d.t(CMID, Y3 + 50, ".. 상승 새 / 정지", 13, INK, KR, "middle")
d.t(CMID, Y3 + 72, "열린 fd 별도 폐쇄", 13, WARN, KR, "middle")

# 원장 4: 전제 · 권한
d.box(CX0, Y4, CW, H4, PAPER2)
fit("전제 · 추가 방어", 13, CW - 12)
fit("MS_PRIVATE · CAP_SYS_ADMIN", 11, CW - 12)
d.t(CMID, Y4 + 28, "전제 · 추가 방어", 13, INK, KR, "middle", 600)
d.t(CMID, Y4 + 50, "MS_PRIVATE · CAP_SYS_ADMIN", 11, MUTED, MONO, "middle")

d.legend(604, [("chroot 잔존·주의", WARN), ("탈출 성공", BAD), ("핵심 변화 (Δ 분리)", ACC), ("pivot_root 차단", OK)])
d.save(str(ASSETS / "04-01.chroot-subset.svg"))
print("ok 04-01 chroot-subset")

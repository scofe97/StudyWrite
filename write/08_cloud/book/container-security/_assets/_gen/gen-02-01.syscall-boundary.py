# 타입 스펙: type-layers — 위에서 아래로 L3 유저 공간 · L2 시스템 콜 인터페이스 · L1 커널 공간(focal). 컨테이너 A·B 와 호스트 프로세스의 구체 요청(open, socket SOCK_RAW, read)이 인터페이스를 지나 단일 커널의 권한 검사로 모인다.
# 사실 출처: 노트 §1(유저 공간·커널 공간 권한 수준, x86 Ring 3/0, 300여 종 시스템 콜, glibc·Go syscall, open·socket·read·write·execve·chown·clone, SOCK_RAW, 한 호스트 모든 컨테이너가 동일 커널 공유, EUID·DAC·CapEff 검사, EACCES·EPERM)
# Layout conventions: W=920, OX=28 OW=864. L3 y=96 h=144(내부 앱 상자 3개 w=264 h=80), L2 y=296 h=80, L1 y=436 h=88. 화살표 1a~1c(56px)·2(56px) 균등. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, ACC, INFO, KR, MONO

W, H = 920, 588


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


lead_text = "유저 공간 앱은 파일 열기·소켓 생성도 커널에 요청하며, 한 호스트의 모든 컨테이너는 같은 커널을 공유합니다."
fit(lead_text, 12, W - 24)

d = D(
    W, H, "LAYERS · 02-01 §1",
    "모든 컨테이너와 호스트 프로세스가 시스템 콜로 하나의 커널에 닿습니다",
    "위에서 아래로 L3 유저 공간(x86 기준 Ring 3), L2 시스템 콜 인터페이스, L1 커널 공간(x86 기준 Ring 0) 계층도. "
    "컨테이너 A의 open('/etc/shadow')(1a), 컨테이너 B의 socket(AF_INET, SOCK_RAW)(1b), 호스트 프로세스의 read()·execve()(1c) 요청이 "
    "300여 종의 시스템 콜 인터페이스를 거쳐 단일 호스트 커널로 모이고(2), 커널이 유효 ID(EUID)·파일 권한(DAC)·특권 조각(CapEff)을 검사해 "
    "수행하거나 EACCES(접근 거부)·EPERM(권한 부족)으로 거부한다(3).",
    lead=lead_text,
)

OX, OW = 28, 864


def layer_badge(x, y, label, c):
    d.o.append(f'<rect x="{x}" y="{y}" width="36" height="22" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.0"/>')
    d.t(x + 18, y + 15, label, 12, c, MONO, "middle", 600)


# ── L3: 유저 공간 ──────────────────────────────────────────────────────────
L3_Y, L3_H = 96, 144
d.o.append(f'<rect x="{OX}" y="{L3_Y}" width="{OW}" height="{L3_H}" rx="6" fill="{MUTED}12" stroke="{MUTED}" stroke-width="1.0"/>')
layer_badge(OX + 16, L3_Y + 12, "L3", MUTED)
d.t(OX + 64, L3_Y + 28, "유저 공간 — 낮은 권한 (x86 기준 Ring 3)", 14, INK, KR, "start", 600)

AW, AH, AY = 264, 80, 144
AXS = [44, 328, 612]
APPS = [
    ("컨테이너 A 앱", 'open("/etc/shadow")', "glibc · Go syscall 경유", "1a open"),
    ("컨테이너 B 앱", "socket(AF_INET, SOCK_RAW)", "IPv4 raw 소켓 요청", "1b socket"),
    ("호스트 프로세스", "read · execve · clone", "동일 경로로 커널 호출", "1c read"),
]

# 화살표 1a~1c: 앱 → L2 인터페이스 (상자보다 먼저 그려 z-order 뒤로)
L2_Y, L2_H = 296, 80
for x, (_, _, _, tag) in zip(AXS, APPS):
    cx = x + AW / 2
    d.arrow([(cx, AY + AH + 2), (cx, L2_Y - 4)], INFO, "info", 1.4)
    d.t(cx + 10, L2_Y - 22, tag, 12, INFO, MONO, "start", 600)

for x, (t1, req, t2, _) in zip(AXS, APPS):
    fit(t1, 14, AW - 16)
    fit(req, 12, AW - 16)
    fit(t2, 13, AW - 16)
    d.box(x, AY, AW, AH)
    d.t(x + AW / 2, AY + 24, t1, 14, INK, KR, "middle", 600)
    d.t(x + AW / 2, AY + 46, req, 12, INFO, MONO, "middle", 600)
    d.t(x + AW / 2, AY + 68, t2, 13, MUTED, kr(t2), "middle")

# ── L2: 시스템 콜 인터페이스 ──────────────────────────────────────────────
d.tone(OX, L2_Y, OW, L2_H, INFO, 6, "14", 1.1)
layer_badge(OX + 16, L2_Y + 12, "L2", INFO)
d.t(OX + 64, L2_Y + 28, "시스템 콜 인터페이스", 15, INK, KR, "start", 600)
d.t(OX + 64, L2_Y + 56, "300여 종 · 커널 버전마다 상이 · seccomp 필터 지점", 13, MUTED, kr("300여 종 · 커널 버전마다 상이 · seccomp 필터 지점"), "start")
d.t(OX + OW - 16, L2_Y + 34, "open · socket · read · write · execve · chown · clone", 12, INFO, MONO, "end", 600)
d.t(OX + OW - 16, L2_Y + 56, "glibc · Go syscall 래퍼가 호출 전달", 13, MUTED, kr("glibc · Go syscall 래퍼가 호출 전달"), "end")

# 화살표 2: L2 → L1 커널
L1_Y, L1_H = 436, 88
MID_X = OX + OW / 2  # 460
d.arrow([(MID_X, L2_Y + L2_H + 2), (MID_X, L1_Y - 4)], ACC, "acc", 1.8)
lbl_l = "2 단일 커널로 요청 집중"
lbl_r = "유효 ID(EUID) · 파일(DAC) · 조각(CapEff) 검사"
fit(lbl_l, 13, 410)
fit(lbl_r, 12, 410)
d.t(MID_X - 12, L2_Y + L2_H + 34, lbl_l, 13, ACC, kr(lbl_l), "end", 600)
d.t(MID_X + 12, L2_Y + L2_H + 34, lbl_r, 12, ACC, kr(lbl_r), "start", 600)

# ── L1: 커널 공간 (focal) ─────────────────────────────────────────────────
d.o.append(f'<rect x="{OX}" y="{L1_Y}" width="{OW}" height="{L1_H}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
layer_badge(OX + 16, L1_Y + 12, "L1", ACC)
d.t(OX + 64, L1_Y + 28, "커널 공간 — 높은 권한 (x86 기준 Ring 0)", 15, ACC, KR, "start", 600)
l1_sub = "3 허용 시 수행 · 거부 시 EACCES(접근) · EPERM(권한)"
fit(l1_sub, 12, 540)
d.t(OX + 64, L1_Y + 58, l1_sub, 12, INK, kr(l1_sub), "start")
d.t(OX + OW - 16, L1_Y + 34, "커널은 하나뿐", 14, INK, KR, "end", 600)
d.t(OX + OW - 16, L1_Y + 58, "호스트의 모든 컨테이너가 공유", 13, MUTED, KR, "end")

d.legend(544, [("시스템 콜 · 요청 값", INFO), ("공유 호스트 커널 (핵심)", ACC)])
d.o = [s.replace('font-size="11"', 'font-size="12"') for s in d.o]
d.save(str(ASSETS / "02-01.syscall-boundary.svg"))
print("ok 02-01 syscall-boundary")

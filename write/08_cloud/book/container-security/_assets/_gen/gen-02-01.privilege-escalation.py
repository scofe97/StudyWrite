# 타입 스펙: type-swimlane — 가로 레인 셋(전통적 머신 · 기본 root 컨테이너 · 비root 컨테이너) × 단계 넷(1 침투 · 2 권한 상승 · 3 탈출·차단 · 4 최종 권한). 3레인에서 cap drop ALL(기동 시 제거)과 no-new-privileges(execve 승격 차단)를 함께 보여 차단 통과 뒤에만 초록(OK) 화살표로 전환한다. focal 은 2레인의 건너뛴 권한 상승 칸.
# 사실 출처: 노트 §5(전통 머신 비특권 침투→root 앱 취약점→euid=0, 기본 root 컨테이너 이미 UID 0→2단계 건너뜀→탈출 즉시 호스트 root, 비root 컨테이너 setuid·과다 cap 잔존 경로 vs cap drop ALL(기동 시 기본 capability 제거) + no-new-privileges(execve 승격 차단)으로 비특권·CapBnd=0 유지)
# Layout conventions: W=920 H=560. 레인 라벨 x=16 w=124, 4열 x=152·344·536·728 w=168(간격 24, 화살표 18px). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 560
LX, LW = 16, 124
CX = [152, 344, 536, 728]
CW, CH = 168, 64


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


lead_text = "기본 root의 짧은 경로와, 비root에서 cap drop ALL·no-new-privileges(NNP)가 막는 지점을 대조합니다."
fit(lead_text, 12, W - 24)

d = D(
    W, H, "SWIMLANE · 02-01 §5",
    "기본 root는 상승을 건너뛰고, 비root는 cap drop ALL·NNP로 막습니다",
    "가로 3레인 × 4단계 스윔레인. 1레인 전통적 머신은 비특권 침투 뒤 root 앱 취약점으로 상승해야 euid=0을 얻는다. "
    "2레인 기본 root 컨테이너는 이미 UID 0이어서 권한 상승 단계를 건너뛰고 탈출하면 곧바로 호스트 root다. "
    "3레인 비root 컨테이너는 미차단 시 setuid·과다 capability 경로가 남지만, cap drop ALL(기동 시 제거)과 no-new-privileges(execve 승격 차단)를 함께 적용하면 3단계에서 차단되어 euid=1000·CapBnd=0을 유지한다.",
    lead=lead_text,
)

# ── 상단 4단계 머리 행 ────────────────────────────────────────────────────
for j, (num, name) in enumerate((("1", "침투"), ("2", "권한 상승"), ("3", "탈출 · 차단"), ("4", "최종 권한"))):
    d.box(CX[j], 96, CW, 36, "#161B22")
    d.t(CX[j] + 12, 119, num, 12, MUTED, MONO, "start", 600)
    d.t(CX[j] + CW / 2 + 8, 119, name, 14, INK, KR, "middle", 600)

# ── 왼쪽 3레인 라벨 ───────────────────────────────────────────────────────
LANES = [
    (144, 76, "전통적 머신", "비특권 기본"),
    (232, 76, "컨테이너", "기본이 UID 0"),
    (320, 172, "비root 컨테이너", "잔존 vs 차단"),
]
for y, h, name, sub in LANES:
    fit(name, 13, LW - 16)
    fit(sub, 12, LW - 16)
    d.box(LX, y, LW, h)
    d.t(LX + 12, y + h / 2 - 2, name, 13, INK, KR, "start", 600)
    d.t(LX + 12, y + h / 2 + 20, sub, 12, MUTED, kr(sub), "start")


def cell(j, y, title, sub=None, c=None, dashed=False, focal=False, h=CH):
    x = CX[j]
    fit(title, 13, CW - 12)
    if sub:
        fit(sub, 12, CW - 12)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6" stroke-dasharray="6 5"/>'
        )
        tcol = ACC
    elif dashed:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{CW}" height="{h}" rx="6" '
            f'fill="{SOFT}12" stroke="{SOFT}" stroke-width="1.0" stroke-dasharray="6 5"/>'
        )
        tcol = MUTED
    elif c:
        d.tone(x, y, CW, h, c, 6, "14", 1.1)
        tcol = c
    else:
        d.box(x, y, CW, h)
        tcol = INK
    if sub:
        d.t(x + CW / 2, y + h / 2 - 4, title, 13, tcol, kr(title), "middle", 600)
        d.t(x + CW / 2, y + h / 2 + 18, sub, 12, MUTED, kr(sub), "middle")
    else:
        d.t(x + CW / 2, y + h / 2 + 5, title, 13, tcol, kr(title), "middle", 600)


def harrow(j, y, c=SOFT, mk="soft", dash=None):
    d.arrow([(CX[j] + CW + 2, y), (CX[j + 1] - 4, y)], c, mk, 1.3, dash)


# ── 레인 1: 전통적 머신 ──────────────────────────────────────────────────
y1 = 150
cell(0, y1, "비특권 사용자", "UID 1000 침투")
cell(1, y1, "root 앱 취약점", "별도 상승 필요")
cell(2, y1, "해당 없음", None, dashed=True)
cell(3, y1, "호스트 root", "euid=0 획득", BAD)
for j in range(3):
    harrow(j, y1 + CH / 2, dash="4 4" if j >= 1 else None)

# ── 레인 2: 컨테이너 (기본 UID 0) ────────────────────────────────────────
y2 = 238
cell(0, y2, "컨테이너 내부", "이미 UID 0 실행")
cell(1, y2, "건너뜀 (핵심)", "이미 root 상태", focal=True)
cell(2, y2, "컨테이너 탈출", "경계 우회만 필요")
cell(3, y2, "호스트 root", "추가 상승 불필요", BAD)
for j in range(3):
    harrow(j, y2 + CH / 2)

# ── 레인 3: 비root 컨테이너 (4열 균형 완결) ──────────────────────────────
ya, yb = 330, 418
ym = 374
cell(0, ym, "비root 실행", "UID 1000 침투")

# Col 0 → Col 1 분기 버스 (두 분기 모두 상승/악용 시도이므로 차단 전까지는 초록 미사용)
BUS = CX[0] + CW + 8  # 328
d.line(CX[0] + CW + 2, ym + CH / 2, BUS, ym + CH / 2, SOFT, 1.3)
d.line(BUS, ya + CH / 2, BUS, yb + CH / 2, SOFT, 1.3)
d.arrow([(BUS, ya + CH / 2), (CX[1] - 4, ya + CH / 2)], WARN, "warn", 1.3)
d.arrow([(BUS, yb + CH / 2), (CX[1] - 4, yb + CH / 2)], WARN, "warn", 1.3)

# 상단 행: 미차단 잔존 경로
cell(1, ya, "setuid · 과다 cap", "상승 여지 잔존", WARN)
cell(2, ya, "컨테이너 탈출", "상승 권한 유지", WARN)
cell(3, ya, "확장 권한 노출", "호스트 위험 잔존", BAD)
harrow(1, ya + CH / 2, WARN, "warn")
harrow(2, ya + CH / 2, BAD, "bad")

# 하단 행: cap drop ALL + no-new-privileges 차단 경로 (차단 통과 뒤에만 OK 초록 화살표)
cell(1, yb, "승격 · cap 시도", "setuid · cap 악용", WARN)
cell(2, yb, "cap drop ALL · NNP", "기동 제거 · 승격 차단", OK)
cell(3, yb, "비특권 · cap 0", "euid=1000 · CapBnd=0", OK)
harrow(1, yb + CH / 2, SOFT, "soft")
harrow(2, yb + CH / 2, OK, "ok")

d.legend(516, [("건너뛴 단계 (핵심)", ACC), ("root · 확장 권한", BAD), ("상승 시도 · 잔존", WARN), ("차단 · 안전 유지", OK)])
d.o = [s.replace('font-size="11"', 'font-size="12"') for s in d.o]
d.save(str(ASSETS / "02-01.privilege-escalation.svg"))
print("ok 02-01 privilege-escalation")

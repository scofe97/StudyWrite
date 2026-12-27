# 타입 스펙: type-flowchart — Paired policy-evaluation traces. 게스트 커널(Ring 1)이 실행한 명령이 CPU 트랩 판정에서 정상 경로(트랙 A: 특권 명령 → 트랩 발생 → VMM Ring 0 에뮬레이션 → 안전 복귀)와 x86 난점 경로(트랙 B: 비특권 민감 명령 POPF·SGDT → 트랩 없음·무음 통과 → VMM 미개입 → 상태 어긋남·세 해법 필요)로 갈라지는 대조 흐름도. focal 은 트랙 B 의 첫 분화 지점(트랩 없음).
# 사실 출처: 노트 §4(트랩앤에뮬레이트 왕복, 초기 x86 IA-32 비특권 민감 명령 17개, POPF 조용히 무시, SGDT 호스트 주소 노출, 세 기법 동적 바이너리 변환·반가상화·VT-x/AMD-V)
# Layout conventions: 4열 정렬(폭 188 · 간격 32 · 화살표 길이 26 동일). 시작·종료 타원(rx=20), 판정 마름모(w=188 h=96), 처리 상자(rx=6). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 576
TX, TW = 20, 880
CX = [36, 256, 476, 696]
BW = 188
GAP = 32
NH = 96


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "FLOWCHART · 05-01 §4",
    "특권 명령은 트랩으로 가로채지만, 비특권 민감 명령은 트랩 없이 통과합니다",
    "트랩앤에뮬레이트 정상 경로와 x86 난점 경로의 상하 대조 흐름도. "
    "위 트랙 A 는 게스트 커널(Ring 1)이 특권 명령을 실행하면 CPU 가 트랩을 일으켜 VMM(Ring 0)이 소프트웨어로 에뮬레이션하고 안전하게 복귀하는 정상 흐름이다. "
    "아래 트랙 B 는 초기 x86 의 비특권 민감 명령(POPF·SGDT 등 17개)이 트랩 없이 무음 통과해 VMM 이 개입하지 못하고 POPF 무시·SGDT 호스트 주소 노출로 격리가 실패하며, 이를 풀기 위해 동적 바이너리 변환·반가상화·VT-x/AMD-V 세 기법이 필요함을 보여 준다.",
    lead="고전 32비트 Ring 1 강등 기준. 민감 명령이 모두 특권 집합 안에 들지 않아 두 경로가 2단계 CPU 트랩 판정에서 갈립니다.",
)

# 상단 4단계 열 헤더
STAGES = ["1. 게스트 실행 (Ring 1)", "2. CPU 트랩 판정", "3. VMM 개입 여부", "4. 결과 · 후속 조치"]
for j, label in enumerate(STAGES):
    fit(label, 13, BW - 12)
    d.box(CX[j], 96, BW, 36, "#161B22")
    d.t(CX[j] + BW / 2, 119, label, 13, INK, kr(label), "middle", 600)


def oval_node(x, y, title, subs, c=None):
    fit(title, 14, BW - 20)
    for s in subs:
        fit(s, 13, BW - 16)
    if c:
        d.tone(x, y, BW, NH, c, 20, "14", 1.2)
        tcol = c
    else:
        d.box(x, y, BW, NH, r=20)
        tcol = INK
    d.t(x + BW / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
    for m, s in enumerate(subs):
        d.t(x + BW / 2, y + 52 + m * 22, s, 13, MUTED, kr(s), "middle")


def diamond_node(x, y, title, sub, c, focal=False):
    cx, cy = x + BW / 2, y + NH / 2
    fit(title, 14, 120)
    fit(sub, 13, 110)
    fill = f"{ACC}1F" if focal else f"{c}14"
    stroke = ACC if focal else c
    sw = "1.6" if focal else "1.2"
    d.o.append(
        f'<polygon points="{cx},{y} {x + BW},{cy} {cx},{y + NH} {x},{cy}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )
    d.t(cx, cy - 4, title, 14, stroke, kr(title), "middle", 600)
    d.t(cx, cy + 18, sub, 13, MUTED, kr(sub), "middle")


def action_node(x, y, title, subs, c, dash=None):
    fit(title, 14, BW - 16)
    for s in subs:
        fit(s, 13, BW - 16)
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{BW}" height="{NH}" rx="6" '
        f'fill="{c}14" stroke="{c}" stroke-width="1.2"{ds}/>'
    )
    d.t(x + BW / 2, y + 28, title, 14, c, kr(title), "middle", 600)
    for m, s in enumerate(subs):
        d.t(x + BW / 2, y + 52 + m * 22, s, 13, MUTED, kr(s), "middle")


# ── 트랙 A: 정상 (특권 명령) ───────────────────────────────────────────────
TA_Y, TA_H = 144, 160
NY_A = 188
CY_A = NY_A + NH / 2  # 236
d.box(TX, TA_Y, TW, TA_H, "#ffffff04", RULE, 1.0, 8)
d.t(36, TA_Y + 26, "트랙 A · 정상 경로 — 특권 명령 (트랩앤에뮬레이트 성립)", 14, OK, KR, "start", 600)

oval_node(CX[0], NY_A, "특권 명령 실행", ["게스트 커널 (Ring 1)", "하드웨어 제어 요청"])
diamond_node(CX[1], NY_A, "트랩 발생", "예외 가로채기", OK)
action_node(CX[2], NY_A, "VMM (Ring 0)", ["소프트웨어 에뮬레이션", "가상 상태 갱신"], INFO)
oval_node(CX[3], NY_A, "안전 복귀", ["게스트로 제어 반환", "격리 경계 유지"], OK)

for j, code in enumerate(("A1", "A2", "A3")):
    x1, x2 = CX[j] + BW + 2, CX[j + 1] - 4
    d.arrow([(x1, CY_A), (x2, CY_A)], OK, "ok", 1.4)
    d.t((x1 + x2) / 2, CY_A - 12, code, 12, OK, MONO, "middle", 600)

# ── 분화 지점 안내 띠 ──────────────────────────────────────────────────────
d.t(CX[1] + BW / 2, 330, "▼ 첫 분화 · 비특권 민감 명령 17개 (초기 IA-32)", 13, ACC, KR, "middle", 600)

# ── 트랙 B: x86 난점 (비특권 민감 명령) ───────────────────────────────────
TB_Y, TB_H = 348, 160
NY_B = 392
CY_B = NY_B + NH / 2  # 440
d.box(TX, TB_Y, TW, TB_H, "#ffffff04", RULE, 1.0, 8)
d.t(36, TB_Y + 26, "트랙 B · x86 난점 — 비특권 민감 명령 (POPF · SGDT)", 14, BAD, KR, "start", 600)

oval_node(CX[0], NY_B, "POPF · SGDT 실행", ["게스트 커널 (Ring 1)", "민감 · 비특권 명령"])
diamond_node(CX[1], NY_B, "트랩 없음", "무음 통과", ACC, focal=True)
action_node(CX[2], NY_B, "VMM 미개입", ["POPF: 조용히 무시", "SGDT: 호스트 주소 노출"], BAD, dash="5 4")
oval_node(CX[3], NY_B, "상태 어긋남 · 실패", ["바이너리 변환 · 반가상화", "VT-x · AMD-V 필요"], BAD)

B_ARROWS = [
    ("B1", ACC, "acc", None),
    ("B2", BAD, "bad", "4 3"),
    ("B3", BAD, "bad", None),
]
for j, (code, col, mk, dash) in enumerate(B_ARROWS):
    x1, x2 = CX[j] + BW + 2, CX[j + 1] - 4
    d.arrow([(x1, CY_B), (x2, CY_B)], col, mk, 1.4, dash)
    d.t((x1 + x2) / 2, CY_B - 12, code, 12, col, MONO, "middle", 600)

d.legend(532, [("정상 트랩·복귀", OK), ("VMM 에뮬레이션", INFO), ("첫 분화 (트랩 없음)", ACC), ("미개입·격리 실패", BAD)])
d.save(str(ASSETS / "05-01.trap-and-emulate.svg"))
print("ok 05-01 trap-and-emulate")

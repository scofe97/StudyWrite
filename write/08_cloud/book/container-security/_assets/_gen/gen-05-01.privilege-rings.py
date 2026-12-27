# 타입 스펙: type-dp-security-matrix — 행 = 권한 계층(VMX Root 직교 모드 · Ring 0 · Ring 1 · Ring 3, 중간 Ring 2 미사용 주석), 열 = 일반 구성 · 고전 링 강등(32비트 전제) · 하드웨어 가상화(Intel VT-x·AMD-V). 셀 = 해당 계층에 배치되는 실행 주체. focal 은 고전 링 강등에서 Ring 1 로 내려온 게스트 커널.
# 사실 출처: 노트 §1(Ring 0 커널 · Ring 3 유저 공간 · Ring 2 미사용 · 숫자 작을수록 권한 높음), §3(하이퍼바이저 Ring 0 · 고전 링 강등 Ring 1), §4(x86-64 링 압축 한계 · VT-x VMX Root/Non-Root 직교 모드 · 게스트 커널 Ring 0 복귀 · 유저 공간 Non-Root Ring 3)
# Layout conventions: 스펙 §2 공식 적용. left_pad 24 · comp_col_w 216 · gap 12 · role_col_w 204 · role_gap 16 · header_h 56 · row_h 56. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, KR, MONO

W, H = 920, 524
LP, CW, GAP, RW, RG = 24, 216, 12, 204, 16
HEAD_Y, HEAD_H = 96, 56
ROW_H = 56
# Ring 2 미사용 주석 띠를 Ring 1 과 Ring 3 사이에 둔다
ROW_YS = [168, 236, 304, 412]
RING2_Y, RING2_H = 372, 28


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def rx(j):
    return LP + CW + GAP + j * (RW + RG)


d = D(
    W, H, "MATRIX · 05-01 §1 · §4",
    "고전 링 강등은 게스트 커널을 Ring 1 로 내리고, VT-x 는 Ring 0 을 되돌려 줍니다",
    "권한 계층(VMX Root 직교 모드, Ring 0, Ring 1, Ring 3, 그리고 Ring 2 미사용 주석)과 구성 셋(일반 구성, 고전 링 강등, 하드웨어 가상화)의 비교 격자. "
    "일반 구성에서 커널은 Ring 0, 유저 공간은 Ring 3 이다. 고전 링 강등(32비트 IA-32 전제)에서는 하이퍼바이저가 Ring 0 을 차지하고 게스트 커널이 Ring 1 로 내려간다. "
    "Intel VT-x·AMD-V 하드웨어 가상화에서는 하이퍼바이저가 직교 모드인 VMX Root(관용적 Ring -1)에서 돌고, 게스트 커널은 Non-Root Ring 0, 유저 공간 코드는 Non-Root Ring 3 에서 실행된다.",
    lead="숫자가 작을수록 권한이 높습니다. 현대 Type 1·KVM 도 실제 운영은 32비트 링 강등이 아니라 하드웨어 가상화(VT-x·AMD-V)를 씁니다.",
)

# 머리 행
d.box(LP, HEAD_Y, CW, HEAD_H, "#161B22")
d.t(LP + CW / 2, HEAD_Y + 24, "권한 계층 (↑ 높음)", 14, INK, KR, "middle", 600)
d.t(LP + CW / 2, HEAD_Y + 44, "숫자 작을수록 특권", 13, MUTED, KR, "middle")

COLS = [
    ("일반 구성", "VM 없음 · 베어메탈"),
    ("고전 링 강등", "32비트 전제 · SW 우회"),
    ("하드웨어 가상화", "Intel VT-x · AMD-V"),
]
for j, (name, code) in enumerate(COLS):
    fit(name, 14, RW - 16)
    fit(code, 13, RW - 16)
    d.box(rx(j), HEAD_Y, RW, HEAD_H, "#161B22")
    d.t(rx(j) + RW / 2, HEAD_Y + 24, name, 14, INK, KR, "middle", 600)
    d.t(rx(j) + RW / 2, HEAD_Y + 44, code, 13, MUTED, kr(code), "middle")

# 행 라벨
ROWS = [
    ("VMX Root (직교 모드)", "관용적 Ring -1"),
    ("Ring 0 (최고 특권)", "하드웨어·메모리 직접 제어"),
    ("Ring 1 (중간 권한)", "범용 OS 기본 미사용"),
    ("Ring 3 (가장 낮음)", "비특권 일반 프로세스"),
]
for k, (name, hint) in enumerate(ROWS):
    y = ROW_YS[k]
    d.box(LP, y, CW, ROW_H)
    fit(name, 14, CW - 20)
    fit(hint, 13, CW - 20)
    d.t(LP + 12, y + 24, name, 14, INK, kr(name), "start", 600)
    d.t(LP + 12, y + 44, hint, 13, MUTED, kr(hint), "start")

# Ring 2 미사용 안내 띠
TOTAL_W = rx(2) + RW - LP
d.o.append(
    f'<rect x="{LP}" y="{RING2_Y}" width="{TOTAL_W}" height="{RING2_H}" rx="4" '
    f'fill="none" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 4"/>'
)
d.t(LP + 12, RING2_Y + 19, "Ring 2 — 범용 OS(Linux·Windows) 거의 미사용 (장치 드라이버용 예약 계층)", 13, MUTED, KR, "start")


def cell(k, j, value, sub=None, c=None, focal=False):
    x, y = rx(j), ROW_YS[k]
    fit(value, 14, RW - 16)
    if sub:
        fit(sub, 13, RW - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{RW}" height="{ROW_H}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        col = ACC
    elif c:
        d.tone(x, y, RW, ROW_H, c, 6, "14", 1.1)
        col = c
    else:
        d.box(x, y, RW, ROW_H)
        col = INK
    if sub:
        d.t(x + RW / 2, y + 24, value, 14, col, kr(value), "middle", 600)
        d.t(x + RW / 2, y + 44, sub, 13, MUTED, kr(sub), "middle")
    else:
        d.t(x + RW / 2, y + 33, value, 14, col, kr(value), "middle", 600)


def empty(k, j):
    x, y = rx(j), ROW_YS[k]
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{RW}" height="{ROW_H}" rx="6" '
        f'fill="none" stroke="{RULE}" stroke-width="1" stroke-dasharray="6 5"/>'
    )
    d.t(x + RW / 2, y + 33, "—", 14, SOFT, KR, "middle")


# Row 0: VMX Root (관용적 Ring -1)
empty(0, 0)
empty(0, 1)
cell(0, 2, "하이퍼바이저", "VMX Root 실행", WARN)

# Row 1: Ring 0
cell(1, 0, "OS 커널", "하드웨어 직접 관리", INFO)
cell(1, 1, "하이퍼바이저", "Ring 0 선점", WARN)
cell(1, 2, "게스트 커널", "Non-Root Ring 0 복귀", INFO)

# Row 2: Ring 1
empty(2, 0)
cell(2, 1, "게스트 커널", "권한 강등 · 64비트 불가", focal=True)
empty(2, 2)

# Row 3: Ring 3
cell(3, 0, "유저 공간 코드", "일반 애플리케이션")
cell(3, 1, "유저 공간 코드", "게스트 애플리케이션")
cell(3, 2, "유저 공간 코드", "Non-Root Ring 3 실행")

d.legend(480, [("커널", INFO), ("하이퍼바이저", WARN), ("링 강등된 게스트 커널", ACC)])
d.save(str(ASSETS / "05-01.privilege-rings.svg"))
print("ok 05-01 privilege-rings")

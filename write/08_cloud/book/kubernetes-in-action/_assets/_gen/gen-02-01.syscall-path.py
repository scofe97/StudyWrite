# 02-01 §시스템 콜 경로 — VM(일반 syscall 직접 실행 vs I/O·특권 VM Exit) 대 리눅스 네이티브 컨테이너
# 타입 스펙: type-swimlane — VM 경로(VT-x·AMD-V 2갈래)와 리눅스 네이티브 컨테이너 경로 두 레인을
#           같은 좌우 축(App → 물리 CPU)에 배치해 VM Exit 발생 지점과 커널 공유 차이를 대조한다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 548
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 02-01",
      "syscall 실행 경로 — VM(VT-x·AMD-V) 대 컨테이너",
      "하드웨어 가상화 VM 은 일반 syscall 과 연산을 게스트 커널(Non-Root Ring 0)에서 물리 CPU 로 직접 실행하고, "
      "디스크·네트워크 I/O 와 특권 명령에서만 VM Exit 으로 하이퍼바이저를 거친다. "
      "리눅스 네이티브 컨테이너는 공유 호스트 커널 하나만 거쳐 물리 CPU 에서 실행한다.",
      lead="시작: 앱의 syscall 요청 — VM 은 I/O·특권 명령에서만 VM Exit 검문소를 거칩니다")

# ── 좌표 상수 (4의 배수, 2점 화살표 길이 비율 4배 이내 유지) ────────────────
X_APP, W_APP = 40, 144      # 40..184
X_GK, W_GK = 276, 160       # 276..436 (A1 간격 84px)
X_HYP, W_HYP = 520, 164     # 520..684
X_CPU, W_CPU = 776, 144     # 776..920 (A3 간격 84px, A2a 간격 332px <= 84*4)

def node(x, y, w, h, title, sub, c=None, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.4)
        tc = ACC
    elif c:
        d.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
        tc = c
    else:
        d.box(x, y, w, h, PAPER, RULE, 1.1, 6)
        tc = INK
    d.t(x + w // 2, y + h // 2 - 6, title, 14, tc, KR, "middle", 600)
    fam_sub = MONO if all(ord(ch) < 128 for ch in sub) else KR
    d.t(x + w // 2, y + h // 2 + 16, sub, 12 if fam_sub == MONO else 13, MUTED, fam_sub, "middle")

# ── 레인 1: VM 경로 (VT-x · AMD-V 2갈래) ─────────────────────────────────
d.box(24, 96, 912, 224, PAPER2, RULE, 0.9, 8)
d.t(40, 120, "A. VM 경로 (VT-x · AMD-V) — 일반 syscall 직접 실행 · I/O·특권만 VM Exit", 13, SOFT, KR, "start", 600)

Y_VM1, BH = 144, 64         # 상단 행 y=144..208 (중심 176)
Y_VM2 = 236                 # 하단 행 y=236..300 (중심 268)
VM1_MY = Y_VM1 + BH // 2    # 176
VM2_MY = Y_VM2 + BH // 2    # 268

node(X_APP, Y_VM1, W_APP, BH, "App (VM)", "시작: syscall 요청", INFO)
node(X_GK, Y_VM1, W_GK, BH, "게스트 커널", "Non-Root Ring 0", WARN)
node(X_HYP, Y_VM2, W_HYP, BH, "하이퍼바이저", "Root Ring 0 · 중개", ACC, focal=True)
node(X_CPU, Y_VM1, W_CPU, Y_VM2 + BH - Y_VM1, "물리 CPU", "명령 · 장치 실행", None)

# A1: App (VM) → 게스트 커널
d.path(f"M {X_APP + W_APP + 4} {VM1_MY} L {X_GK - 4} {VM1_MY}", INFO, 1.6, m="info")
d.t((X_APP + W_APP + X_GK) // 2, VM1_MY - 14, "A1. syscall", 12, INFO, MONO, "middle", 600)

# A2a: 일반 syscall · 캐시 히트 → 직접 실행 (VM Exit 없음)
d.path(f"M {X_GK + W_GK + 4} {VM1_MY} L {X_CPU - 4} {VM1_MY}", OK, 1.6, m="ok")
d.t((X_GK + W_GK + X_CPU) // 2, VM1_MY - 14, "A2a. 일반 연산·캐시 히트 (VM Exit 없음)", 13, OK, KR, "middle", 600)

# A2b: 디스크·네트워크 I/O · 특권 명령 → VM Exit → 하이퍼바이저
GK_CX = X_GK + W_GK // 2    # 356
d.path(f"M {GK_CX} {Y_VM1 + BH + 4} L {GK_CX} {VM2_MY} L {X_HYP - 4} {VM2_MY}", ACC, 1.8, m="acc")
d.t((GK_CX + X_HYP) // 2, VM2_MY - 14, "A2b. VM Exit", 12, ACC, MONO, "middle", 600)
d.t((GK_CX + X_HYP) // 2, VM2_MY + 20, "I/O · 특권 명령", 13, MUTED, KR, "middle")

# A3: 하이퍼바이저 → 물리 CPU
d.path(f"M {X_HYP + W_HYP + 4} {VM2_MY} L {X_CPU - 4} {VM2_MY}", ACC, 1.8, m="acc")
d.t((X_HYP + W_HYP + X_CPU) // 2, VM2_MY - 14, "A3. 중개", 13, ACC, KR, "middle", 600)

# ── 레인 2: 리눅스 네이티브 컨테이너 경로 ─────────────────────────────────
d.box(24, 336, 912, 148, PAPER2, RULE, 0.9, 8)
d.t(40, 360, "B. 컨테이너 경로 (리눅스 네이티브) — 공유 호스트 커널 직행", 13, SOFT, KR, "start", 600)

Y_CTR = 376
HK_X, HK_W = 376, 208
CTR_MY = Y_CTR + BH // 2    # 408

node(X_APP, Y_CTR, W_APP, BH, "App (컨테이너)", "격리 프로세스", INFO)
node(HK_X, Y_CTR, HK_W, BH, "호스트 커널 (공유)", "단일 커널 · Ring 0", OK)
node(X_CPU, Y_CTR, W_CPU, BH, "물리 CPU", "명령 · 장치 실행", None)

d.path(f"M {X_APP + W_APP + 4} {CTR_MY} L {HK_X - 4} {CTR_MY}", OK, 1.6, m="ok")
d.t((X_APP + W_APP + HK_X) // 2, CTR_MY - 14, "B1. syscall 직행", 13, OK, KR, "middle", 600)

d.path(f"M {HK_X + HK_W + 4} {CTR_MY} L {X_CPU - 4} {CTR_MY}", OK, 1.6, m="ok")
d.t((HK_X + HK_W + X_CPU) // 2, CTR_MY - 14, "B2. 직접 실행", 13, OK, KR, "middle", 600)

d.t(480, 466, "macOS · Windows 는 경량 리눅스 VM 내부에서 B 경로 실행 (§4)", 13, MUTED, KR, "middle")

d.legend(500, [
    ("앱 프로세스", INFO),
    ("게스트 커널", WARN),
    ("VM Exit · 중개 (핵심)", ACC),
    ("직접 실행 · 공유 커널", OK),
])
d.save("02-01-syscall-path.svg")
print("ok syscall-path")

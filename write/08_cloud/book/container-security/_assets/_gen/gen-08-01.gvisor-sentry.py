# 타입 스펙: type-sequence — 앱의 시스템 콜을 Sentry 가 가로챈 뒤 조건 분기로 나뉜다. 파일과 무관한 syscall 은 Sentry 안에서 재구현하고 필요 시 제한된 호스트 syscall 만 호출한다. 파일 접근은 --directfs=false 기준 Gofer 를 거쳐 호스트 커널로 가며(기본 Directfs 는 Gofer 가 FD 를 위임해 Sentry 가 직접 openat), 결과를 앱에 돌려준다. focal 은 Sentry 안 재구현.
# 사실 출처: 노트 §4(Sentry 애플리케이션 커널·seccomp 샌드박싱·필요 시 제한된 호스트 syscall, Gofer 파일 경계·현행 Directfs 기본 활성·--directfs=false 시 전량 Gofer RPC, runsc-sandbox·runsc-gofer·호스트 ps 에 sleep 안 보임)
# Layout conventions: 라이프라인 4개(중심 x=132·372·612·852, stride 240), 경계 헤더 존 y=92..176, 레인 머리 y=124 h=44, 칩 y=204, 조건 분기 틀 x=280~944 y=276~612, 마지막 응답 y=644. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, INFO, KR, MONO, RULE, PAPER

W, H = 984, 740


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(W, H, "SEQUENCE · 08-01 §4",
      "gVisor 에서 시스템 콜은 Sentry 가 받아 처리하고, 파일 경계는 Gofer 가 나눕니다",
      "컨테이너 안 앱(예: sleep), Sentry(runsc-sandbox), Gofer(runsc-gofer), 호스트 커널 네 라이프라인의 시퀀스. "
      "1단계로 앱의 syscall 을 Sentry 가 가로챈 뒤 조건 분기한다. 파일과 무관한 syscall 은 2a Sentry 안에서 재구현하고 "
      "필요 시 제한된 호스트 syscall 만 호출한다. 파일 접근 syscall 은 --directfs=false 기준 2b Gofer 에 위임해 "
      "3단계로 호스트 커널에 요청한다(기본 Directfs 에서는 Gofer 가 FD 를 위임해 Sentry 가 직접 openat). 4단계로 결과를 앱에 돌려준다.",
      lead="Sentry 는 seccomp 로 격리되어 제한된 호스트 호출만 쓰고, 파일 경계는 별도 프로세스 Gofer 로 분리합니다.")

LANES = [
    (132, "컨테이너 안 앱", "예: sleep"),
    (372, "Sentry", "runsc-sandbox"),
    (612, "Gofer", "runsc-gofer"),
    (852, "호스트 커널", "Linux"),
]
LX = {n: x for x, n, _ in LANES}
LW, LY, LH = 192, 124, 44

# 경계 음영 구역 (레인 머리 상단: 사용자 공간 샌드박스 vs 호스트 커널)
d.o.append(f'<rect x="24" y="92" width="696" height="84" rx="8" fill="#161B2280" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="6 5"/>')
d.t(36, 112, "사용자 공간 (gVisor 샌드박스)", 13, MUTED, KR, "start", 600)
d.o.append(f'<rect x="740" y="92" width="220" height="84" rx="8" fill="#F08A5912" stroke="{ACC}" stroke-width="0.9" stroke-dasharray="6 5" opacity="0.85"/>')
d.t(752, 112, "호스트 커널 영역", 13, ACC, KR, "start", 600)

# 사용자 공간 ↔ 호스트 커널 경계 수직 점선 (조건 분기 틀 밖 위·아래로 은은하게 표시)
d.line(730, 180, 730, 272, RULE, 1.0, "6 5")
d.line(730, 616, 730, 668, RULE, 1.0, "6 5")

# 라이프라인(레인 머리보다 먼저)
for x, n, sub in LANES:
    d.line(x, LY + LH + 8, x, 668, RULE, 1.0, "3 6")

# 조건 분기 틀(메시지보다 먼저 깔아 둔다)
FX, FY, FW, FH = 280, 276, 664, 336
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="#F5F5F30A" stroke="{RULE}" stroke-width="1"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="76" height="22" rx="3" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>')
d.t(FX + 38, FY + 15, "조건 분기", 12, MUTED, KR, "middle", 600)
d.t(388, FY + 16, "[파일과 무관한 syscall]", 13, MUTED, KR, "start")
DIV = 404
d.line(FX + 8, DIV, FX + FW - 8, DIV, RULE, 1.0, "4 3")
d.t(388, DIV + 20, "[파일 접근 — --directfs=false 기준]", 13, MUTED, KR, "start")
d.t(388, DIV + 38, "기본 Directfs: Gofer FD 위임 · 직접 openat", 12, INFO, KR, "start")

for x, n, sub in LANES:
    d.box(x - LW // 2, LY, LW, LH, "#161B22", RULE, 1.0)
    d.t(x, LY + 20, n, 13, INK, kr(n), "middle", 600)
    d.t(x, LY + 37, sub, 12, MUTED, kr(sub))

# 레인 옆 칩
d.chip(LX["컨테이너 안 앱"], 204, "호스트 ps 에 안 보임", MUTED, 11)
d.chip(LX["Sentry"], 204, "seccomp 샌드박싱", MUTED, 11)


def msg(a, b, label, y, col=MUTED, mk="ar", dash=None, sw=1.5):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.arrow([(x1 + 6 * s, y), (x2 - 8 * s, y)], col, mk, sw, dash)
    fit(label, 13, abs(x2 - x1) - 24)
    d.t((x1 + x2) / 2, y - 9, label, 13, col, kr(label), "middle", 600)


# 1. 앱 → Sentry
msg("컨테이너 안 앱", "Sentry", "1 syscall 호출", 252)

# 2a. 파일과 무관: Sentry 안 재구현(focal) + 필요 시 제한된 호스트 syscall
x = LX["Sentry"]
d.o.append(f'<path d="M {x + 6} 320 L {x + 56} 320 L {x + 56} 340 L {x + 10} 340" fill="none" stroke="{ACC}" stroke-width="1.8" marker-end="url(#acc)"/>')
d.t(x + 68, 334, "2a Sentry 안에서 재구현", 13, ACC, KR, "start", 600)

d.arrow([(LX["Sentry"] + 6, 380), (LX["호스트 커널"] - 8, 380)], MUTED, "ar", 1.3, "5 4")
fit("필요 시 제한된 호스트 syscall", 13, 224)
d.t((LX["Sentry"] + LX["Gofer"]) / 2, 371, "필요 시 제한된 호스트 syscall", 13, MUTED, KR, "middle")

# 2b·3. 파일 접근: Sentry → Gofer → 호스트 커널, 응답 두 개
msg("Sentry", "Gofer", "2b 파일 요청 위임", 480, INFO, "info")
msg("Gofer", "호스트 커널", "3 호스트 파일 syscall", 516, INFO, "info")
msg("호스트 커널", "Gofer", "결과", 552, MUTED, "ar", "5 4", 1.3)
msg("Gofer", "Sentry", "결과", 588, MUTED, "ar", "5 4", 1.3)

# 4. 마지막 응답
msg("Sentry", "컨테이너 안 앱", "4 syscall 결과 반환", 644, MUTED, "ar", "5 4", 1.3)

d.legend(H - 44, [("가로챈 · 제한 syscall", MUTED), ("Sentry 안 재구현", ACC), ("파일 접근 위임", INFO)])
d.save(str(ASSETS / "08-01.gvisor-sentry.svg"))
print("ok 08-01 gvisor-sentry")

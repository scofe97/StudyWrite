# 타입 스펙: type-flowchart — 시스템 콜이 어느 seccomp 모드에 걸리는가에서 갈라진다. 1세대 STRICT(2005)는 허용 4개(_exit, exit_group 제외)로 지나치게 좁고, 2세대 seccomp-bpf(2012)는 프로세스별 BPF 프로파일이 syscall 번호(nr)와 값 인자로 판정(포인터 역참조 불가)해 허용·오류 반환·종료/트랩/통지 중 하나로 처리한다. 하단 정책 예시 띠는 Docker 기본 프로파일(allowlist)에서 무조건 차단과 기본 capability 부재 시 차단되는 대표 syscall을 분리 제시한다. focal 은 BPF 필터.
# 사실 출처: 노트 §2(1세대 sigreturn·_exit·read·write, 2세대 syscall 번호 nr·포인터 역참조 불가·TOCTOU, 허용/오류 반환/KILL·TRAP·LOG·USER_NOTIF, Docker default.json 무조건 차단 및 cap 조건부 허용)
# Layout conventions: 시작 타원 y=96 h=36, 마름모 y=164 h=96 폭 216, 가지 열 중심 x=200·676, 상자 h=80·68, 하단 예시 띠 y=524 h=152(화살표 연결 없이 독립 구획). 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, WARN, BAD, KR, MONO

W, H = 996, 740
MID = 496


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def card(d, x, y, w, h, title, subs, col=None, op="14", sw=1.2, tsize=13, ssize=13):
    fit(title, tsize, w - 12)
    if col:
        d.tone(x, y, w, h, col, 6, op, sw)
    else:
        d.box(x, y, w, h)
    n = len(subs)
    tb = round(y + h / 2 - 10 * n + 5)
    d.t(x + w / 2, tb, title, tsize, col or INK, kr(title), "middle", 600)
    for i, s in enumerate(subs):
        fit(s, ssize, w - 12)
        d.t(x + w / 2, tb + 22 + 18 * i, s, ssize, MUTED, kr(s), "middle")


d = D(W, H, "FLOWCHART · 08-01 §2",
      "1세대는 허용 목록이 고정이고, seccomp-bpf 는 프로세스마다 프로파일로 판정합니다",
      "시스템 콜이 적용된 seccomp 모드에 따라 갈라지는 흐름. 1세대 STRICT(2005)는 sigreturn, _exit(exit_group 제외), "
      "열려 있던 fd의 read·write 4개만 허용해 쓸모 있는 일을 거의 못 한다. 2세대 seccomp-bpf(2012)는 프로세스별 BPF 프로파일이 "
      "syscall 번호(nr)와 값 인자를 보고(포인터 역참조 불가) 허용, 오류 반환, 종료·트랩·통지 중 하나로 판정한다. "
      "아래 독립 띠는 Docker 기본 프로파일(allowlist)의 무조건 차단과 기본 capability 부재 시 차단 예시이다.",
      lead="세대가 바뀌며 판정 단위가 고정 4개 목록에서 프로세스별 BPF 프로파일로 확장됐습니다.")

# 시작 타원
d.o.append(f'<rect x="{MID - 116}" y="96" width="232" height="36" rx="18" fill="#161B22" stroke="#BFC0C038" stroke-width="0.9"/>')
d.t(MID, 119, "프로세스의 시스템 콜", 13, INK, KR, "middle", 600)

# 갈림 마름모
cy = 212
d.arrow([(MID, 134), (MID, 160)], SOFT, "soft", 1.3)
d.o.append(f'<polygon points="{MID},164 {MID + 108},{cy} {MID},260 {MID - 108},{cy}" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
d.t(MID, cy - 2, "seccomp", 13, INK, MONO, "middle", 600)
d.t(MID, cy + 16, "적용 모드", 13, INK, KR, "middle", 600)

# 왼쪽 가지: 1세대 (WARN으로 차단 빨강과 분리)
LCX, LW = 200, 336
LX = LCX - LW // 2
d.arrow([(MID - 110, cy), (LCX, cy), (LCX, 296)], SOFT, "soft", 1.3)
d.t((MID - 110 + LCX) / 2, cy - 10, "1세대 STRICT · 2005", 13, MUTED, KR, "middle", 600)
d.arrow([(LCX, 382), (LCX, 416)], SOFT, "soft", 1.3)
card(d, LX, 300, LW, 80, "허용 syscall 4개", ["sigreturn · _exit (exit_group 제외)", "read · write (열려 있던 fd 만)"], ssize=12)
card(d, LX, 420, LW, 68, "쓸모 있는 일도 거의 불가", ["지나치게 좁은 고정 샌드박스"], WARN)

# 오른쪽 가지: seccomp-bpf
RX, RW = 388, 576
RCX = RX + RW // 2
d.arrow([(MID + 110, cy), (RCX, cy), (RCX, 296)], SOFT, "soft", 1.3)
d.t(MID + 116, cy - 10, "2세대 seccomp-bpf · 2012", 13, MUTED, KR, "start", 600)
card(d, RX, 300, RW, 80, "BPF 필터 — 프로세스별 프로파일", ["입력: syscall 번호(nr) + 값 인자", "포인터 역참조 불가 (경로 문자열 불가)"], ACC, "1F", 1.6)

# 결과 셋
OW, OGAP, OY, OH = 184, 12, 420, 68
OXS = [RX + i * (OW + OGAP) for i in range(3)]
OCS = [x + OW / 2 for x in OXS]
d.line(RCX, 382, RCX, 400, SOFT, 1.3)
d.line(OCS[0], 400, OCS[2], 400, SOFT, 1.3)
for cx in OCS:
    d.arrow([(cx, 400), (cx, OY - 4)], SOFT, "soft", 1.3)
card(d, OXS[0], OY, OW, OH, "허용 (ALLOW)", ["컨테이너에서 주로 쓰는 판정"], OK, ssize=12)
card(d, OXS[1], OY, OW, OH, "오류 반환 (ERRNO)", ["컨테이너에서 주로 쓰는 판정"], BAD, ssize=12)
card(d, OXS[2], OY, OW, OH, "종료 · 트랩 · 통지", ["KILL · TRAP · USER_NOTIF"], ssize=11)

# 하단 독립 띠: 정책 예시 (오류 반환 화살표 제거)
SX, SW_, SY = 32, 932, 524
d.o.append(f'<rect x="{SX}" y="{SY}" width="{SW_}" height="152" rx="8" fill="#161B2266" stroke="#BFC0C038" stroke-width="0.9" stroke-dasharray="6 5"/>')
d.t(SX + 16, SY + 26, "정책 예시: Docker 기본 프로파일 (allowlist)", 13, INK, KR, "start", 600)
d.t(SX + SW_ - 16, SY + 26, "300개+ 중 40여 개 미허용 · 조건부 포함", 13, MUTED, KR, "end")

CARDS = [
    ("무조건 차단 (allowlist 제외)", BAD, [
        "create_module (구 커널 모듈)",
        "request_key · keyctl (커널 키링 비격리)",
    ]),
    ("기본 capability 부재 시 차단", WARN, [
        "clock_settime (CAP_SYS_TIME 필요)",
        "init_module · delete_module (CAP_SYS_MODULE 필요)",
    ]),
]
cw = (SW_ - 32 - 16) // 2
for i, (t, col, names) in enumerate(CARDS):
    x = SX + 16 + i * (cw + 16)
    fit(t, 13, cw - 16)
    d.tone(x, SY + 44, cw, 92, col, 6, "12", 1.0)
    d.t(x + cw / 2, SY + 70, t, 13, col, KR, "middle", 600)
    for k, nm in enumerate(names):
        fit(nm, 13, cw - 16)
        d.t(x + cw / 2, SY + 96 + 22 * k, nm, 13, MUTED, kr(nm), "middle")

d.legend(H - 44, [("모드 분기 · BPF 필터", ACC), ("허용", OK), ("오류 · 무조건 차단", BAD), ("1세대 한계 · 조건부 차단", WARN)])
d.save(str(ASSETS / "08-01.seccomp-bpf.svg"))
print("ok 08-01 seccomp-bpf")

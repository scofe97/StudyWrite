# 02-02.request-through-kernel — 가로 체인 + 커널 경계 (경계를 두 번 넘는다)
# 2026-12-28 R2 수정(F4):
#   - SYN 도착이 epoll 을 깨운다는 오류 정정: 3-way handshake 마지막 ACK 뒤
#     자식 소켓이 accept 큐에 올라갈 때 리스닝 소켓의 epoll 이 깨어남(TFO 예외 제외)
# 타입 스펙: type-process — 단계 열 + 커널 경계(Stage framework with semantic slots).
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 980, 704
d = D(W, H, "ONE REQUEST · THROUGH THE KERNEL",
      "요청 하나가 커널을 관통하는 순서 — 02-01 §1 + 이 편 §1~§3",
      "외부에서 로컬 8080 서버로 들어오는 TCP 핸드셰이크 패킷이 이 편 §1~§3(훅·연결 추적·라우팅)을 거쳐 "
      "02-01 §1(소켓)에 닿는 순서다. 3-way handshake 마지막 ACK 뒤 자식 소켓이 accept 큐에 오를 때 리스닝 소켓의 epoll 이 깨어난다.",
      lead="외부→로컬 예시 (POST_ROUTING 미경유) · 3번째 ACK 뒤 accept 큐 적재 시 epoll 깨어남")

OW_L, OW_R, BW, BH = 108, 144, 180, 108
IN_X = [268, 504, 740]                               # 178~358 · 414~594 · 650~830
ROW1, ROW2 = 304, 496                                # 통로 84px (접히는 화살표 + 라벨)
OUT_L, OUT_R = 68, 728                               # 14~122 · 656~800
BX0, BY0, BY1 = 156, 200, 580
BSTEP_X, BSTEP_Y, BX1 = 620, 408, 856
WRAP_Y = 388                                         # 계단보다 위 = 커널 안

ROW1_NODES = [("1 NIC 도착", "8080 행 패킷", "SYN·마지막 ACK", INFO, OW_L, OUT_L),
              ("2 PRE_ROUTING 앞", "raw(-300) · ct(-200)", "§1·§2 낮은 숫자 먼저", None, BW, IN_X[0]),
              ("3 PRE_ROUTING 뒤", "mangle · DNAT(있을 때)", "§1 우선순위 -150·-100", None, BW, IN_X[1]),
              ("4 라우팅 판단", "최종 목적지 조회", "§3 로컬 vs 전달", None, BW, IN_X[2])]
ROW2_NODES = [("5 LOCAL_IN", "mangle · filter", "§1 끝단 nf_confirm", None, BW, IN_X[0]),
              ("6 accept 큐 적재", "3번째 ACK 뒤 적재", "02-01 §1 자식 소켓", None, BW, IN_X[1]),
              ("7 Go 서버", "epoll 깨어남", "accept 호출 (유저)", OK, OW_R, OUT_R)]

ddx.band(d, 100, 624, "외부→로컬 예시 · 이 편 §1~§3(훅·연결 추적·라우팅) + 02-01 §1(소켓)", x=12, w=956)

# 계단형 커널 공간 경계 — 라벨을 안쪽 좌상단에 배치해 테두리 관통 없음
d.o.append(f'<path d="M {BX0} {BY0} L {BX1} {BY0} L {BX1} {BSTEP_Y} L {BSTEP_X} {BSTEP_Y} '
           f'L {BSTEP_X} {BY1} L {BX0} {BY1} Z" fill="{ACC}0A" stroke="{ACC}" '
           f'stroke-width="1.4" stroke-dasharray="7 6"/>')
d.t(BX0 + 16, BY0 + 22, "커널 공간 · 우선순위 낮은 숫자 먼저 (-300 → -100)", 12, ACC, KR, "start", 600)


def card(cx, cy, l, s, t, c, w):
    d.box(cx - w // 2, cy - BH // 2, w, BH, PAPER2, c or RULE, 1.1, 6)
    d.t(cx, cy - 26, ddx.fit(l, 13, w - 10, l), 13, c or INK, KR, "middle", 600)
    d.t(cx, cy, ddx.fit(s, 12, w - 8, s), 12, MUTED,
        MONO if all(ord(ch) < 128 or ch in '· ' for ch in s) else KR)
    d.t(cx, cy + 28, ddx.fit(t, 12, w - 8, t), 12, SOFT, KR)


for l, s, t, c, w, cx in ROW1_NODES:
    card(cx, ROW1, l, s, t, c, w)
for l, s, t, c, w, cx in ROW2_NODES:
    card(cx, ROW2, l, s, t, c, w)


def step(cy, a, aw, b, bw, lab, sub=None, crossing=False):
    x1, x2 = a + aw // 2, b - bw // 2
    c = ACC if crossing else MUTED
    d.path(f"M {x1+6} {cy} L {x2-10} {cy}", c, 1.8 if crossing else 1.5,
           m="acc" if crossing else "ar")
    mx = (x1 + x2) // 2
    if lab:
        d.t(mx, cy - 14, lab, 12, c, KR)
    if sub:
        d.t(mx, cy + 20, sub, 12, c, KR)


step(ROW1, OUT_L, OW_L, IN_X[0], BW, "", crossing=True)
step(ROW1, IN_X[0], BW, IN_X[1], BW, "같은 훅")
step(ROW1, IN_X[1], BW, IN_X[2], BW, "훅 끝")
step(ROW2, IN_X[0], BW, IN_X[1], BW, "filter", "통과")
step(ROW2, IN_X[1], BW, OUT_R, OW_R, "", crossing=True)

# 라우팅 판단 → LOCAL_IN 줄바꿈 화살표 + '로컬 수신 · 통과' 라벨을 선 위에 직접 부착
d.path(f"M {IN_X[2]} {ROW1+BH//2+4} L {IN_X[2]} {WRAP_Y} L {IN_X[0]} {WRAP_Y} "
       f"L {IN_X[0]} {ROW2-BH//2-10}", MUTED, 1.5, m="ar")
d.t(504, WRAP_Y - 10, "목적지 = 내 IP · 로컬 수신(통과)", 12, INK, KR, "middle", 600)

d.t(OUT_L, ROW1 + BH // 2 + 24, "경계 진입", 12, ACC, KR, "middle", 600)
d.t(OUT_R, ROW2 + BH // 2 + 24, "경계 이탈", 12, ACC, KR, "middle", 600)

d.legend(644, [("커널 밖 (NIC)", INFO), ("유저 공간 도착", OK), ("커널 경계 횡단", ACC)])
d.save(str(Path(__file__).resolve().parent.parent / "02-02.request-through-kernel.svg"))
print("ok 02-02.request-through-kernel")

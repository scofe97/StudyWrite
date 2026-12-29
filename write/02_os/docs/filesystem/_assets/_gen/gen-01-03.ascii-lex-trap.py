# 01-03 §3 C 로케일 ASCII 코드 순서 함정과 값 병합 의미론 판단 흐름도.
# 타입 스펙: type-flowchart — 99-custom.conf 와 gce-resolved.conf 의 ASCII 바이트 비교 분기와 스칼라/리스트 의미론 처방 흐름.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, BAD, INFO, MUTED, INK, PAPER2, RULE, KR, MONO

W, H = 920, 704
d = D(W, H, "C LOCALE · ASCII ORDER & MERGE SEMANTICS",
      "ASCII 바이트 순서 함정과 값 병합 처방",
      "C 로케일 바이트 코드값('9'=57 < 'A'=65 < '_'=95 < 'g'=103) 비교에서 99-custom.conf 가 gce-resolved.conf 보다 먼저 읽히는 원인과 zz- 접두사·빈 줄 초기화 판단 흐름도.",
      "숫자 9(57)가 소문자 g(103)보다 앞이라 99- 파일이 벤더 파일에 덮어쓰이며, 누적 리스트는 빈 줄 초기화가 함께 필요합니다")

CX = 260
RX, RW = 548, 344
D1Y = 288
D2Y = 516

def diamond_pts(cx, cy, hw=156, hh=34):
    return f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"

# 1. Connectors FIRST (z-order, strictly orthogonal)
d.arrow([(CX, 136), (CX, 166)], MUTED, "ar", 1.4)
d.arrow([(CX, 224), (CX, D1Y - 36)], MUTED, "ar", 1.4)

# Decision 1 NO (down -> trap)
d.arrow([(CX, D1Y + 34), (CX, 358)], BAD, "bad", 1.4)
d.t(CX - 14, 346, "NO ('9'=57 < 'g'=103)", 12, BAD, MONO, "end", 600)

# Trap box -> Merge dot -> Decision 2
d.arrow([(CX, 420), (CX, 450)], BAD, "bad", 1.4)
d.arrow([(CX, 460), (CX, D2Y - 36)], MUTED, "ar", 1.4)

# Decision 1 YES (right -> safe box -> down-left into merge dot at (CX, 456))
d.arrow([(CX + 156, D1Y), (RX - 2, D1Y)], OK, "ok", 1.4)
d.t((CX + 156 + RX) // 2, D1Y - 10, "YES (122 > 103)", 11, OK, MONO, "middle", 600)
d.arrow([(RX + RW // 2, D1Y + 32), (RX + RW // 2, 456), (CX + 8, 456)], OK, "ok", 1.4)

# Decision 2 YES (right -> WARN list empty-reset terminal; keeps ACC strictly on single focal diamond)
d.arrow([(CX + 156, D2Y), (RX - 2, D2Y)], WARN, "warn", 1.5)
d.t((CX + 156 + RX) // 2, D2Y - 10, "YES (리스트)", 13, WARN, KR, "middle", 600)

# Decision 2 NO (down -> OK scalar terminal)
d.arrow([(CX, D2Y + 34), (CX, 582)], OK, "ok", 1.4)
d.t(CX - 14, 570, "NO (스칼라)", 13, OK, KR, "end", 600)

# 2. Shapes (all Korean text 13px >= 1.41% of 920)
d.box(CX - 184, 96, 368, 40, PAPER2, RULE, 1.0, 20)
d.t(CX, 121, "시작: 99-custom.conf · gce-resolved.conf", 13, INK, KR, "middle", 600)

d.tone(CX - 224, 168, 448, 56, INFO, r=6, op="12", sw=1.1)
d.t(CX, 189, "1  C 로케일 첫 바이트 비교", 13, INFO, KR, "middle", 600)
d.t(CX, 211, "'0'-'9'(48-57) < 'A'-'Z'(65-90) < '_'(95) < 'a'-'z'(97-122)", 11, INK, MONO, "middle")

# Decision 1 Diamond (SINGLE focal ACC)
d.o.append(f'<polygon points="{diamond_pts(CX, D1Y)}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>')
d.t(CX, D1Y + 5, "2  관리자 첫 바이트 > 'g'(103)?", 13, ACC, KR, "middle", 600)

# Trap + Fix Rect
d.tone(CX - 196, 360, 392, 60, BAD, r=6, op="12", sw=1.2)
d.t(CX, 383, "3  99- 먼저 평가 · gce- 가 나중 적용", 13, BAD, KR, "middle", 600)
d.t(CX, 407, "처방: 파일명 접두사를 zz-(122)로 변경", 13, INK, KR, "middle")

# Safe Ordering Rect
d.tone(RX, D1Y - 32, RW, 64, OK, r=6, op="12", sw=1.1)
d.t(RX + RW // 2, D1Y - 6, "관리자 파일 최후순위 확보", 13, OK, KR, "middle", 600)
d.t(RX + RW // 2, D1Y + 18, "zz-custom.conf(122) · 벤더 이후 평가", 13, MUTED, KR, "middle")

# Merge point dot
d.o.append(f'<circle cx="{CX}" cy="456" r="4" fill="{INK}"/>')

# Decision 2 Diamond
d.o.append(f'<polygon points="{diamond_pts(CX, D2Y)}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.1"/>')
d.t(CX, D2Y + 5, "4  누적 리스트 지시어?", 13, INK, KR, "middle", 600)

# Terminal 4a Oval (list empty reset)
d.tone(RX, D2Y - 30, RW, 60, WARN, r=20, op="14", sw=1.2)
d.t(RX + RW // 2, D2Y - 4, "4a  빈 할당 줄 후 새 값 기록", 13, WARN, KR, "middle", 600)
d.t(RX + RW // 2, D2Y + 18, "DNS= · ExecStart= 빈 줄 초기화", 13, INK, KR, "middle")

# Terminal 4b Oval (scalar last-write wins)
d.tone(CX - 180, 584, 360, 56, OK, r=20, op="14", sw=1.2)
d.t(CX, 608, "4b  새 값 단독 기록 · 마지막 값 승", 13, OK, KR, "middle", 600)
d.t(CX, 630, "sysctl.d · systemd 스칼라 지시어", 13, MUTED, KR, "middle")

# Legend (y=660, bottom margin = 704 - 684 = 20 >= 16)
d.legend(660, [
    ("핵심 분기 (focal)", ACC),
    ("바이트 비교", INFO),
    ("순서 역전 함정", BAD),
    ("빈 줄 초기화", WARN),
    ("안전 확정", OK),
])
d.save("01-03.ascii-lex-trap.svg")

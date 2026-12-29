# 사실 출처: BIND 9 ARM (forward first/only, resolver-query-timeout 기본 10000ms, validate-except, dnssec-validation)
# 타입 스펙: type-flowchart
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 구획·부제·범례 한글을 13px 로 렌더하고 마름모 분기를 그린다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def zone(self, x, y, w, h, label):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 3"/>'
        )
        self.t(x + 16, y + 22, label, 13, MUTED, KR, "start", 600)

    def diamond(self, cx, cy, dx, dy, fill, stroke, sw=1.2):
        pts = f"{cx},{cy - dy} {cx + dx},{cy} {cx},{cy + dy} {cx - dx},{cy}"
        self.o.append(
            f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 40


W, H = 960, 568
d = Canvas(
    W,
    H,
    "BIND9 FORWARD · DNSSEC BRANCH",
    "bind9 forward 모드와 사설 존 DNSSEC 검증 분기",
    "흐름 A는 상위 DNS 무응답 시 forward first 는 루트 재귀를 시도해 폐쇄망에서 타임아웃되고, forward only 는 루트 재귀 없이 resolver-query-timeout(기본 10초) 대기 후 실패하는 차이를 보인다. 흐름 B는 사설 존 type forward 응답에 validate-except 가 없으면 SERVFAIL·NXDOMAIN 으로 차단되고 예외 등록 시 정상 응답하는 분기를 보인다.",
    "상위 무응답 시 forward 모드 분기(흐름 A)와 사설 존 전달 응답의 DNSSEC 예외 분기(흐름 B)",
)

# Two separated flowchart zones (4px grid)
Z_Y, Z_H = 96, 400
d.zone(16, Z_Y, 456, Z_H, "흐름 A · 상위 DNS 무응답")
d.zone(488, Z_Y, 456, Z_H, "흐름 B · 사설 존 응답 수신")

# Column centers (4 outcomes, 4px grid)
AX, BX = 244, 716
C1, C2 = 132, 356
C3, C4 = 604, 828
BOX_W = 192

Y_START, H_START = 136, 40
CY_D = 248
Y_ACT, H_ACT = 340, 56
Y_END, H_END = 436, 40

# Connectors drawn first (strictly orthogonal)
# Flow A: Start -> Diamond A1 -> C1/C2
d.arrow([(AX, Y_START + H_START), (AX, CY_D - 36)], MUTED, "ar", sw=1.4)

d.arrow([(AX - 84, CY_D), (C1, CY_D), (C1, Y_ACT - 4)], WARN, "warn", sw=1.5)
d.t(C1 + 12, 312, "first (기본)", 13, WARN, KR, "start")

d.arrow([(AX + 84, CY_D), (C2, CY_D), (C2, Y_ACT - 4)], WARN, "warn", sw=1.5)
d.t(C2 - 12, 312, "only (폐쇄망)", 13, WARN, KR, "end")

# Flow B: Start -> Diamond B1 -> C3/C4
d.arrow([(BX, Y_START + H_START), (BX, CY_D - 36)], MUTED, "ar", sw=1.4)

d.arrow([(BX - 96, CY_D), (C3, CY_D), (C3, Y_ACT - 4)], BAD, "bad", sw=1.5)
d.t(C3 + 12, 312, "없음 (auto)", 13, BAD, KR, "start")

d.arrow([(BX + 96, CY_D), (C4, CY_D), (C4, Y_ACT - 4)], OK, "ok", sw=1.5)
d.t(C4 - 12, 312, "등록 (예외)", 13, OK, KR, "end")

# Action -> End ovals
for cx, c, mk in ((C1, BAD, "bad"), (C2, WARN, "warn"), (C3, BAD, "bad"), (C4, OK, "ok")):
    d.arrow([(cx, Y_ACT + H_ACT), (cx, Y_END - 4)], c, mk, sw=1.4)

# Start ovals (rx=20)
d.box(AX - 160, Y_START, 320, H_START, PAPER2, RULE, 1.1, r=20)
d.t(AX, Y_START + 25, "시작 A: 비권한 질의 무응답", 13, INK, KR, "middle", 600)

d.box(BX - 160, Y_START, 320, H_START, PAPER2, RULE, 1.1, r=20)
d.t(BX, Y_START + 25, "시작 B: 사설 존 응답", 13, INK, KR, "middle", 600)

# Decision diamonds
d.diamond(AX, CY_D, 84, 32, PAPER2, WARN, 1.3)
d.t(AX, CY_D + 5, "A1 forward 모드?", 13, INK, KR, "middle", 600)

d.diamond(BX, CY_D, 96, 32, f"{ACC}16", ACC, 1.5)
d.t(BX, CY_D + 5, "B1 validate-except?", 12, ACC, MONO, "middle", 600)

# Action rectangles (rx=6)
d.tone(C1 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, WARN, r=6, op="12", sw=1.2)
d.t(C1, Y_ACT + 24, "A2a 루트 재귀 시도", 13, INK, KR, "middle", 600)
d.t(C1, Y_ACT + 44, "외부 53 포트 전송", 13, MUTED, KR)

d.tone(C2 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, WARN, r=6, op="12", sw=1.2)
d.t(C2, Y_ACT + 24, "A2b 루트 재귀 생략", 13, INK, KR, "middle", 600)
d.t(C2, Y_ACT + 44, "상위만 대기 (기본 10초)", 13, MUTED, KR)

d.tone(C3 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, BAD, r=6, op="12", sw=1.2)
d.t(C3, Y_ACT + 24, "B2a 루트 위임 검증 실패", 13, INK, KR, "middle", 600)
d.t(C3, Y_ACT + 44, "사설 존 서명 부재", 13, MUTED, KR)

d.tone(C4 - BOX_W // 2, Y_ACT, BOX_W, H_ACT, OK, r=6, op="12", sw=1.2)
d.t(C4, Y_ACT + 24, "B2b DNSSEC 검증 우회", 13, INK, KR, "middle", 600)
d.t(C4, Y_ACT + 44, "validate-except 적용", 13, OK, KR)

# End ovals (rx=20)
d.tone(C1 - BOX_W // 2, Y_END, BOX_W, H_END, BAD, r=20, op="16", sw=1.3)
d.t(C1, Y_END + 25, "폐쇄망 타임아웃", 13, BAD, KR, "middle", 600)

d.tone(C2 - BOX_W // 2, Y_END, BOX_W, H_END, WARN, r=20, op="14", sw=1.2)
d.t(C2, Y_END + 25, "대기 후 실패 반환", 13, WARN, KR, "middle", 600)

d.tone(C3 - BOX_W // 2, Y_END, BOX_W, H_END, BAD, r=20, op="16", sw=1.3)
d.t(C3, Y_END + 25, "SERVFAIL · NXDOMAIN", 12, BAD, MONO, "middle", 600)

d.tone(C4 - BOX_W // 2, Y_END, BOX_W, H_END, OK, r=20, op="16", sw=1.3)
d.t(C4, Y_END + 25, "정상 IP 응답 반환", 13, OK, KR, "middle", 600)

d.legend(516, [
    ("DNSSEC 예외 분기", ACC),
    ("정상 응답", OK),
    ("재귀 생략 · 대기 후 실패", WARN),
    ("타임아웃 · 검증 실패", BAD),
])

d.save("02-01.forward-dnssec-modes.svg")

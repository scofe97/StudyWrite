#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: chrony.conf(5) 4.9 (makestep threshold limit, maxslewrate 기본 83333.333 ppm), chrony 4.9 chrony.conf.example2 (makestep 1.0 3), chronyc(1) 4.9 (makestep 수동 명령)
# 타입 스펙: type-flowchart
"""makestep 1.0 3 설정에서 실제 오프셋(0.12s vs 45.0s)과 갱신 횟수에 따라 slew와 step으로 갈리는 보정 분기 흐름도."""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 656
LEG_Y = 604
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class FlowD(D):
    """dd.py 무수정으로 13px 한글 lead·legend·마름모를 지원하는 순서도 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def diamond(self, cx, cy, rx, ry, label, col, focal=False):
        pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
        self.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
        op = "1C" if focal else "14"
        sw = 1.6 if focal else 1.3
        self.o.append(
            f'<polygon points="{pts}" fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>'
        )
        self.t(cx, cy + 5, label, 13, col if focal else INK, KR, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 28


d = FlowD(
    W,
    H,
    "CHRONY MAKESTEP · SLEW VS STEP FLOWCHART",
    "makestep 1.0 3 기준 slew와 step 보정 갈림길",
    "chronyd가 NTP 서버와 오프셋을 측정한 뒤 makestep 1.0 3 규칙으로 보정 방식을 고르는 순서도. "
    "오차가 1.0초 이하(예: 0.12s)이면 주파수를 미세 증감하는 slew(기본 maxslewrate 83333.333 ppm)로 단조성을 지키며 수렴한다. "
    "오차가 1.0초를 넘고(예: 45.0s) 기동 후 초기 3회 갱신 이내이면 step으로 시계를 즉시 도약시키며 로그·인증서·분산 락 영향에 주의해야 한다. "
    "4회차 이후에는 step이 차단되어 slew로 완만 보정되며 즉시 맞추려면 chronyc makestep 수동 실행이 필요하다.",
    lead="오차 0.12s 는 slew 로 단조성을 지키고, 초기 3회 이내 45.0s 오차만 step 으로 즉시 도약합니다",
)

# ── 좌표 정의 (4px 격자) ────────────────────────────────────────────────────
C1, C2, C3 = 168, 480, 792
BOX_W = 256

D1_CX, D1_CY = 384, 224
D2_CX, D2_CY = 636, 328
DX, DY = 104, 36

START = (204, 96, 360, 52)
Y_ACT, H_ACT = 420, 68
Y_END, H_END = 524, 56

# ── 화살표 (노드보다 먼저 그림, 직각만 사용, 교차 0건) ──────────────────────
# 1: Start -> D1
d.arrow([(D1_CX, START[1] + START[3]), (D1_CX, D1_CY - DY - 2)], INFO, "info", 1.5)
d.t(D1_CX + 12, 174, "1 오차 비교", 13, INFO, KR, "start", 600)

# 2a: D1 left -> Action A (slew 정상)
d.arrow([(D1_CX - DX, D1_CY), (C1, D1_CY), (C1, Y_ACT - 2)], OK, "ok", 1.6)
d.t(C1 + 12, 316, "2a 아니오 · 0.12s", 13, OK, KR, "start", 600)
d.t(C1 + 12, 336, "임계 이하", 13, MUTED, KR, "start")

# 2b: D1 right -> D2 (초기 3회 검사)
d.arrow([(D1_CX + DX, D1_CY), (D2_CX, D1_CY), (D2_CX, D2_CY - DY - 2)], ACC, "acc", 1.6)
d.t(562, D1_CY - 12, "2b 예 · 45.0s", 13, ACC, KR, "middle", 600)

# 3a: D2 left -> Action B (step 도약)
d.arrow([(D2_CX - DX, D2_CY), (C2, D2_CY), (C2, Y_ACT - 2)], WARN, "warn", 1.6)
d.t(C2 - 12, 376, "3a 예 · chronyd 시작 직후", 13, WARN, KR, "end", 600)
d.t(C2 - 12, 396, "1~3회 갱신", 13, MUTED, KR, "end")

# 3b: D2 right -> Action C (4회 이후 slew 강제)
d.arrow([(D2_CX + DX, D2_CY), (C3, D2_CY), (C3, Y_ACT - 2)], INFO, "info", 1.5)
d.t(C3 + 12, 376, "3b 아니오 · 4회+", 13, INFO, KR, "start", 600)
d.t(C3 + 12, 396, "운영 중 변동", 13, MUTED, KR, "start")

# Action -> End
d.arrow([(C1, Y_ACT + H_ACT), (C1, Y_END - 2)], OK, "ok", 1.5)
d.arrow([(C2, Y_ACT + H_ACT), (C2, Y_END - 2)], BAD, "bad", 1.5)
d.arrow([(C3, Y_ACT + H_ACT), (C3, Y_END - 2)], WARN, "warn", 1.5)

# ── 시작 타원 (rx=24) ───────────────────────────────────────────────────────
sx, sy, sw, sh = START
d.o.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="24" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="24" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.3"/>'
)
d.t(D1_CX, sy + 22, "시작: chronyd 오프셋 측정", 13.5, INK, KR, "middle", 600)
d.t(D1_CX, sy + 42, "makestep 1.0 3", 12, INFO, MONO, "middle", 600)

# ── 분기 마름모 2개 (focal = D1 1곳) ────────────────────────────────────────
d.diamond(D1_CX, D1_CY, DX, DY, "|오프셋| > 1.0s?", ACC, focal=True)
d.diamond(D2_CX, D2_CY, DX, DY, "초기 3회 이내?", INFO, focal=False)

# ── 조치 상자 3개 (rx=6) ────────────────────────────────────────────────────
def act_box(cx, title, sub, col):
    x = cx - BOX_W // 2
    d.o.append(f'<rect x="{x}" y="{Y_ACT}" width="{BOX_W}" height="{H_ACT}" rx="6" fill="{PAPER}"/>')
    d.tone(x, Y_ACT, BOX_W, H_ACT, col, r=6, op="14", sw=1.2)
    d.t(cx, Y_ACT + 28, title, 13.5, INK, KR, "middle", 600)
    d.t(cx, Y_ACT + 52, sub, 13, MUTED, KR, "middle")


act_box(C1, "slew 주파수 보정", "최대 83,333 ppm", OK)
act_box(C2, "step 즉시 도약", "시계 +45.0s 점프", WARN)
act_box(C3, "slew 강제 전환", "step 차단 · 완만", INFO)

# ── 결과 타원 3개 (rx=22) ───────────────────────────────────────────────────
def end_oval(cx, title, sub, col, sub_mono=False):
    x = cx - BOX_W // 2
    d.o.append(f'<rect x="{x}" y="{Y_END}" width="{BOX_W}" height="{H_END}" rx="22" fill="{PAPER}"/>')
    d.tone(x, Y_END, BOX_W, H_END, col, r=22, op="16", sw=1.3)
    d.t(cx, Y_END + 24, title, 13, col, KR, "middle", 600)
    d.t(cx, Y_END + 44, sub, 12 if sub_mono else 13, MUTED, MONO if sub_mono else KR, "middle")


end_oval(C1, "단조성 유지 · 안전", "시간 역행 없음", OK)
end_oval(C2, "즉시 수렴 · 점프 주의", "로그 · TLS · 락 영향", BAD)
end_oval(C3, "장시간 수렴 (수동 step)", "chronyc makestep", WARN, sub_mono=True)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("임계 분기 (초점)", ACC),
        ("조건 · 강제 slew", INFO),
        ("slew 안전 수렴", OK),
        ("step · 지연 주의", WARN),
        ("단조성 깨짐 위험", BAD),
    ],
)

out = ASSETS / "06-03.slew-vs-step-convergence.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")

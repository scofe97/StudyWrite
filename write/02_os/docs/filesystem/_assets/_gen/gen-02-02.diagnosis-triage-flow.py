#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — NFSv4.1 open(2) 수십 초 정지 시 tracepoint와 패킷으로 (1) 서버 seqid=2 상태의 낡은 CLOSE(seqid=1) 응답이 OLD_STATEID인지 OK인지, (2) 같은 other의 seqid=2 대기인지, (3) 5초 초과 대기 후 마지막 타 요청 약 5초 뒤 해제되는지를 차례로 판별해 비표준 NAS 결함과 커널 5초 리셋 버그를 확정하는 진단 분기 흐름도. focal 은 마지막 5초 리셋 판별 마름모 1곳.
"""NFSv4.1 open(2) 정지 원인 판별 분기 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class TriageFlow13(D):
    """한글 13px 가독성과 Flowchart 도형 규약(Oval·Rect·Diamond)을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def oval(self, x, y, w, h, title, sub=None, c=INFO, tinted=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{PAPER}"/>')
        if tinted:
            self.tone(x, y, w, h, c, r=20, op="14", sw=1.2)
            tc = c
        else:
            self.box(x, y, w, h, PAPER2, c, 1.1, r=20)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, 13 if tf == KR else 12, tc, tf, "middle", 700)
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 12, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13 if tf == KR else 12, tc, tf, "middle", 700)

    def step(self, x, y, w, h, title, sub=None, c=INFO, tinted=False):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if tinted:
            self.tone(x, y, w, h, c, r=6, op="14", sw=1.2)
            tc = c
        else:
            self.box(x, y, w, h, PAPER2, c, 1.0, r=6)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, 13 if tf == KR else 12, tc, tf, "middle", 600)
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 12, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, 13 if tf == KR else 12, tc, tf, "middle", 600)

    def diamond(self, cx, cy, hw, hh, line1, line2=None, line3=None, c=INFO, focal=False):
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        if focal:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
            self.o.append(f'<polygon points="{pts}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.6"/>')
            tc = ACC
        else:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.1"/>')
            tc = INK
        if line3:
            f1 = KR if _has_kr(line1) else MONO
            f2 = KR if _has_kr(line2) else MONO
            f3 = KR if _has_kr(line3) else MONO
            self.t(cx, cy - 14, line1, 13 if f1 == KR else 12, tc, f1, "middle", 700)
            self.t(cx, cy + 5, line2, 13 if f2 == KR else 12, MUTED if not focal else INK, f2, "middle", 600)
            self.t(cx, cy + 24, line3, 13 if f3 == KR else 12, MUTED if not focal else INK, f3, "middle", 500)
        elif line2:
            f1 = KR if _has_kr(line1) else MONO
            f2 = KR if _has_kr(line2) else MONO
            self.t(cx, cy - 4, line1, 13 if f1 == KR else 12, tc, f1, "middle", 700)
            self.t(cx, cy + 16, line2, 13 if f2 == KR else 12, MUTED if not focal else INK, f2, "middle", 500)
        else:
            self.t(cx, cy + 5, line1, 13, tc, KR, "middle", 700)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 828
assert W % 4 == 0 and H % 4 == 0

CX = 288       # 주 판별 세로 축
HW = 188       # 마름모 반폭 (100..476)
RX = 612       # 우측 종료 분기 시작 x (폭 248 -> 612..860, 수평 화살표 134px)
RW = 248

d = TriageFlow13(
    W,
    H,
    "FLOWCHART · 02-02 §4",
    "NFSv4.1 open(2) 정지 원인 판별 흐름",
    "같은 노드에서 open(2)이 수십 초 정지했을 때 tracepoint와 패킷으로 (1) 서버 seqid=2 상태의 낡은 CLOSE(seqid=1) 응답이 OLD_STATEID인지 OK인지, (2) 같은 other의 seqid=2 대기인지, (3) 5초 초과 대기 후 마지막 타 요청 약 5초 뒤 해제되는지를 순서대로 판별해 비표준 NAS 결함과 커널 5초 리셋 버그를 확정하는 분기 흐름도.",
    lead="시작: 같은 노드 open(2) 수십 초 정지 시 tracepoint·패킷 확보 후 3단계 판별",
)

# ── 1. 직각 화살표 (도형보다 먼저 그려 z-order 확보; 세로 38px >= 134/4) ────
# Start Oval (y=96..136) -> Diamond 1 (cy=232, hh=56 -> top=176, bot=288, hw=188 -> R=476)
d.arrow([(CX, 136), (CX, 174)], INFO, m="info", sw=1.5)

# Diamond 1 -> Right (OLD_STATEID 거절) -> OK End Oval (y=208..256)
d.arrow([(476, 232), (610, 232)], OK, m="ok", sw=1.5)
d.t(544, 218, "OLD_STATEID", 12, OK, MONO, "middle", 700)

# Diamond 1 -> Down (OK 수락) -> Step NAS 결함 (y=328..376)
d.arrow([(CX, 288), (CX, 326)], BAD, m="bad", sw=1.5)
d.t(CX + 16, 312, "OK 수락", 13, BAD, KR, "start", 700)

# Step NAS 결함 (bot=376) -> Diamond 2 (cy=460, hh=44 -> top=416, bot=504, hw=188 -> R=476)
d.arrow([(CX, 376), (CX, 414)], INFO, m="info", sw=1.5)

# Diamond 2 -> Right (아니오) -> Info End Oval (y=436..484)
d.arrow([(476, 460), (610, 460)], INFO, m="info", sw=1.5)
d.t(544, 446, "아니오", 13, INFO, KR, "middle", 700)

# Diamond 2 -> Down (예) -> Focal Diamond 3 (cy=600, hh=56 -> top=544, bot=656, hw=188 -> R=476)
d.arrow([(CX, 504), (CX, 542)], ACC, m="acc", sw=1.6)
d.t(CX + 16, 528, "예", 13, ACC, KR, "start", 700)

# Focal Diamond 3 -> Right (아니오) -> Warn End Oval (y=576..624)
d.arrow([(476, 600), (610, 600)], WARN, m="warn", sw=1.5)
d.t(544, 586, "아니오", 13, WARN, KR, "middle", 700)

# Focal Diamond 3 -> Down (예) -> Bad End Oval (y=696..748)
d.arrow([(CX, 656), (CX, 694)], BAD, m="bad", sw=1.6)
d.t(CX + 16, 680, "예", 13, BAD, KR, "start", 700)

# ── 2. 도형 배치 ───────────────────────────────────────────────────────────
# Start Oval
d.oval(148, 96, 280, 40, "open(2) 수십 초 정지", c=INFO)

# Diamond 1: 서버 seqid=2 상태의 낡은 CLOSE(seqid=1) 응답?
d.diamond(CX, 232, HW, 56, "1. 서버 seqid=2 상태", "낡은 CLOSE(seqid=1)", "서버 응답?", c=WARN)
d.oval(RX, 208, RW, 48, "표준 검증 정상", "다른 병목 점검", c=OK, tinted=True)

# Step: 비표준 NAS 결함
d.step(160, 328, 256, 48, "비표준 NAS 결함", "낡은 CLOSE 수락", c=BAD, tinted=True)

# Diamond 2: 같은 other seqid=2 대기?
d.diamond(CX, 460, HW, 44, "2. 같은 other", "seqid=2 대기?", c=INFO)
d.oval(RX, 436, RW, 48, "다른 원인 점검", "경합 패턴 불일치", c=INFO, tinted=True)

# Focal Diamond 3: 5초 초과 대기 후 마지막 타 요청 약 5초 뒤 해제?
d.diamond(CX, 600, HW, 56, "3. 5초 초과 대기 후", "마지막 타 요청", "약 5초 뒤 해제?", c=ACC, focal=True)
d.oval(RX, 576, RW, 48, "다른 지연 점검", "리셋 패턴 불일치", c=WARN, tinted=True)

# Final Confirmed Oval
d.oval(144, 696, 288, 52, "커널 리셋 버그 확정", "NAS·커널·락 대응", c=BAD, tinted=True)

# ── 3. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 780
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("판별 단계 · 분기", INFO),
        ("표준 서버 정상", OK),
        ("조건 확인 · 타 지연", WARN),
        ("리셋 판정 (강조)", ACC),
        ("NAS 결함 · 버그 확정", BAD),
    ],
)

out = d.save("02-02.diagnosis-triage-flow.svg")
print("saved:", out)

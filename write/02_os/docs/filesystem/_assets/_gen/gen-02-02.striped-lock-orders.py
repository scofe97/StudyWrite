#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 요청 A가 파일 F를 연 상태에서 같은 자격 단일 JVM 전제를 확인한 뒤 경로 해시 기반 1,024개 ReentrantLock으로 open()·close()를 직렬화할 때 가능한 두 실행 순서(순서 1: B open 먼저·A 대기 vs 순서 2: A close 먼저·B 대기)가 모두 낡은 CLOSE를 차단함을 보이는 흐름도. focal 은 락 선점 분기 마름모 1곳.
"""경로별 Striped Lock 직렬화 시 가능한 두 실행 순서 흐름도 생성기.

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


class Flow13(D):
    """한글 13px 가독성과 Flowchart 도형 규약(Oval·Rect·Diamond·Merge Dot)을 지키는 서브클래스."""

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

    def diamond(self, cx, cy, hw, hh, line1, line2=None, c=INFO, focal=False):
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        if focal:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
            self.o.append(f'<polygon points="{pts}" fill="{ACC}18" stroke="{ACC}" stroke-width="1.6"/>')
            tc = ACC
        else:
            self.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.1"/>')
            tc = INK
        if line2:
            self.t(cx, cy - 4, line1, 13, tc, KR, "middle", 700)
            sf = KR if _has_kr(line2) else MONO
            self.t(cx, cy + 16, line2, 13 if sf == KR else 12, MUTED if not focal else INK, sf, "middle", 500)
        else:
            self.t(cx, cy + 5, line1, 13, tc, KR, "middle", 700)

    def dot(self, cx, cy, c=MUTED):
        self.o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{c}"/>')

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
W, H = 960, 836
assert W % 4 == 0 and H % 4 == 0

CX = 384      # 주 세로 축
LA = 160      # 순서 1 (B open 먼저) 중심 x
LB = 608      # 순서 2 (A close 먼저) 중심 x

d = Flow13(
    W,
    H,
    "FLOWCHART · 02-02 §4",
    "경로별 Striped Lock 직렬화의 두 실행 순서",
    "요청 A가 파일 F를 연 상태에서 같은 자격 단일 JVM 전제를 확인한 뒤 경로 해시 기반 1,024개 ReentrantLock으로 open()·close()를 직렬화하면, 순서 1(B open 먼저·A 대기)과 순서 2(A close 먼저·B 대기) 어느 쪽도 낡은 CLOSE를 차단하는 흐름도.",
    lead="시작: 요청 A가 파일 F(X, seqid=1)를 연 상태에서 A close()와 B open()이 락을 두고 경합",
)

# ── 1. 직각 화살표 (도형보다 먼저 그려 z-order 확보) ───────────────────────
# Start Oval (y=96..136) -> Diamond 1 (cy=204, hw=144, hh=36 -> top=168, bot=240, R=528)
d.arrow([(CX, 136), (CX, 166)], INFO, m="info", sw=1.5)

# Diamond 1 (아니오) -> 우측 BAD Oval (x=624..872, y=180..228)
d.arrow([(528, 204), (622, 204)], BAD, m="bad", sw=1.5)
d.t(576, 192, "아니오", 13, BAD, KR, "middle", 700)

# Diamond 1 (예) -> Step 1 스트라이프 락 선택 (y=272..320)
d.arrow([(CX, 240), (CX, 270)], INFO, m="info", sw=1.5)
d.t(CX + 16, 260, "예", 13, INFO, KR, "start", 700)

# Step 1 (y=320) -> Focal Diamond 2 먼저 락 획득? (cy=384, hw=132, hh=32 -> top=352, bot=416, L=252, R=516)
d.arrow([(CX, 320), (CX, 350)], ACC, m="acc", sw=1.6)

# Focal Diamond 2 -> 좌측 순서 1 (x=160, y=436, 516, 596 각 h=52, gap=28)
d.arrow([(252, 384), (LA, 384), (LA, 434)], INFO, m="info", sw=1.5)
d.t(LA - 12, 370, "순서 1 · B open", 13, INFO, KR, "start", 700)

d.arrow([(LA, 488), (LA, 514)], INFO, m="info", sw=1.5)
d.arrow([(LA, 568), (LA, 594)], OK, m="ok", sw=1.5)

# Focal Diamond 2 -> 우측 순서 2 (x=608, y=436, 516, 596 각 h=52, gap=28)
d.arrow([(516, 384), (LB, 384), (LB, 434)], WARN, m="warn", sw=1.5)
d.t(LB + 12, 370, "순서 2 · A close", 13, WARN, KR, "end", 700)

d.arrow([(LB, 488), (LB, 514)], WARN, m="warn", sw=1.5)
d.arrow([(LB, 568), (LB, 594)], OK, m="ok", sw=1.5)

# 두 순서 하단 (y=648) -> Merge Dot (cx=384, cy=676) -> End Oval (y=708..756)
d.path(f"M {LA} 648 L {LA} 676 L {CX - 4} 676", MUTED, 1.3)
d.path(f"M {LB} 648 L {LB} 676 L {CX + 4} 676", MUTED, 1.3)
d.arrow([(CX, 680), (CX, 706)], OK, m="ok", sw=1.6)

# ── 2. 도형 배치 ───────────────────────────────────────────────────────────
d.oval(244, 96, 280, 40, "시작: A 열림 (X, 1)", c=INFO)

d.diamond(CX, 204, 144, 36, "같은 자격", "단일 JVM?", c=WARN)
d.oval(624, 180, 248, 48, "단일 JVM 락 무효", "같은 X 경합 잔존", c=BAD, tinted=True)

d.step(248, 272, 272, 48, "스트라이프 락 선택", "1,024개 해시 배정", c=INFO)

d.diamond(CX, 384, 132, 32, "먼저 락 획득?", c=ACC, focal=True)

# 순서 1 (좌측, x=48..272, w=224, cx=160)
d.step(48, 436, 224, 52, "1-1 B: OPEN 완료", "상대 A 대기·seqid=2", c=INFO)
d.step(48, 516, 224, 52, "1-2 커널 열린 수=2", "응답 즉시 반영", c=INFO)
d.step(48, 596, 224, 52, "1-3 A: close()", "CLOSE 미발신", c=OK, tinted=True)

# 순서 2 (우측, x=496..720, w=224, cx=608)
d.step(496, 436, 224, 52, "2-1 A: CLOSE 완료", "상대 B 대기·seqid=1", c=WARN)
d.step(496, 516, 224, 52, "2-2 커널 파일 닫힘", "열린 수=0 · X 삭제", c=WARN)
d.step(496, 596, 224, 52, "2-3 B: OPEN 완료", "새 Y · seqid=1", c=OK, tinted=True)

d.dot(CX, 676, MUTED)
d.oval(244, 708, 280, 48, "낡은 CLOSE 차단", "read()는 락 밖", c=OK, tinted=True)

# ── 3. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 788
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("순서 1 · 락 배정", INFO),
        ("전제 · 순서 2", WARN),
        ("선점 분기 (강조)", ACC),
        ("안전 종료", OK),
        ("단일 JVM 외 무효", BAD),
    ],
)

out = d.save("02-02.striped-lock-orders.svg")
print("saved:", out)

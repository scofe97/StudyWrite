#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence — 요청 A·B와 타 요청, 노드 커널(NFSv4.1), NAS·nfsd 3레인에서 A OPEN(seqid=1)과 B OPEN(seqid=2) 중 A의 낡은 CLOSE(seqid=1)가 나가고 B 응답이 CLOSE 응답보다 먼저 도착하지만 반영은 뒤로 밀린 뒤, ALT 분기에서 표준 nfsd(OLD_STATEID 거절→B 응답 반영 종료)와 비표준 NAS(OK·seqid=3 삭제→뒤늦은 B 응답 5*HZ 대기 및 패치 전 커널의 타 요청 리셋)가 갈리는 시퀀스 도식. focal 은 비표준 NAS 분기의 5*HZ 대기 루프 1곳.
"""NFSv4.1 OPEN-CLOSE 교차 경합 및 표준 nfsd 대조 시퀀스 도식 생성기.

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


class Seq13(D):
    """한글 13px 가독성과 Sequence 규약(Lifeline·Activation·ALT Frame)을 지키는 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )
        self.LX = {}
        self.lane_top = 0

    def lanes(self, specs, y0=100, lane_w=204):
        for nm, sub, cx in specs:
            self.LX[nm] = cx
            self.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0, r=6)
            tf = KR if _has_kr(nm) else MONO
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y0 + 21, nm, 13 if tf == KR else 12, INK, tf, "middle", 700)
            self.t(cx, y0 + 40, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        self.lane_top = y0 + 48

    def rails(self, ybot):
        for cx in self.LX.values():
            self.line(cx, self.lane_top + 4, cx, ybot, f"{INK}33", 1.0, "3 3")

    def act(self, lane, y1, y2, c=MUTED):
        cx = self.LX[lane]
        self.o.append(
            f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}12" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d_dir} {y} L {x2 - 10 * d_dir} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        lf = KR if _has_kr(label) else MONO
        self.t(mx, y - 10, label, 13 if lf == KR else 12, c, lf, "middle", 700)
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(mx, y + 18, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)

    def self_loop(self, lane, label, y, c=ACC, mk="acc", sub=None):
        cx = self.LX[lane]
        self.path(
            f"M {cx + 6} {y - 12} L {cx + 56} {y - 12} L {cx + 56} {y + 12} L {cx + 8} {y + 12}",
            c,
            1.6,
            m=mk,
        )
        lf = KR if _has_kr(label) else MONO
        self.t(cx + 68, y - 4, label, 13 if lf == KR else 12, c, lf, "start", 700)
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx + 68, y + 16, sub, 13 if sf == KR else 11, MUTED, sf, "start", 400)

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
W, H = 960, 864
assert W % 4 == 0 and H % 4 == 0

d = Seq13(
    W,
    H,
    "SEQUENCE · 02-02 §2",
    "낡은 CLOSE 와 비표준 NAS 가 만드는 OPEN 경합",
    "요청 A·B와 타 요청, 노드 커널(NFSv4.1), NAS·nfsd 3레인에서 A OPEN(seqid=1)과 B OPEN(seqid=2) 중 A의 낡은 CLOSE(seqid=1)가 나가고 B 응답이 CLOSE 응답보다 먼저 도착하지만 커널 반영은 뒤로 밀린다. ALT 상단의 표준 nfsd는 OLD_STATEID로 거절해 B 응답을 정상 반영하고, ALT 하단의 비표준 NAS만 OK(seqid=3)로 삭제해 5*HZ 대기 및 패치 전 커널의 타 요청 리셋에 빠진다.",
    lead="시작: 같은 파일 F에 요청 A와 B가 몇 ms 간격으로 open()·close()를 교차 호출하는 순서",
)

# ── 1. 레인 · 라이프라인 (z-order: rails → ALT frame → activations → arrows) ─
L1 = "요청 A·B"
L2 = "노드 커널"
L3 = "NAS · nfsd"
d.lanes(
    [
        (L1, "JVM · 타 요청", 160),
        (L2, "NFSv4.1", 480),
        (L3, "stateid X", 800),
    ],
    y0=100,
    lane_w=204,
)
d.rails(800)

# ── 2. ALT Combined Fragment (전체 3레인 폭 888 >= 760 -> shape_overlaps 안전) ─
ALT_X, ALT_Y, ALT_W, ALT_H = 36, 444, 888, 344
ALT_DIV = 564
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_Y}" width="{ALT_W}" height="{ALT_H}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_Y}" width="44" height="16" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(ALT_X + 22, ALT_Y + 12, "ALT", 8, MUTED, MONO, "middle", 700)
d.line(ALT_X + 8, ALT_DIV, ALT_X + ALT_W - 8, ALT_DIV, f"{INK}33", 0.9, "4 3")

# Guard 라벨 (L1=160 오른쪽 x=184에 배치해 라이프라인 교차 0건)
d.t(184, ALT_Y + 20, "[표준 nfsd]", 13, OK, KR, "start", 700)
d.t(184, ALT_DIV + 22, "[비표준 NAS]", 13, BAD, KR, "start", 700)

# ── 3. Activation Bars (ALT 경계 밖·안으로 분리) ───────────────────────────
d.act(L2, 168, 424, INFO)
d.act(L3, 196, 424, INFO)
d.act(L2, 476, 548, OK)
d.act(L2, 600, 772, ACC)

# ── 4. 시간순 메시지 교환 (공통 구간 1~5) ───────────────────────────────────
# 1~2: A OPEN -> OK seqid=1
d.msg(L1, L2, "1 A: open()", 176, INFO, mk="info")
d.msg(L2, L3, "OPEN (A)", 200, INFO, mk="info")
d.msg(L3, L2, "2 OK seqid=1", 232, OK, mk="ok", dash="4 3", sub="열린 수=1")

# 3: B OPEN 전송
d.msg(L1, L2, "3 B: open()", 272, INFO, mk="info")
d.msg(L2, L3, "OPEN (B)", 296, INFO, mk="info", sub="서버 seqid=2")

# 4: A CLOSE(seqid=1) — B 미반영으로 마지막 오판
d.msg(L1, L2, "4 A: close()", 336, WARN, mk="warn")
d.msg(L2, L3, "CLOSE seqid=1", 356, WARN, mk="warn")

# 5: B OPEN 응답이 CLOSE 응답보다 먼저 도착 (단 커널 반영은 뒤)
d.msg(L3, L2, "5 B응답 seqid=2", 400, INFO, mk="info", dash="4 3", sub="먼저 도착·반영은 뒤")

# ── 5. ALT 상단 [표준 nfsd] (6a~7a) ─────────────────────────────────────────
d.msg(L3, L2, "6a OLD_STATEID", 488, OK, mk="ok", dash="4 3", sub="열림 유지")
d.self_loop(L2, "7a B 응답 반영", 532, OK, mk="ok", sub="정상 종료")

# ── 6. ALT 하단 [비표준 NAS] (6b~9b) ────────────────────────────────────────
d.msg(L3, L2, "6b OK seqid=3", 612, BAD, mk="bad", dash="4 3", sub="X 삭제·닫힘")
d.self_loop(L2, "7b B 뒤늦게 반영", 664, WARN, mk="warn", sub="닫힘·1 기대")
d.self_loop(L2, "8b 5*HZ 대기", 716, ACC, mk="acc", sub="seqid=1 대기")
d.msg(L1, L2, "9b 타 요청 깨움", 760, BAD, mk="bad", sub="패치 전: 5*HZ 리셋")

# ── 7. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 816
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("OPEN 요청 · 도착", INFO),
        ("표준 거절 · 정상", OK),
        ("낡은 CLOSE · 교차", WARN),
        ("비표준 수락 · 리셋", BAD),
        ("5*HZ 대기 (강조)", ACC),
    ],
)

out = d.save("02-02.open-close-race-sequence.svg")
print("saved:", out)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state — Istio mTLS 무중단 전환 수명주기(PERMISSIVE → 평문 감사 가드[focal] → Namespace STRICT → 예외 포트 격리/실패 롤백 → 메시 전역 STRICT)
"""PERMISSIVE 에서 STRICT mTLS 로 무중단 전환하는 수명주기 상태 전이도 생성기.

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


class D13(D):
    """W=1000 에서 한글 13px 가독성(kr-ratio >= 1.3%)을 확보하는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += 36 + int(tw)


W, H = 1000, 560
assert W % 4 == 0 and H % 4 == 0

SY = 184
TOP_Y, TOP_H = 136, 96  # 136..232
BOT_Y, BOT_H = 332, 92  # 332..424
LEG_Y = 512
assert H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "STATE · ZERO-DOWNTIME MTLS MIGRATION LIFECYCLE",
    "PERMISSIVE에서 STRICT mTLS로의 무중단 전환 상태 전이",
    "초기 PERMISSIVE 상태에서 1 감사 단계로 평문 트래픽 감사(reporter=destination 기준 비mTLS 0건 가드)를 수행한다. "
    "평문 발신자가 남아 있으면 2b 경로로 예외 격리·주입(portLevelMtls 타깃 포트 지정 또는 비메시 발신자 사이드카 주입)을 마친 뒤 2c 재감사한다. "
    "평문이 0건이면 2a 경로로 네임스페이스 STRICT 로 잠그고, 연결 reset 이나 503 장애가 나면 3a 실패 롤백을 거쳐 3b 경로로 PERMISSIVE 로 복귀해 원인을 격리한다. "
    "모든 네임스페이스 검증이 끝나면 3 경로로 istio-system 에 메시 전역 STRICT 를 적용해 전환을 완료한다.",
    lead="평문 트래픽 0건 가드를 통과한 네임스페이스부터 잠그고, 예외 격리와 롤백 경로를 열어 무중단으로 전환합니다",
)

# ── 1. 전이 화살표 먼저 그림 (z-order 규칙, 대각선 금지) ────────────────────
# 시작 점 -> S1
d.o.append(f'<circle cx="16" cy="{SY}" r="6" fill="{INK}"/>')
d.arrow([(22, SY), (50, SY)], INFO, "info", 1.5)

# S1 (52..216, w=164) -> S2 (280..464, w=184) [gap=64]
d.arrow([(216, SY), (276, SY)], INFO, "info", 1.5)
d.t(246, SY - 14, "1 감사", 13, INFO, KR, "middle", 600)

# S2 (280..464) -> S3 (544..708, w=164) [gap=80]
d.arrow([(464, SY), (540, SY)], OK, "ok", 1.5)
d.t(502, SY - 14, "2a 0건", 13, OK, KR, "middle", 600)
d.t(502, SY + 22, "[통과]", 13, MUTED, KR, "middle", 400)

# S3 (544..708) -> S4 (788..936, w=148) [gap=80]
d.arrow([(708, SY), (784, SY)], OK, "ok", 1.5)
d.t(746, SY - 14, "3 전체 NS", 13, OK, KR, "middle", 600)
d.t(746, SY + 22, "[완료]", 13, MUTED, KR, "middle", 400)

# S4 -> 종료 점 (ringed dot)
d.arrow([(936, SY), (964, SY)], OK, "ok", 1.5)
d.o.append(f'<circle cx="976" cy="{SY}" r="8" fill="none" stroke="{OK}" stroke-width="1.4"/>')
d.o.append(f'<circle cx="976" cy="{SY}" r="5" fill="{OK}"/>')

# S2 -> S5 (평문 잔존 -> 예외 격리 · 주입)
d.arrow([(408, TOP_Y + TOP_H), (408, BOT_Y - 4)], WARN, "warn", 1.5)
d.t(420, 286, "2b [평문 잔존]", 13, WARN, KR, "start", 600)

# S5 -> S2 (격리·주입 후 재감사)
d.arrow([(336, BOT_Y), (336, TOP_Y + TOP_H + 4)], INFO, "info", 1.5)
d.t(324, 286, "2c 재감사", 13, INFO, KR, "end", 600)

# S3 -> S6 (reset·503 장애 -> 실패 롤백)
d.arrow([(626, TOP_Y + TOP_H), (626, BOT_Y - 4)], BAD, "bad", 1.5)
d.t(638, 286, "3a [reset · 503]", 13, BAD, KR, "start", 600)

# S6 -> S1 (롤백 복귀 경로: S6 하단 -> y=464 -> S1 하단)
d.arrow([(626, BOT_Y + BOT_H), (626, 464), (134, 464), (134, TOP_Y + TOP_H + 4)], BAD, "bad", 1.4, "5 4")
d.t(380, 488, "3b 원인 격리 후 재전환", 13, BAD, KR, "middle", 600)

# ── 2. 상단 주 상태 레일 (S1~S4, S2 유일 focal ACC) ─────────────────────────
# S1: PERMISSIVE (기본)
d.tone(52, TOP_Y, 164, TOP_H, INFO, r=8, op="14", sw=1.3)
d.t(134, TOP_Y + 28, "PERMISSIVE (기본)", 14, INFO, KR, "middle", 700)
d.t(134, TOP_Y + 54, "자동 mTLS 활성화", 13, INK, KR, "middle", 500)
d.t(134, TOP_Y + 78, "평문 공존 허용", 13, MUTED, KR, "middle", 400)

# S2: 평문 트래픽 감사 (FOCAL 1곳)
d.tone(280, TOP_Y, 184, TOP_H, ACC, r=8, op="1A", sw=1.6)
d.t(372, TOP_Y + 28, "평문 트래픽 감사", 14, ACC, KR, "middle", 700)
d.t(372, TOP_Y + 54, 'reporter="destination"', 12, INK, MONO, "middle", 500)
d.t(372, TOP_Y + 78, "non-mTLS == 0", 12, MUTED, MONO, "middle", 500)

# S3: Namespace STRICT
d.tone(544, TOP_Y, 164, TOP_H, OK, r=8, op="14", sw=1.3)
d.t(626, TOP_Y + 28, "Namespace STRICT", 13, OK, MONO, "middle", 700)
d.t(626, TOP_Y + 54, "네임스페이스 잠금", 13, INK, KR, "middle", 500)
d.t(626, TOP_Y + 78, "비메시 평문 차단", 13, MUTED, KR, "middle", 400)

# S4: 메시 전역 STRICT
d.tone(788, TOP_Y, 148, TOP_H, OK, r=8, op="14", sw=1.3)
d.t(862, TOP_Y + 28, "메시 전역 STRICT", 13, OK, KR, "middle", 700)
d.t(862, TOP_Y + 54, "istio-system", 12, INK, MONO, "middle", 500)
d.t(862, TOP_Y + 78, "전역 mTLS 강제", 13, MUTED, KR, "middle", 400)

# ── 3. 하단 예외·롤백 대역 (S5, S6) ─────────────────────────────────────────
# S5: 예외 격리 · 주입
d.tone(280, BOT_Y, 184, BOT_H, WARN, r=8, op="14", sw=1.3)
d.t(372, BOT_Y + 28, "예외 격리 · 주입", 14, WARN, KR, "middle", 700)
d.t(372, BOT_Y + 54, "portLevelMtls 예외", 13, INK, KR, "middle", 500)
d.t(372, BOT_Y + 76, "또는 발신 사이드카 주입", 13, MUTED, KR, "middle", 400)

# S6: 실패 롤백
d.tone(544, BOT_Y, 164, BOT_H, BAD, r=8, op="14", sw=1.3)
d.t(626, BOT_Y + 28, "실패 롤백", 14, BAD, KR, "middle", 700)
d.t(626, BOT_Y + 54, "PERMISSIVE 복귀", 13, INK, KR, "middle", 500)
d.t(626, BOT_Y + 76, "xDS 전파 후 해소", 13, MUTED, KR, "middle", 400)

# ── 4. 범례 ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("초기 · 재감사", INFO),
        ("평문 감사 가드 (초점)", ACC),
        ("예외 격리 · 주입", WARN),
        ("STRICT 전환 완료", OK),
        ("장애 롤백", BAD),
    ],
)

out = ASSETS / "05-01.mtls-migration-state.svg"
d.save(str(out))
print(f"wrote {out.name}")

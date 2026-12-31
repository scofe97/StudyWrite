#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 5280 §5.1.2.5(nextUpdate)·§6.3(CRL 검증), OpenSSL 3.6.4 openssl-verify(1)·X509_STORE_CTX_get_error(3) 실측(error 3·12·23·25·26)
# 타입 스펙: type-flowchart
"""openssl verify에서 체인·용도 검사 뒤 -crl_check, nextUpdate 만료, 리프 serial 폐기 대조, -crl_check_all 상위 CA CRL 검사의 분기 경로를 보인다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class FlowChartD(D):
    """dd.py 무수정으로 마름모 분기와 13px 한글 lead·legend를 그리는 플로우차트 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def diamond(self, cx, cy, dx, dy, fill, stroke, sw=1.3):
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
            x += int(tw) + 36


W, H = 944, 816
LEG_Y = 768
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = FlowChartD(
    W,
    H,
    "OPENSSL VERIFY · CRL REVOCATION DECISION TREE",
    "openssl verify 체인·CRL 폐기 판정 분기",
    "openssl verify 실행 시 먼저 인증 경로를 만들고 pathlen·purpose를 검사해 위반이면 error 25·26으로 거부한다(1). "
    "서명과 유효 기간 검사는 폐기 검사 뒤에 수행한다. "
    "-crl_check 또는 -crl_check_all 옵션이 없으면 폐기된 인증서도 OK로 통과한다(2). "
    "-crl_check 지정 시 CRL의 존재와 nextUpdate 만료를 검사하며 누락·만료면 error 3·12로 실패한다(3). "
    "유효한 CRL에서 리프 일련번호(1001)가 Revoked면 error 23으로 차단하고(4), "
    "Valid(1003)이면 -crl_check_all 여부에 따라 리프만 통과시키거나(5) 상위 root.crl까지 대조해 최종 통과한다(6).",
    lead="폐기 검사 옵션이 없으면 폐기 검증이 생략되며, 지정 후에는 CRL nextUpdate 만료와 상위 CA CRL 누락이 실패 분기를 가릅니다",
)

# Spine & right outcome column (4px grid; max horizontal arrow 160px -> min vertical >= 40px)
SX = 248        # 메인 판정 축 x
OUT_X = 532     # 우측 종료 타원 시작 x (max h-arrow = 532 - 372 = 160px -> 1/4 = 40px)
OUT_W = 380     # 우측 종료 타원 폭 (끝 912)
OUT_CX = OUT_X + OUT_W // 2  # 722

# Vertical coordinates (all vertical arrows >= 44px)
Y_START, H_START = 96, 36       # 96..132
Y_S1, H_S1 = 176, 48            # 176..224 (gap 44)
CY_D2 = 300                     # top 268, bot 332 (gap 44, dy=32)
CY_D3 = 412                     # top 376, bot 448 (gap 44, dy=36)
CY_D4 = 528                     # top 492, bot 564 (gap 44, dy=36)
CY_D5 = 640                     # top 608, bot 672 (gap 44, dy=32)
Y_END_L, H_END_L = 712, 36      # 712..748 (gap 40)

# ── Arrows drawn FIRST (strictly orthogonal) ───────────────────────────────
# Start -> S1 (44px)
d.arrow([(SX, Y_START + H_START), (SX, Y_S1)], INFO, "info", 1.4)

# S1 -> right fail (error 25·26, 136px)
d.arrow([(SX + 148, Y_S1 + 24), (OUT_X, Y_S1 + 24)], BAD, "bad", 1.5)
d.t((SX + 148 + OUT_X) // 2, Y_S1 + 10, "위반", 13, BAD, KR, "middle", 600)

# S1 -> D2 (44px)
d.arrow([(SX, Y_S1 + H_S1), (SX, CY_D2 - 32)], INFO, "info", 1.4)
d.t(SX + 16, 250, "통과", 13, INFO, KR, "start", 600)

# D2 -> right (미지정 -> 폐기 미검사 OK, 160px)
d.arrow([(SX + 124, CY_D2), (OUT_X, CY_D2)], WARN, "warn", 1.5)
d.t((SX + 124 + OUT_X) // 2, CY_D2 - 12, "미지정", 13, WARN, KR, "middle", 600)

# D2 -> D3 (지정, 44px)
d.arrow([(SX, CY_D2 + 32), (SX, CY_D3 - 36)], ACC, "acc", 1.6)
d.t(SX + 16, 358, "지정", 13, ACC, KR, "start", 600)

# D3 -> right (만료·누락 -> error 12·3, 148px)
d.arrow([(SX + 136, CY_D3), (OUT_X, CY_D3)], BAD, "bad", 1.5)
d.t((SX + 136 + OUT_X) // 2, CY_D3 - 12, "만료 · 누락", 13, BAD, KR, "middle", 600)

# D3 -> D4 (유효, 44px)
d.arrow([(SX, CY_D3 + 36), (SX, CY_D4 - 36)], INFO, "info", 1.4)
d.t(SX + 16, 474, "유효", 13, INFO, KR, "start", 600)

# D4 -> right (Revoked 1001 -> error 23, 152px)
d.arrow([(SX + 132, CY_D4), (OUT_X, CY_D4)], BAD, "bad", 1.5)
d.t((SX + 132 + OUT_X) // 2, CY_D4 - 12, "Revoked (1001)", 12, BAD, MONO, "middle", 600)

# D4 -> D5 (Valid 1003, 44px)
d.arrow([(SX, CY_D4 + 36), (SX, CY_D5 - 32)], OK, "ok", 1.4)
d.t(SX + 16, 590, "Valid (1003)", 12, OK, MONO, "start", 600)

# D5 -> right S6 (지정 -> 상위 CA CRL 대조, 80px)
S6_X, S6_W = 452, 232  # 452..684
END_R_X, END_R_W = 748, 164  # 748..912 (64px arrow)
d.arrow([(SX + 124, CY_D5), (S6_X, CY_D5)], OK, "ok", 1.5)
d.t((SX + 124 + S6_X) // 2, CY_D5 - 12, "지정", 13, OK, KR, "middle", 600)

# S6 -> right End oval (전체 체인 OK, 64px)
d.arrow([(S6_X + S6_W, CY_D5), (END_R_X, CY_D5)], OK, "ok", 1.5)
d.t((S6_X + S6_W + END_R_X) // 2, CY_D5 - 12, "통과", 13, OK, KR, "middle", 600)

# D5 -> down End oval (미지정 -> 리프 통과 OK, 40px)
d.arrow([(SX, CY_D5 + 32), (SX, Y_END_L)], OK, "ok", 1.5)
d.t(SX + 16, 696, "미지정", 13, OK, KR, "start", 600)

# ── Nodes drawn AFTER arrows ───────────────────────────────────────────────
# Start oval (rx=18)
d.box(SX - 136, Y_START, 272, H_START, PAPER2, INFO, 1.2, r=18)
d.t(SX, Y_START + 23, "시작: openssl verify 실행", 13, INK, KR, "middle", 600)

d.t(OUT_X, Y_START + 23, "서명 · 유효 기간 검사는 폐기 검사 뒤에 수행", 13, MUTED, KR, "start")

# Step 1 rect (rx=6)
d.tone(SX - 148, Y_S1, 296, H_S1, INFO, r=6, op="12", sw=1.2)
d.t(SX, Y_S1 + 20, "1 경로 · pathlen · purpose 검사", 13, INK, KR, "middle", 600)
d.t(SX, Y_S1 + 40, "-CAfile · -untrusted · -purpose", 11, MUTED, MONO, "middle")

# End oval for S1 fail
d.tone(OUT_X, Y_S1 + 4, OUT_W, 40, BAD, r=20, op="16", sw=1.3)
d.t(OUT_CX, Y_S1 + 29, "거부 (error 25 · error 26)", 13, BAD, KR, "middle", 600)

# Decision 2 diamond
d.diamond(SX, CY_D2, 124, 32, PAPER2, WARN, 1.3)
d.t(SX, CY_D2 + 5, "2 -crl_check(_all)?", 13, INK, KR, "middle", 600)

# End oval for D2 skip
d.tone(OUT_X, CY_D2 - 20, OUT_W, 40, WARN, r=20, op="14", sw=1.2)
d.t(OUT_CX, CY_D2 + 5, "폐기 미검사 (OK 반환 주의)", 13, WARN, KR, "middle", 600)

# Decision 3 diamond (FOCAL 1곳)
d.diamond(SX, CY_D3, 136, 36, f"{ACC}1A", ACC, 1.6)
d.t(SX, CY_D3 - 2, "3 CRL 존재 ·", 13, ACC, KR, "middle", 700)
d.t(SX, CY_D3 + 16, "nextUpdate 유효?", 13, ACC, KR, "middle", 600)

# End oval for D3 fail
d.tone(OUT_X, CY_D3 - 20, OUT_W, 40, BAD, r=20, op="16", sw=1.3)
d.t(OUT_CX, CY_D3 + 5, "실패 (error 12 만료 · error 3 누락)", 13, BAD, KR, "middle", 600)

# Decision 4 diamond
d.diamond(SX, CY_D4, 132, 36, PAPER2, INFO, 1.3)
d.t(SX, CY_D4 - 2, "4 리프 serial이", 13, INK, KR, "middle", 600)
d.t(SX, CY_D4 + 16, "CRL 목록에 있음?", 13, INK, KR, "middle", 600)

# End oval for D4 revoked
d.tone(OUT_X, CY_D4 - 20, OUT_W, 40, BAD, r=20, op="16", sw=1.3)
d.t(OUT_CX, CY_D4 + 5, "차단 (error 23 certificate revoked)", 13, BAD, KR, "middle", 600)

# Decision 5 diamond
d.diamond(SX, CY_D5, 124, 32, PAPER2, OK, 1.3)
d.t(SX, CY_D5 + 5, "5 -crl_check_all?", 12, INK, MONO, "middle", 600)

# Step 6 rect (상위 CA CRL 대조)
d.tone(S6_X, CY_D5 - 26, S6_W, 52, INFO, r=6, op="12", sw=1.2)
d.t(S6_X + S6_W // 2, CY_D5 - 4, "6 상위 CA CRL 대조", 13, INK, KR, "middle", 600)
d.t(S6_X + S6_W // 2, CY_D5 + 16, "root.crl 누락 시 error 3", 13, MUTED, KR, "middle")

# End oval right (전체 체인 OK)
d.tone(END_R_X, CY_D5 - 20, END_R_W, 40, OK, r=20, op="16", sw=1.3)
d.t(END_R_X + END_R_W // 2, CY_D5 + 5, "전체 체인 OK", 13, OK, KR, "middle", 600)

# End oval bottom (리프만 OK)
d.tone(SX - 120, Y_END_L, 240, H_END_L, OK, r=18, op="16", sw=1.3)
d.t(SX, Y_END_L + 23, "리프 검증 통과 (OK)", 13, OK, KR, "middle", 600)

# ── Legend ─────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("체인 · CRL 조회", INFO),
        ("CRL 유효 판정 (초점)", ACC),
        ("검증 통과 (OK)", OK),
        ("폐기 미검사 주의", WARN),
        ("폐기 · 만료 · 누락 거부", BAD),
    ],
)

d.save("01-09.crl-verify-decision.svg")
print("ok 01-09.crl-verify-decision.svg")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 6962 §2.1·§3.1·§3.2·§3.3·§5.3 (Precertificate poison OID, Merkle Tree, SCT 내장 OID, Monitor), Chrome CT Policy
# 타입 스펙: type-data-flow
"""CA가 Precertificate를 복수 CT 로그에 제출해 SCT를 받고 최종 인증서에 내장해 브라우저 검증과 모니터 탐지로 이어지는 흐름."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class FlowD(D):
    """dd.py 무수정으로 역할 레인·13px 한글 부제·범례를 지원하는 데이터 흐름 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lane(self, x, y, w, h, label, c):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 16, y + 22, label, 13, c, KR, "start", 600)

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
            x += int(text_w(lab, 13)) + 36


W, H = 960, 568
LEG_Y = 520
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = FlowD(
    W,
    H,
    "RFC 6962 · CERTIFICATE TRANSPARENCY DATA FLOW",
    "CT 로그 Precertificate 기록·SCT 내장·탐지 흐름",
    "공인 CA가 poison 확장을 붙인 Precertificate를 복수 CT 로그에 제출하면(1) 각 로그는 append-only "
    "머클 트리 편입을 약속하는 SCT를 반환한다(2). CA는 SCT 목록을 최종 X.509 인증서 확장에 내장해 발급하고 "
    "TLS 핸드셰이크로 전달하며(3), 브라우저는 서로 다른 운영자의 SCT 정책을 검증한다. 동시에 공개 모니터가 "
    "로그를 감시해 오발급 인증서와 내부 호스트명 노출을 탐지한다(4).",
    lead="CA가 사전 인증서를 복수 CT 로그에 기록해 SCT를 내장하면 브라우저 검증과 공개 감시가 함께 동작합니다",
)

# 시작 트리거
d.t(16, 102, "시작: CA 서명 직전", 13, INFO, KR, "start", 600)

# 4열 좌표 (stride=236, w=188, gap=48, 우측 끝 928)
COLS = [32, 268, 504, 740]
CW = 188
NH = 64
assert COLS[3] + CW == 928

# 스텝 헤더 (y=116..144)
STEPS = [
    ("01", "사전 제출", False),
    ("02", "CT 로그 기록", True),
    ("03", "발급 · 감시", False),
    ("04", "브라우저 검증", False),
]
for idx, (num, title, focal) in enumerate(STEPS):
    cx = COLS[idx]
    d.box(cx, 116, CW, 28, PAPER2, ACC if focal else RULE, 1.2 if focal else 0.8, r=4)
    d.t(cx + 22, 134, num, 11, ACC if focal else MUTED, MONO, "middle", 600)
    d.t(cx + CW // 2 + 12, 135, title, 13, ACC if focal else INK, KR, "middle", 600)

# 1. 역할 레인 3개 (z-order: zones first)
L1_Y, L2_Y, L3_Y = 152, 272, 392
LH = 108
d.lane(16, L1_Y, 928, LH, "공인 CA · TLS 서버", INFO)
d.lane(16, L2_Y, 928, LH, "공개 CT 로그 (다수 운영자)", ACC)
d.lane(16, L3_Y, 928, LH, "클라이언트 · 외부 모니터", MUTED)

N1_Y = L1_Y + 32  # 176
N2_Y = L2_Y + 32  # 296
N3_Y = L3_Y + 32  # 416
M1, M2, M3 = N1_Y + NH // 2, N2_Y + NH // 2, N3_Y + NH // 2  # 208, 328, 448

# 2. 직각 화살표 (z-order: arrows before nodes)
# 1. Precertificate -> 복수 CT 로그
d.arrow([(COLS[0] + CW, M1), (244, M1), (244, M2), (COLS[1] - 4, M2)], INFO, "info", 1.5)
d.t(232, 320, "1 사전 제출", 13, INFO, KR, "end", 600)

# 2. 복수 CT 로그 -> 최종 X.509 발급 (FOCAL 교차 핸드오프)
d.arrow([(COLS[1] + CW, M2 - 8), (480, M2 - 8), (480, M1), (COLS[2] - 4, M1)], ACC, "acc", 1.6)
d.t(468, 232, "2 SCT 반환", 13, ACC, KR, "end", 600)

# 3. 최종 X.509 발급 -> 브라우저 검증
d.arrow([(COLS[2] + CW, M1), (COLS[3] + CW // 2, M1), (COLS[3] + CW // 2, N3_Y - 4)], OK, "ok", 1.5)
d.t(764, M1 - 12, "3 TLS · SCT 전달", 13, OK, KR, "middle", 600)

# 4. 복수 CT 로그 -> 공개 모니터
d.arrow([(COLS[1] + CW // 2, N2_Y + NH), (COLS[1] + CW // 2, M3), (COLS[2] - 4, M3)], WARN, "warn", 1.5)
d.t(432, M3 - 14, "4 공개 로그 감시", 13, WARN, KR, "middle", 600)

# 3. 노드 상자 (z-order: arrows 뒤)
# (Col 0, Lane 1) Precertificate
d.tone(COLS[0], N1_Y, CW, NH, INFO, r=6, op="12", sw=1.2)
d.t(COLS[0] + CW // 2, N1_Y + 26, "Precertificate", 12, INFO, MONO, "middle", 600)
d.t(COLS[0] + CW // 2, N1_Y + 48, "poison 확장", 13, MUTED, KR, "middle")

# (Col 1, Lane 2) FOCAL 1곳: 복수 CT 로그
d.tone(COLS[1], N2_Y, CW, NH, ACC, r=6, op="1A", sw=1.6)
d.t(COLS[1] + CW // 2, N2_Y + 26, "복수 CT 로그", 14, ACC, KR, "middle", 700)
d.t(COLS[1] + CW // 2, N2_Y + 48, "Merkle · MMD", 12, INK, MONO, "middle")

# (Col 2, Lane 1) 최종 X.509 발급
d.tone(COLS[2], N1_Y, CW, NH, OK, r=6, op="12", sw=1.2)
d.t(COLS[2] + CW // 2, N1_Y + 26, "최종 X.509 발급", 13, OK, KR, "middle", 600)
d.t(COLS[2] + CW // 2, N1_Y + 48, "SCT 내장 (OID)", 13, MUTED, KR, "middle")

# (Col 2, Lane 3) 공개 모니터
d.tone(COLS[2], N3_Y, CW, NH, WARN, r=6, op="12", sw=1.3)
d.t(COLS[2] + CW // 2, N3_Y + 26, "공개 모니터", 13, WARN, KR, "middle", 600)
d.t(COLS[2] + CW // 2, N3_Y + 48, "오발급 · 내부명 탐지", 13, MUTED, KR, "middle")

# (Col 3, Lane 3) 브라우저 검증
d.tone(COLS[3], N3_Y, CW, NH, OK, r=6, op="12", sw=1.2)
d.t(COLS[3] + CW // 2, N3_Y + 26, "브라우저 검증", 13, OK, KR, "middle", 600)
d.t(COLS[3] + CW // 2, N3_Y + 48, "SCT 2~3개 · 운영자 2곳", 13, MUTED, KR, "middle")

d.legend(
    LEG_Y,
    [
        ("사전 제출", INFO),
        ("CT 로그 · SCT (초점)", ACC),
        ("발급 · 브라우저 검증", OK),
        ("공개 감시 · 노출 주의", WARN),
    ],
)

d.save("01-06.ct-log-sct-flow.svg")

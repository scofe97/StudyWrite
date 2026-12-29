#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Douceur (IPTPS 2002, Sybil 공격), RFC 7239 §8.1 (프록시 헤더 신뢰 경계), portal-tunnel/cmd/relay-server/policy (사전 인증 예산·단조 리비전 예시)
# 타입 스펙: type-layers
"""개방형 릴레이의 2계층 인입 방어선(프록시 경계 → 사전 인증 익명 예산 → 인증 신원별 정책)과 잔여 Sybil·투표 평판 한계를 수직 층으로 보인다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, sz):
    return sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt))


class LayerD(D):
    """dd.py 무수정으로 13px 한글 lead·legend를 그리는 레이어 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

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


W, H = 944, 548
LEG_Y = 500
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = LayerD(
    W,
    H,
    "OPEN RELAY · TWO-TIER ADMISSION DEFENSE LAYERS",
    "개방형 릴레이 2계층 인입 방어선",
    "요청이 인입되면 L0 프록시 신뢰 경계에서 신뢰 CIDR을 판별해 위조 헤더를 걸러 출발지 IP를 확정한다. "
    "L1 사전 인증 익명 예산(초점)은 서명 검증 전 IP·CIDR 속도 제한(예산 100/s)과 CPU·메모리 상한으로 미인증 플러딩을 429로 차단한다. "
    "L2 인증 신원별 정책은 공개키 신원에 할당량·권한·격리와 단조 증가 리비전(rev 4→5)을 귀속시킨다. "
    "L3 잔여 한계 층은 저비용으로 여러 신원을 만드는 Sybil 공격과 다수결 투표 평판의 구조적 한계를 보인다.",
    lead="사전 인증 예산(L1)으로 미인증 플러딩을 막고, 인증 후 신원 정책(L2)으로 자원을 통제하되 Sybil 한계(L3)가 남습니다",
)

# ── 좌측 인입 방향 표시 (회전 없음 — 가로 텍스트 + 수직 화살표) ─────────────
d.t(36, 116, "인입", 13, MUTED, KR, "middle", 600)
d.arrow([(36, 128), (36, 452)], MUTED, "ar", 1.5)
d.t(36, 472, "통제", 13, MUTED, KR, "middle", 600)

# ── 4개 수직 스택 층 (BX=68, BW=852 >= 760, stride=96) ─────────────────────
BX, BW = 68, 852
BH, BGAP = 84, 12
Y0 = 104
HDR_DIV_X = 280
CARD_X0 = 296
CARD_W, CARD_H = 192, 60
CARD_GAP = 16

LAYERS = [
    {
        "tag": "L0 · EDGE",
        "name": "프록시 신뢰 경계",
        "col": INFO,
        "focal": False,
        "cards": [
            ("신뢰 CIDR 판별", "직전 홉 대조"),
            ("위조 헤더 무시", "비신뢰 XFF 폐기"),
            ("출발지 확정", "IP · 서브넷 키"),
        ],
    },
    {
        "tag": "L1 · PRE-AUTH",
        "name": "사전 인증 예산",
        "col": ACC,
        "focal": True,
        "cards": [
            ("IP · CIDR 제한", "예산 100/s"),
            ("서명 전 선차감", "초과 즉시 429"),
            ("자원 상한 보호", "CPU · 메모리"),
        ],
    },
    {
        "tag": "L2 · IDENTITY",
        "name": "신원별 정책",
        "col": OK,
        "focal": False,
        "cards": [
            ("공개키 신원 귀속", "할당량 · 권한"),
            ("단조 리비전", "rev 4→5 적용"),
            ("이상 행동 격리", "차단 · 취소 전파"),
        ],
    },
    {
        "tag": "L3 · RESIDUAL",
        "name": "Sybil 잔여 한계",
        "col": WARN,
        "focal": False,
        "cards": [
            ("저비용 키 생성", "가짜 신원 다수"),
            ("투표 평판 한계", "다수결 조작 노출"),
            ("보완 통제", "승인 · 자원 증명"),
        ],
    },
]

for idx, lay in enumerate(LAYERS):
    y = Y0 + idx * (BH + BGAP)  # 104, 200, 296, 392
    col = lay["col"]
    if lay["focal"]:
        d.tone(BX, y, BW, BH, ACC, r=8, op="14", sw=1.5)
    else:
        fill = PAPER2 if idx % 2 == 0 else "#11161E"
        d.box(BX, y, BW, BH, fill, col if idx == 3 else RULE, 1.1 if idx == 3 else 0.9, r=8)

    d.line(HDR_DIV_X, y + 12, HDR_DIV_X, y + BH - 12, RULE, 0.8)
    d.t(BX + 16, y + 32, lay["tag"], 11, col, MONO, "start", 700)
    d.t(BX + 16, y + 60, lay["name"], 15, ACC if lay["focal"] else INK, KR, "start", 600)

    cy = y + (BH - CARD_H) // 2
    for ci, (t1, t2) in enumerate(lay["cards"]):
        cx = CARD_X0 + ci * (CARD_W + CARD_GAP)
        mid_x = cx + CARD_W // 2
        d.tone(cx, cy, CARD_W, CARD_H, col, r=6, op="12", sw=1.0)
        d.t(mid_x, cy + 24, t1, 13, ACC if lay["focal"] else INK, KR, "middle", 600)
        sfam = KR if has_kr(t2) else MONO
        ssz = 13 if has_kr(t2) else 11
        d.t(mid_x, cy + 46, t2, ssz, MUTED, sfam, "middle")

d.legend(
    LEG_Y,
    [
        ("프록시 출발지 경계", INFO),
        ("사전 인증 예산 (초점)", ACC),
        ("인증 신원별 정책", OK),
        ("잔여 Sybil · 평판 한계", WARN),
    ],
)

d.save("07-03.two-tier-admission-policy.svg")
print("ok 07-03.two-tier-admission-policy.svg")

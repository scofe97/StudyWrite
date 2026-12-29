# 타입 스펙: type-steps
# 18-01 장 지도 — Ambassador 전체 구성과 읽는 순서
# 본문: 1절(외부 연동 분리·네이티브 사이드카) -> 2절(환경별 토폴로지 은닉) ->
#   3절(형제 패턴·서비스 메시·Spring 위임) -> 적용·자답 점검 순서로 읽는다.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 312

d = D(W, H, "KUBERNETES PATTERNS · 18-01",
      "Ambassador — 장 전체 구성과 읽는 순서",
      "외부 연동 분리와 네이티브 사이드카(§1), 환경별 외부 캐시 토폴로지 전환(§2), 형제 패턴·서비스 메시·Spring 위임 경계(§3), 치트시트와 자답 점검의 4단계 학습 순서",
      lead="외부 연동 분리(§1) · 토폴로지 은닉(§2) · 경계와 위임 판정(§3) · 적용과 점검 순서로 읽습니다")

d.t(24, 96, "읽는 순서 (좌 → 우)", 13, MUTED, KR, "start", 600)

START_X = 24
SEG_W = 228
RAIL_Y = 108
RAIL_H = 28
CARD_Y = 148
CARD_H = 96
CARD_W = 216

stages = [
    {
        "num": "01",
        "sec": "§1. 외부 연동 분리",
        "kw1": "다중 책임 · localhost",
        "kw2": "네이티브 사이드카 · exec",
        "color": INFO,
        "focal": False,
    },
    {
        "num": "02",
        "sec": "§2. 토폴로지 은닉",
        "kw1": "운영 샤딩 · 개발 로컬 대역",
        "kw2": "앱 이미지 · 주소 불변",
        "color": WARN,
        "focal": False,
    },
    {
        "num": "03",
        "sec": "§3. 경계 · 위임 판정",
        "kw1": "Adapter · 메시 · 단독",
        "kw2": "Spring 내장 · 단일 재시도",
        "color": ACC,
        "focal": True,
    },
    {
        "num": "04",
        "sec": "적용 · 자답 점검",
        "kw1": "결정 치트시트 · 운영 점검",
        "kw2": "목표 1:1 질문 · 정답",
        "color": OK,
        "focal": False,
    },
]

for i, st in enumerate(stages):
    sx = START_X + i * SEG_W
    cx = sx + SEG_W // 2
    col = st["color"]

    if st["focal"]:
        d.tone(sx, RAIL_Y, SEG_W, RAIL_H, ACC, 0, "18", 1.4)
    else:
        fill = PAPER2 if i % 2 == 0 else PAPER
        d.box(sx, RAIL_Y, SEG_W, RAIL_H, fill, RULE, 0.9, 0)
    d.t(cx, RAIL_Y + 19, ddx.fit(f"{st['num']}  {st['sec']}", 13, SEG_W - 16, st["sec"]), 13, col, KR, "middle", 600)

    card_x = cx - CARD_W // 2
    if st["focal"]:
        d.tone(card_x, CARD_Y, CARD_W, CARD_H, ACC, 6, "14", 1.4)
    else:
        d.tone(card_x, CARD_Y, CARD_W, CARD_H, col, 6, "0C", 1.0)

    d.t(cx, CARD_Y + 32, ddx.fit(st["kw1"], 13, CARD_W - 16, st["kw1"]), 13, INK, KR, "middle", 600)
    d.line(card_x + 16, CARD_Y + 48, card_x + CARD_W - 16, CARD_Y + 48, RULE, 0.8)
    d.t(cx, CARD_Y + 72, ddx.fit(st["kw2"], 13, CARD_W - 16, st["kw2"]), 13, MUTED, KR, "middle")

LEG_Y = CARD_Y + CARD_H + 16
d.legend(LEG_Y, [
    ("외부 연동 분리", INFO),
    ("토폴로지 은닉", WARN),
    ("경계·위임 (핵심)", ACC),
    ("적용·점검", OK),
])

d.save("18-01.chapter-overview.svg")
print("ok gen-18-01.chapter-overview")

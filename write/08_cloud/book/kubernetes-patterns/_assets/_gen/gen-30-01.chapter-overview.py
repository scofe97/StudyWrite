# 타입 스펙: type-steps
# 30-01 장 지도 — Image Builder 전체 구성과 읽는 순서
# 본문: 1절 보안 전제에서 출발해 2절 계층 분리, 3절 Build Pod와 OpenShift
#   파이프라인, 4절 빌더 비교와 선택까지 순서대로 읽는다.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 300

d = D(W, H, "KUBERNETES PATTERNS · 30-01",
      "Image Builder — 장 전체 구성과 읽는 순서",
      "클러스터 내부 이미지 빌드의 4단계 학습 순서: 보안 전제, 계층 분리, 파이프라인 구현, 빌더 선택",
      lead="보안 전제(§1) · 계층 분리(§2) · 파이프라인 구현(§3) · 도구 선택(§4) 순서로 읽습니다")

# ── 상단 읽는 순서 안내 ───────────────────────────────────────────────────────
d.t(24, 96, "읽는 순서 (좌 → 우)", 13, MUTED, KR, "start", 600)

# ── 4단계 연속 레일 + 내용 카드 ─────────────────────────────────────────────
START_X = 24
SEG_W = 228
RAIL_Y = 108
RAIL_H = 28
CARD_Y = 148
CARD_H = 92
CARD_W = 216

stages = [
    {
        "num": "01",
        "sec": "§1. 보안 전제",
        "kw1": "DinD · 소켓 탈출 차단",
        "kw2": "rootless 비특권 빌드",
        "color": BAD,
        "focal": False,
    },
    {
        "num": "02",
        "sec": "§2. 계층 분리",
        "kw1": "이미지 빌더 3분류",
        "kw2": "빌드 오케스트레이터 · CD",
        "color": INFO,
        "focal": False,
    },
    {
        "num": "03",
        "sec": "§3. 파이프라인 구현",
        "kw1": "Build Pod · digest 전달",
        "kw2": "OpenShift ImageStream",
        "color": ACC,
        "focal": True,
    },
    {
        "num": "04",
        "sec": "§4. 빌더 선택",
        "kw1": "스택 · PSS별 도구 선택",
        "kw2": "빌드 전용 네임스페이스",
        "color": OK,
        "focal": False,
    },
]

for i, st in enumerate(stages):
    sx = START_X + i * SEG_W
    cx = sx + SEG_W // 2
    col = st["color"]

    # 연속 단계 레일 세그먼트
    if st["focal"]:
        d.tone(sx, RAIL_Y, SEG_W, RAIL_H, ACC, 0, "18", 1.4)
    else:
        fill = PAPER2 if i % 2 == 0 else PAPER
        d.box(sx, RAIL_Y, SEG_W, RAIL_H, fill, RULE, 0.9, 0)
    d.t(cx, RAIL_Y + 19, f"{st['num']}  {st['sec']}", 13, col, KR, "middle", 600)

    # 하단 내용 카드
    card_x = cx - CARD_W // 2
    if st["focal"]:
        d.tone(card_x, CARD_Y, CARD_W, CARD_H, ACC, 6, "14", 1.4)
    else:
        d.tone(card_x, CARD_Y, CARD_W, CARD_H, col, 6, "0C", 1.0)

    d.t(cx, CARD_Y + 32, st["kw1"], 13, INK, KR, "middle", 600)
    d.line(card_x + 16, CARD_Y + 46, card_x + CARD_W - 16, CARD_Y + 46, RULE, 0.8)
    d.t(cx, CARD_Y + 70, st["kw2"], 13, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = CARD_Y + CARD_H + 16
d.legend(LEG_Y, [
    ("보안 전제", BAD),
    ("계층 분리", INFO),
    ("실행 파이프라인 (focal)", ACC),
    ("선택 기준", OK),
])

d.save("30-01.chapter-overview.svg")
print("ok gen-30-01.chapter-overview")

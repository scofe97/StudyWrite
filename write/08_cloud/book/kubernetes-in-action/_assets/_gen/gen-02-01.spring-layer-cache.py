# 02-01 Spring 앱 배포 관점에서 — 단일 fat jar 레이어(AS-IS) vs Spring Boot 계층화 이미지(TO-BE) 재전송 범위 비교.
# 값 출처: 02-01 본문 (fat jar 단일 COPY app.jar 예 60MB vs dependencies·spring-boot-loader·snapshot-dependencies 캐시 재사용 + application 수백 KB).
# 타입 스펙: type-architecture-delta — AS-IS · 변경 목록 · TO-BE 3칸.
#           트리거(코드 1줄 수정)·JRE 베이스 이미지·레지스트리 전송 좌표를 좌우 동일 y에 고정하고
#           REMOVED(fat jar) · ADDED(의존성 3층, application) · CHANGED(전송량)만 드러낸다.
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 980, 556
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "KUBERNETES IN ACTION · 02-01 · DELTA",
    "단일 fat jar 대 Spring Boot 계층화 이미지",
    "앱 코드 1줄 수정 시 단일 fat jar(app.jar 약 60MB)는 전체를 재빌드·재전송하지만, "
    "Spring Boot 계층화 이미지는 dependencies·spring-boot-loader·snapshot-dependencies를 "
    "캐시로 재사용하고 application(수백 KB)만 재빌드·재전송한다.",
    "코드 1줄 수정 시 단일 fat jar(약 60MB)와 계층화 이미지(수백 KB)의 재전송 범위 차이",
)

PY, PH, PW = 96, 392, 336
BX = (24, 620)
LX, LW = 376, 228
LEG_Y = 508
assert H - (LEG_Y + 24) >= 16

TRIG_Y, TRIG_H = 136, 36
LAYER_Y = 200
BASE_Y, BASE_H = 368, 32
PUSH_Y, PUSH_H = 428, 48


def badge(cx, cy, sym, col):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{PAPER}" stroke="{col}" stroke-width="1.1"/>')
    d.t(cx, cy + 4, sym, 11, col, MONO, "middle", 600)


# ── 1. AS-IS 패널 (단일 fat jar 레이어) ───────────────────────────────────
INNER_X, INNER_W = 28, 280
x0 = BX[0]
cx0 = x0 + PW // 2
bx0 = x0 + INNER_X
d.box(x0, PY, PW, PH, PAPER, RULE, 0.9, 8)
d.t(x0 + 16, PY + 26, "AS-IS · 단일 fat jar", 13, BAD, KR, "start", 600)

# 연결 화살표 먼저 (JRE 베이스를 가로지르지 않고 좌측 통로로 우회)
d.path(f"M {cx0} {TRIG_Y + TRIG_H + 2} L {cx0} {LAYER_Y - 2}", BAD, 1.5, m="bad")
d.path(
    f"M {bx0} {LAYER_Y + 134} L {x0 + 14} {LAYER_Y + 134} "
    f"L {x0 + 14} {PUSH_Y + PUSH_H // 2} L {bx0 - 2} {PUSH_Y + PUSH_H // 2}",
    BAD,
    1.5,
    m="bad",
)

# 트리거 (UNCHANGED)
d.box(bx0, TRIG_Y, INNER_W, TRIG_H, PAPER2, MUTED, 1.0, 6)
d.t(cx0, TRIG_Y + 23, "시작: 코드 1줄 수정", 13, INK, KR, "middle", 600)

# 단일 fat jar 레이어 (REMOVED — 점선 + '-' 배지, y=200..360)
d.o.append(
    f'<rect x="{bx0}" y="{LAYER_Y}" width="{INNER_W}" height="160" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 4"/>'
)
badge(bx0 + INNER_W - 12, LAYER_Y + 12, "-", BAD)
d.t(cx0, LAYER_Y + 48, "COPY app.jar", 13, BAD, MONO, "middle", 600)
d.t(cx0, LAYER_Y + 76, "단일 fat jar", 13, INK, KR, "middle", 600)
d.t(cx0, LAYER_Y + 104, "의존성·로더·코드 통합", 13, MUTED, KR, "middle")
d.t(cx0, LAYER_Y + 134, "60MB 전체 재빌드", 13, BAD, KR, "middle", 600)

# JRE 베이스 (UNCHANGED)
d.box(bx0, BASE_Y, INNER_W, BASE_H, PAPER2, RULE, 1.0, 6)
d.t(cx0, BASE_Y + 21, "JRE 베이스 (캐시)", 13, MUTED, KR, "middle")

# 레지스트리 전송 (CHANGED — 'Δ' 배지)
d.tone(bx0, PUSH_Y, INNER_W, PUSH_H, WARN, r=6, op="12", sw=1.2)
badge(bx0 + INNER_W - 12, PUSH_Y + 12, "Δ", WARN)
d.t(cx0, PUSH_Y + 20, "레지스트리 전송", 13, INK, KR, "middle", 600)
d.t(cx0, PUSH_Y + 40, "60MB 전체 재전송", 13, BAD, KR, "middle", 600)

# ── 2. TO-BE 패널 (Spring Boot 계층화 이미지) ─────────────────────────────
x1 = BX[1]
cx1 = x1 + PW // 2
bx1 = x1 + INNER_X
d.box(x1, PY, PW, PH, PAPER, RULE, 0.9, 8)
d.t(x1 + 16, PY + 26, "TO-BE · 계층화 이미지", 13, ACC, KR, "start", 600)

# 연결 화살표 먼저 (길이 24px 통일)
d.path(f"M {cx1} {TRIG_Y + TRIG_H + 2} L {cx1} {LAYER_Y - 2}", ACC, 1.6, m="acc")
d.path(f"M {cx1} {BASE_Y + BASE_H + 2} L {cx1} {PUSH_Y - 2}", ACC, 1.6, m="acc")

# 트리거 (UNCHANGED — AS-IS 와 동일 좌표)
d.box(bx1, TRIG_Y, INNER_W, TRIG_H, PAPER2, MUTED, 1.0, 6)
d.t(cx1, TRIG_Y + 23, "시작: 코드 1줄 수정", 13, INK, KR, "middle", 600)

# application 레이어 (ADDED + FOCAL 1곳, y=200..244)
d.tone(bx1, LAYER_Y, INNER_W, 44, ACC, r=6, op="18", sw=1.4)
badge(bx1 + INNER_W - 12, LAYER_Y + 12, "+", ACC)
d.t(bx1 + 12, LAYER_Y + 27, "application", 12, ACC, MONO, "start", 600)
d.t(bx1 + INNER_W - 28, LAYER_Y + 27, "수백 KB 재빌드", 13, ACC, KR, "end", 600)

# 캐시 재사용 3개 레이어 (ADDED, OK, y=252..360, 높이 32, 간격 6)
CACHE_LAYERS = [
    (252, "snapshot-dependencies"),
    (290, "spring-boot-loader"),
    (328, "dependencies"),
]
for ly, lname in CACHE_LAYERS:
    d.tone(bx1, ly, INNER_W, 32, OK, r=5, op="12", sw=1.1)
    badge(bx1 + INNER_W - 12, ly + 16, "+", OK)
    d.t(bx1 + 12, ly + 21, lname, 11, OK, MONO, "start", 600)
    d.t(bx1 + INNER_W - 28, ly + 21, "캐시 재사용", 13, OK, KR, "end")

# JRE 베이스 (UNCHANGED — AS-IS 와 동일 좌표)
d.box(bx1, BASE_Y, INNER_W, BASE_H, PAPER2, RULE, 1.0, 6)
d.t(cx1, BASE_Y + 21, "JRE 베이스 (캐시)", 13, MUTED, KR, "middle")

# 레지스트리 전송 (CHANGED — 'Δ' 배지, AS-IS 와 동일 좌표)
d.tone(bx1, PUSH_Y, INNER_W, PUSH_H, WARN, r=6, op="12", sw=1.2)
badge(bx1 + INNER_W - 12, PUSH_Y + 12, "Δ", WARN)
d.t(cx1, PUSH_Y + 20, "레지스트리 전송", 13, INK, KR, "middle", 600)
d.t(cx1, PUSH_Y + 40, "수백 KB만 재전송", 13, ACC, KR, "middle", 600)

# ── 3. 가운데 변경 목록 (Ledger) ──────────────────────────────────────────
d.t(LX + LW // 2, PY + 26, "변경 목록", 13, SOFT, KR, "middle", 600)
LEDGER = [
    ("REMOVED", BAD, "단일 fat jar", "app.jar 60MB 통합"),
    ("ADDED", OK, "의존성 3층", "불변 레이어 캐시"),
    ("ADDED", ACC, "application", "변경 코드만 분리"),
    ("CHANGED", WARN, "전송 범위", "60MB → 수백 KB"),
]
for i, (word, c, obj, desc) in enumerate(LEDGER):
    y = PY + 64 + i * 80
    if i:
        d.line(LX, y - 16, LX + LW, y - 16, RULE, 0.8)
    d.t(LX, y + 8, word, 12, c, MONO, "start", 600)
    obj_kr = any("가" <= ch <= "힣" for ch in obj)
    d.t(LX + 72, y + 8, obj, 13 if obj_kr else 12, INK, KR if obj_kr else MONO, "start", 600)
    desc_kr = any("가" <= ch <= "힣" for ch in desc)
    d.t(LX, y + 36, desc, 13 if desc_kr else 12, MUTED, KR if desc_kr else MONO, "start")

d.legend(
    LEG_Y,
    [
        ("REMOVED", BAD),
        ("ADDED (캐시)", OK),
        ("ADDED · 핵심", ACC),
        ("CHANGED", WARN),
        ("UNCHANGED", MUTED),
    ],
)
d.save("02-01-spring-layer-cache.svg")
print("ok 02-01-spring-layer-cache")

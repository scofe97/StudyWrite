#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — CUSTOM → DENY → ALLOW 존재 유무 → ALLOW 규칙 일치 평가 흐름
"""Istio v1.32 AuthorizationPolicy 의 결정론적 평가 순서(CUSTOM → DENY → ALLOW)와 기본 거부 전환 플로우차트.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

sys.dont_write_bytecode = True

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 888
assert W % 4 == 0 and H % 4 == 0

CX_L = 224          # 좌측 주 평가 흐름 중심 x
DIAM_HW = 132       # 마름모 반폭 (92..356)
DIAM_HH = 44        # 마름모 반높이
MID_X = 452         # 중앙 분기 결과 상자 x (452..656)
MID_W = 204
MID_H = 64
MID_CX = MID_X + MID_W // 2  # 554
BUS_X = 688         # 우측 합류 버스 x
TERM_X = 732        # 우측 종단 타원 x (732..940)
TERM_W = 208
TERM_H = 72
TERM_CX = TERM_X + TERM_W // 2  # 836
LEG_Y = 836
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "FLOWCHART · ISTIO AUTHORIZATIONPOLICY EVALUATION ORDER",
    "AuthorizationPolicy 평가 순서와 기본 거부 전환 흐름",
    "product-service 인바운드로 들어온 POST /api/v1/products/internal/decrease-stock 요청"
    "(principal sa/order-service-sa)이 CUSTOM, DENY, ALLOW 정책 존재 유무, "
    "ALLOW 규칙 일치 네 갈림길을 차례로 통과하는 흐름이다. "
    "CUSTOM 외부 인가가 거부하거나 DENY 규칙이 일치하면 후속 평가를 멈추고 즉시 차단한다. "
    "핵심 전환점인 ALLOW 정책 유무에서 정책이 0개이면 암묵적 전체 허용으로 통과하지만, "
    "1개 이상 적용되는 순간 기본값이 거부로 뒤집혀 규칙이 일치하지 않는 모든 요청이 "
    "HTTP 403 RBAC: access denied 로 거부된다(일반 TCP 워크로드에서만 연결이 즉시 종료된다).",
    lead="CUSTOM → DENY → ALLOW 순으로 평가하며, ALLOW 1개 부착 시 기본값이 거부로 뒤집힙니다 (AUDIT 은 표시만 기록해 흐름 비개입)",
)

# ── 1. 직각 연결선과 합류 경로 먼저 그림 (z-order 규칙, 대각선 금지) ──────────
# 좌측 주 수직 흐름
d.arrow([(CX_L, 168), (CX_L, 200)], INFO, "info")
d.arrow([(CX_L, 292), (CX_L, 328)], INFO, "info")
d.arrow([(CX_L, 420), (CX_L, 456)], INFO, "info")
d.arrow([(CX_L, 548), (CX_L, 584)], ACC, "acc")
d.arrow([(CX_L, 676), (CX_L, 716)], BAD, "bad")

# 마름모 우측 분기 화살표 (356 → 448)
d.arrow([(CX_L + DIAM_HW, 248), (MID_X - 4, 248)], BAD, "bad")
d.arrow([(CX_L + DIAM_HW, 376), (MID_X - 4, 376)], BAD, "bad")
d.arrow([(CX_L + DIAM_HW, 504), (MID_X - 4, 504)], WARN, "warn")
d.arrow([(CX_L + DIAM_HW, 632), (MID_X - 4, 632)], OK, "ok")

# 중앙 상자 → 합류 점 (r=4) → 우측 종단 타원 (교차 0)
# 거부 합류 (2a · 3a → y=312)
d.path(f"M {MID_X + MID_W} 248 L {BUS_X} 248 L {BUS_X} 312", BAD, 1.4)
d.path(f"M {MID_X + MID_W} 376 L {BUS_X} 376 L {BUS_X} 312", BAD, 1.4)
d.o.append(f'<circle cx="{BUS_X}" cy="312" r="4" fill="{BAD}"/>')
d.arrow([(BUS_X + 4, 312), (TERM_X - 4, 312)], BAD, "bad")

# 허용 경로 (4a 미보호 암묵적 허용은 WARN 유지, 5a 명시 허용은 OK 유지하며 인가 통과 타원 상하로 진입)
d.arrow([(MID_X + MID_W, 504), (TERM_CX, 504), (TERM_CX, 528)], WARN, "warn")
d.arrow([(MID_X + MID_W, 632), (TERM_CX, 632), (TERM_CX, 608)], OK, "ok")

# ── 2. 좌측 주 흐름 도형 (Start Oval / Diamond 2,3,5 INFO / Diamond 4 Focal ACC / End Oval 5b) ──
# Step 1: Start Oval (rx=24)
d.tone(20, 96, 408, 72, INFO, r=24, op="12", sw=1.1)
d.t(CX_L, 118, "1 시작: product-service 인바운드", 13, INK, KR, weight=600)
d.t(CX_L, 138, "POST /api/v1/products/internal/decrease-stock", 11, INFO, MONO)
d.t(CX_L, 156, "principal: sa/order-service-sa", 11, MUTED, MONO)


def draw_diamond(cy, stroke, fill, sw, line1, line2, l1_col, l2_fam=KR, l2_size=13):
    pts = (
        f"{CX_L},{cy - DIAM_HH} {CX_L + DIAM_HW},{cy} "
        f"{CX_L},{cy + DIAM_HH} {CX_L - DIAM_HW},{cy}"
    )
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    d.t(CX_L, cy - 6, line1, 13, l1_col, KR, weight=600)
    d.t(CX_L, cy + 14, line2, l2_size, INK, l2_fam)


# Step 2~5: 결정 마름모 (Step 4 가 유일한 Focal)
draw_diamond(248, INFO, PAPER2, 1.1, "2 CUSTOM 정책", "외부 인가 거부?", INFO)
draw_diamond(376, INFO, PAPER2, 1.1, "3 DENY 정책", "DENY 규칙 일치?", INFO)
draw_diamond(504, ACC, f"{ACC}16", 1.5, "4 ALLOW 정책 유무", "1개 이상 적용?", ACC)
draw_diamond(632, INFO, PAPER2, 1.1, "5 ALLOW 규칙 일치", "from · to · when 일치?", INFO)

# Step 5b: 기본 거부 종단 타원 (rx=28)
d.tone(36, 720, 376, 72, BAD, r=28, op="14", sw=1.2)
d.t(CX_L, 748, "5b 403 RBAC: access denied", 13, BAD, KR, weight=600)
d.t(CX_L, 770, "기본 거부 (none) · 일반 TCP 만 종료", 13, INK, KR)

# ── 3. 중앙 분기 결과 상자 (Rectangle rx=6) ─────────────────────────────────
# 2a: CUSTOM 거부
d.tone(MID_X, 216, MID_W, MID_H, BAD, r=6, op="12", sw=1.1)
d.t(MID_CX, 242, "2a CUSTOM 거부", 13, BAD, KR, weight=600)
d.t(MID_CX, 264, "ext-authz 코드 반환", 13, MUTED, KR)

# 3a: DENY 일치
d.tone(MID_X, 344, MID_W, MID_H, BAD, r=6, op="12", sw=1.1)
d.t(MID_CX, 370, "3a DENY 규칙 일치", 13, BAD, KR, weight=600)
d.t(MID_CX, 392, "403 RBAC · 우선 차단", 13, MUTED, KR)

# 4a: ALLOW 0개
d.tone(MID_X, 472, MID_W, MID_H, WARN, r=6, op="12", sw=1.1)
d.t(MID_CX, 498, "4a ALLOW 0개", 13, WARN, KR, weight=600)
d.t(MID_CX, 520, "미보호 암묵적 허용", 13, MUTED, KR)

# 5a: ALLOW 일치
d.tone(MID_X, 600, MID_W, MID_H, OK, r=6, op="12", sw=1.1)
d.t(MID_CX, 626, "5a ALLOW 일치", 13, OK, KR, weight=600)
d.t(MID_CX, 648, "sa/order-service-sa · POST", 11, MUTED, MONO)

# ── 4. 우측 종단 타원 (End Oval rx=28) ───────────────────────────────────────
d.tone(TERM_X, 276, TERM_W, TERM_H, BAD, r=28, op="14", sw=1.2)
d.t(TERM_CX, 304, "요청 즉시 차단", 13, BAD, KR, weight=600)
d.t(TERM_CX, 326, "후속 중단 · 앱 미전달", 13, INK, KR)

d.tone(TERM_X, 532, TERM_W, TERM_H, OK, r=28, op="14", sw=1.2)
d.t(TERM_CX, 560, "인가 통과", 13, OK, KR, weight=600)
d.t(TERM_CX, 582, "업스트림 앱 전달", 13, INK, KR)

# ── 5. 분기 라벨 (가로선 위 14px 이격, 세로선 우측 anchor="start") ───────────
d.t(404, 234, "거부", 13, BAD, KR, weight=600)
d.t(CX_L + 16, 314, "통과 · 미일치", 13, MUTED, KR, anchor="start")

d.t(404, 362, "일치", 13, BAD, KR, weight=600)
d.t(CX_L + 16, 442, "미일치", 13, MUTED, KR, anchor="start")

d.t(404, 490, "0개", 13, WARN, KR, weight=600)
d.t(CX_L + 16, 570, "1개 이상 (기본 거부)", 13, ACC, KR, anchor="start", weight=600)

d.t(404, 618, "일치", 13, OK, KR, weight=600)
d.t(CX_L + 16, 700, "미일치", 13, BAD, KR, anchor="start", weight=600)

# ── 6. 범례 (폭 960 이내) ───────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("평가 단계", INFO),
        ("기본 거부 전환", ACC),
        ("암묵적 허용", WARN),
        ("명시 허용 통과", OK),
        ("차단 · 403", BAD),
    ],
)

out = ASSETS / "05-02.authz-evaluation-flowchart.svg"
d.save(str(out))
print(f"wrote {out.name}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 503·504 수신 시 RESPONSE_FLAGS, istioctl pc endpoints, Envoy /stats 3단 분기 진단 흐름
"""테스트 중 503·504 응답 수신 시 RESPONSE_FLAGS 분기, istioctl pc endpoints, Envoy /stats 카운터로 원인을 증명하는 진단 플로우차트.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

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

W, H = 940, 892
assert W % 4 == 0 and H % 4 == 0

CX_L = 248   # 주 흐름 중심 x
CX_R = 696   # 우측 분기 판정 카드 중심 x
CARD_W = 368
CARD_H = 80
LEG_Y = 848
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "FLOWCHART · 503/504 TRIAGE BY RESPONSE_FLAGS & STATS",
    "503·504 응답의 RESPONSE_FLAGS·endpoints·/stats 판정 흐름",
    "테스트 호출에서 503 또는 504 응답을 받으면 먼저 액세스 로그 RESPONSE_FLAGS 를 확인한다. "
    "FI 면 fault.abort 로컬 중단(aborts_injected, router 미도달)이고, "
    "UT(통상 504)면 라우트 타임아웃(지연 주입 시험 시 하위 DI 및 delays_injected 대조, 재시도 소진 시 URX 동반)이다. "
    "UO 면 커넥션 풀 상한 초과(x-envoy-overloaded, upstream_rq_pending_overflow 또는 upstream_rq_active_overflow)이고, "
    "핵심 퇴출 분기인 UH 면 가용 정상 엔드포인트 0개 상태이므로 istioctl pc endpoints 의 OUTLIER CHECK FAILED 와 "
    "outlier_detection.ejections_active, ejections_enforced_total 로 퇴출을 최종 증명한다. "
    "그 밖(- 또는 URX 만)은 업스트림 응답이므로 다음 홉 1번부터 재판별하고, UF·UC·NR·NC 면 연결·라우팅 설정을 별도 점검한다.",
    lead="RESPONSE_FLAGS 로 원인을 가르고, istioctl pc endpoints 와 /stats 카운터로 최종 증명합니다",
)

# ── 1. 직각 연결선 먼저 그림 (z-order 규칙, 대각선 금지) ───────────────────
d.arrow([(CX_L, 156), (CX_L, 190)], INFO, "info")
d.arrow([(376, 238), (510, 238)], BAD, "bad")
d.arrow([(CX_L, 284), (CX_L, 322)], INFO, "info")
d.arrow([(376, 370), (510, 370)], INFO, "info")
d.arrow([(CX_L, 416), (CX_L, 454)], INFO, "info")
d.arrow([(376, 502), (510, 502)], WARN, "warn")
d.arrow([(CX_L, 548), (CX_L, 586)], ACC, "acc")
d.arrow([(376, 634), (510, 634)], OK, "ok")
d.arrow([(CX_L, 680), (CX_L, 722)], INFO, "info")

# ── 2. 좌측 주 흐름 도형 (Start Oval / Diamond 2~4 INFO, 5 유일 Focal ACC / Rect) ──
# Step 1: Start Oval (rx=24)
d.tone(84, 104, 328, 52, INFO, r=24, op="12", sw=1.1)
d.t(CX_L, 126, "1 시작: 호출 후 503 · 504 수신", 13, INK, KR, weight=600)
d.t(CX_L, 146, "kubectl logs -c istio-proxy", 12, INFO, MONO)

# Step 2: Diamond 1 — FI 분기 (INFO)
d1 = f"{CX_L},192 {CX_L + 128},238 {CX_L},284 {CX_L - 128},238"
d.o.append(f'<polygon points="{d1}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>')
d.t(CX_L, 232, "2 로컬 중단 분기", 13, INFO, KR, weight=600)
d.t(CX_L, 252, "FI 포함 여부", 13, INK, KR)

# Step 3: Diamond 2 — UT 분기 (INFO)
d2 = f"{CX_L},324 {CX_L + 128},370 {CX_L},416 {CX_L - 128},370"
d.o.append(f'<polygon points="{d2}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>')
d.t(CX_L, 364, "3 타임아웃 분기", 13, INFO, KR, weight=600)
d.t(CX_L, 384, "UT 여부 (통상 504)", 13, INK, KR)

# Step 4: Diamond 3 — UO 분기 (INFO)
d3 = f"{CX_L},456 {CX_L + 128},502 {CX_L},548 {CX_L - 128},502"
d.o.append(f'<polygon points="{d3}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>')
d.t(CX_L, 496, "4 서킷 풀 분기", 13, INFO, KR, weight=600)
d.t(CX_L, 516, "UO 포함 여부", 13, INK, KR)

# Step 5: Diamond 4 — 유일 Focal (UH 퇴출 분기, ACC 1곳)
d4 = f"{CX_L},588 {CX_L + 128},634 {CX_L},680 {CX_L - 128},634"
d.o.append(f'<polygon points="{d4}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>')
d.t(CX_L, 628, "5 퇴출 분기", 13, ACC, KR, weight=600)
d.t(CX_L, 648, "UH 포함 여부", 13, INK, KR)

# Step 6: 미분류 응답 (중립 카드 — - · URX vs UF·UC·NR·NC 분리)
d.box(72, 724, 352, 84, fill=PAPER2, stroke=MUTED, sw=1.1, r=6)
d.t(CX_L, 748, "6 미분류 (- · URX · UF · UC · NR · NC)", 13, INK, KR, weight=600)
d.t(CX_L, 772, "- · URX: 다음 홉 1번부터 재판별", 13, MUTED, KR)
d.t(CX_L, 794, "UF · UC · NR · NC: 연결·라우트 점검", 13, MUTED, KR)

# ── 3. 우측 판정 카드 (전부 r=6 통일, 4종 상태색 역할 분리) ────────────────
# 2a: FI 로컬 중단 (BAD)
d.tone(CX_R - CARD_W // 2, 198, CARD_W, CARD_H, BAD, r=6, op="12", sw=1.1)
d.t(CX_R, 222, "2a 로컬 중단 확정 (FI)", 13, BAD, KR, weight=600)
d.t(CX_R, 246, "fault.aborts_injected", 12, INK, MONO)
d.t(CX_R, 266, "router 미도달 · 재시도·퇴출 0", 13, MUTED, KR)

# 3a: UT 타임아웃 (INFO)
d.tone(CX_R - CARD_W // 2, 330, CARD_W, CARD_H, INFO, r=6, op="12", sw=1.1)
d.t(CX_R, 354, "3a 타임아웃 발동 (UT)", 13, INFO, KR, weight=600)
d.t(CX_R, 378, "주입 시 하위 DI · delays_injected", 13, INK, KR)
d.t(CX_R, 398, "재시도 소진 시 URX,UT 동반", 13, MUTED, KR)

# 4a: UO 커넥션 풀 초과 (WARN)
d.tone(CX_R - CARD_W // 2, 462, CARD_W, CARD_H, WARN, r=6, op="12", sw=1.1)
d.t(CX_R, 486, "4a 커넥션 풀 초과 (UO)", 13, WARN, KR, weight=600)
d.t(CX_R, 510, "x-envoy-overloaded 헤더 반환", 13, INK, KR)
d.t(CX_R, 530, "pending_overflow · active_overflow", 12, MUTED, MONO)

# 5a: UH 이상치 퇴출 확정 (OK, r=6 통일)
d.tone(CX_R - CARD_W // 2, 594, CARD_W, CARD_H, OK, r=6, op="12", sw=1.2)
d.t(CX_R, 618, "5a 이상치 퇴출 확정 (UH)", 13, OK, KR, weight=600)
d.t(CX_R, 642, "pc endpoints: OUTLIER CHECK FAILED", 12, INK, MONO)
d.t(CX_R, 662, "ejections_active · enforced_total", 12, MUTED, MONO)

# ── 4. 분기 라벨 (세로선 옆은 anchor="start", 가로선 위는 선에서 14px 이격) ─
d.t(444, 224, "FI 일치", 13, BAD, KR, weight=600)
d.t(CX_L + 16, 308, "FI 없음", 13, MUTED, KR, anchor="start")

d.t(444, 356, "UT 일치", 13, INFO, KR, weight=600)
d.t(CX_L + 16, 440, "UT 없음", 13, MUTED, KR, anchor="start")

d.t(444, 488, "UO 일치", 13, WARN, KR, weight=600)
d.t(CX_L + 16, 572, "UO 없음", 13, MUTED, KR, anchor="start")

d.t(444, 620, "UH 일치", 13, OK, KR, weight=600)
d.t(CX_L + 16, 706, "UH 없음", 13, MUTED, KR, anchor="start")

# ── 5. 범례 (폭 940 이내 여유 확보) ─────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("진단 · 타임아웃 UT", INFO),
        ("로컬 중단 FI", BAD),
        ("풀 초과 UO", WARN),
        ("핵심 퇴출 분기", ACC),
        ("퇴출 확정 UH", OK),
    ],
)

out = ASSETS / "03-03.verification-signal-tree.svg"
d.save(str(out))
print(f"wrote {out.name}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""HeavyKeeper 지수 감쇠 해시 배열과 크기 K Min-Heap 결합 Top-K 파이프라인.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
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

W, H = 980, 560
LEG_Y = 512
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


d = D(
    W,
    H,
    "DATA · 05_DATA/PROBABILISTIC · 01-01 · HEAVYKEEPER TOP-K",
    "HeavyKeeper 지수 감쇠와 Min-Heap 상위 K 추적 흐름",
    "사건 A에서 ip_D(+1)는 지문이 일치해 11에서 12로 오르고 크기 K=3 Min-Heap 최솟값 ip_C(11)를 넘어 진입하며 ip_C를 축출한다. "
    "별도 사건 B에서 ip_Z(+1)는 행 1의 ip_A(42, 감소 확률 약 1.2%)는 보호하고 행 2의 ip_M(2, 감소 확률 81%)은 2에서 1로 감쇠만 수행하며 0에 닿을 때만 교체한다.",
    lead="독립 TOPK.ADD 두 예시 (K=3 · decay=0.9) · 사건 A(ip_D 승급·축출)와 사건 B(ip_Z 행별 충돌 감쇠)",
)


def zone(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="5 4"/>'
    )
    sz = 13
    lw = round(text_w(label, sz) + 16)
    d.o.append(f'<rect x="{x + 12}" y="{y + 6}" width="{lw}" height="22" rx="3" fill="{PAPER}"/>')
    d.t(x + 20, y + 21, label, sz, c, KR if is_kr(label) else MONO, "start", 600)


# 1. Zones (52-56px corridors between zones; zero crossings across all 4 stages)
zone(16, 96, 152, 392, "1 · 입력 스트림", MUTED)
zone(224, 96, 264, 392, "2 · HeavyKeeper 배열", MUTED)
zone(540, 96, 188, 392, "3 · Min-Heap (K=3)", MUTED)
zone(784, 96, 180, 392, "4 · 출력·축출", MUTED)

# 2. Orthogonal connectors (drawn behind boxes; ZERO crossings, distinct attach points)
# Stage 1 -> Stage 2
d.arrow([(152, 196), (240, 196)], OK, "ok", 1.6)
d.arrow([(152, 344), (184, 344), (184, 316), (240, 316)], WARN, "warn", 1.5)
d.arrow([(152, 376), (184, 376), (184, 420), (240, 420)], INFO, "info", 1.5)

# Stage 2 -> Stage 3 (FOCAL handoff: ip_D maxCount=12 >= heapMin 11)
d.arrow([(472, 196), (556, 196)], ACC, "acc", 1.7)

# Stage 3 -> Stage 4 TOP (Evicted item: straight horizontal, ZERO crossing)
d.arrow([(712, 196), (800, 196)], BAD, "bad", 1.6)

# Stage 3 internal (Root swap -> heapifyDown)
d.arrow([(634, 240), (634, 296)], ACC, "acc", 1.5)

# Stage 3 -> Stage 4 BOTTOM (TOPK.LIST result: straight horizontal, ZERO crossing)
d.arrow([(712, 360), (800, 360)], OK, "ok", 1.6)

# 3. Stage 1 nodes (Two independent TOPK.ADD events)
d.box(32, 156, 120, 80, PAPER2, OK, 1.2)
d.t(92, 184, "시작 A: ip_D", 13, OK, KR, "middle", 600)
d.t(92, 206, "TOPK.ADD (+1)", 12, INK, MONO, "middle")
d.t(92, 224, "지문 일치 승급", 13, MUTED, KR, "middle")

d.box(32, 320, 120, 80, PAPER2, INFO, 1.1)
d.t(92, 348, "사건 B: ip_Z", 13, INFO, KR, "middle", 600)
d.t(92, 370, "TOPK.ADD (+1)", 12, INK, MONO, "middle")
d.t(92, 388, "별도 충돌 예시", 13, MUTED, KR, "middle")

# 4. Stage 2 nodes (HeavyKeeper fingerprint + exponential decay buckets)
d.tone(240, 152, 232, 88, OK, r=6, op="14", sw=1.3)
d.t(356, 176, "지문 일치 (fp=ip_D)", 13, OK, KR, "middle", 600)
d.t(356, 200, "C: 11 → 12 (+1 증가)", 12, INK, MONO, "middle", 600)
d.t(356, 224, "maxCount = 12 산출", 13, MUTED, KR, "middle")

d.tone(240, 276, 232, 80, WARN, r=6, op="12", sw=1.1)
d.t(356, 300, "행 1 충돌 (fp=ip_A)", 13, WARN, KR, "middle", 600)
d.t(356, 322, "감소 확률 0.9^42 ≈ 1.2%", 13, INK, KR, "middle")
d.t(356, 342, "C=42 유지 (강한 보호)", 13, MUTED, KR, "middle")

d.box(240, 380, 232, 80, PAPER2, INFO, 1.1)
d.t(356, 404, "행 2 충돌 (fp=ip_M)", 13, INFO, KR, "middle", 600)
d.t(356, 426, "감소 확률 0.9^2 = 81%", 13, INK, KR, "middle")
d.t(356, 446, "C: 2 → 1 (감쇠만, 0이면 교체)", 13, MUTED, KR, "middle")

# 5. Stage 3 nodes (Min-Heap K=3, FOCAL = 1 ACC box)
d.tone(556, 152, 156, 88, ACC, r=6, op="14", sw=1.5)
d.t(634, 176, "힙 루트 비교", 13, ACC, KR, "middle", 600)
d.t(634, 200, "12 ≥ heapMin(11)", 12, INK, MONO, "middle", 600)
d.t(634, 224, "ip_C(11) 교체 확정", 13, INK, KR, "middle")

d.box(556, 296, 156, 128, PAPER2, OK, 1.2)
d.t(634, 322, "갱신된 Min-Heap", 13, OK, KR, "middle", 600)
d.t(634, 348, "root: ip_D (12)", 12, INK, MONO, "middle", 600)
d.t(634, 372, "node: ip_B (25)", 12, MUTED, MONO, "middle")
d.t(634, 396, "node: ip_A (42)", 12, MUTED, MONO, "middle")

# 6. Stage 4 nodes (TOP: Evicted item aligned with root swap; BOTTOM: TOPK.LIST aligned with heap)
d.tone(800, 160, 148, 72, BAD, r=6, op="14", sw=1.2)
d.t(874, 188, "축출 항목 반환", 13, BAD, KR, "middle", 600)
d.t(874, 214, "dropped: ip_C", 12, INK, MONO, "middle", 600)

d.tone(800, 304, 148, 112, OK, r=6, op="12", sw=1.2)
d.t(874, 330, "TOPK.LIST 결과", 13, OK, KR, "middle", 600)
d.t(874, 354, "1. ip_A (42)", 12, INK, MONO, "middle")
d.t(874, 376, "2. ip_B (25)", 12, INK, MONO, "middle")
d.t(874, 398, "3. ip_D (12)", 12, INK, MONO, "middle")

# 7. Step numbers in open corridors (Event A: A1-A5, Event B: B1-B2; clear of borders & arrows)
d.t(196, 182, "A1 일치", 13, OK, KR, "middle", 600)
d.t(196, 300, "B1 행 1", 13, WARN, KR, "middle", 600)
d.t(196, 440, "B2 행 2", 13, INFO, KR, "middle", 600)
d.t(514, 182, "A2 승급", 13, ACC, KR, "middle", 600)
d.t(756, 182, "A3 축출", 13, BAD, KR, "middle", 600)
d.t(648, 272, "A4 재정렬", 13, ACC, KR, "start", 600)
d.t(756, 346, "A5 조회", 13, OK, KR, "middle", 600)

# 8. Legend
d.legend(
    LEG_Y,
    [
        ("저빈도 감쇠", INFO),
        ("지문 일치·유지", OK),
        ("고빈도 보호", WARN),
        ("힙 승급 판정", ACC),
        ("축출 반환", BAD),
    ],
)

out_path = ASSETS / "01-01.cms-topk-pipeline.svg"
d.save(str(out_path))
print(f"saved {out_path.name}")

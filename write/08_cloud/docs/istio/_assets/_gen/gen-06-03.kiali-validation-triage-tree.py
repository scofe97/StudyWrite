#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — Kiali 그래프 이상·KIAxxxx 검증 경고·Ambient L7 누락·5xx 배지에서 원인 리소스와 FQDN 교정·CI 사전 차단으로 분기하는 진단 흐름
"""Kiali 그래프 이상 징후와 KIAxxxx 설정 검증 경고에서 출발해 교차 리소스 결함 원인과 조치 지점, 조치 후 재검증 및 사전 차단으로 분기하는 진단 플로우차트.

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

W, H = 960, 892
assert W % 4 == 0 and H % 4 == 0

CX_L = 248   # 좌측 주 분기 척추 중심 x
CX_R = 696   # 우측 조치 카드 중심 x
CARD_W = 368
CARD_H = 80
BUS_X = 916  # 우측 조치 후 재확인 점선 버스 x
LEG_Y = 848
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "FLOWCHART · KIALI ANOMALY & KIA VALIDATION TRIAGE",
    "Kiali 그래프 이상·KIAxxxx 검증 경고 진단 분기 흐름",
    "Kiali 대시보드에서 이상 징후를 발견하면 먼저 그래프 공백이나 unknown 노드 여부를 확인해 "
    "트래픽 부재(Idle Edges), app·version(canonical_service) 라벨 누락, Telemetry 라벨 삭제, 네임스페이스 접근 제한을 가른다(2->2a). "
    "다음 핵심 분기인 Istio Config KIAxxxx 아이콘이 보이면 KIA1107(없는 subset), KIA0207(mTLS 불일치), "
    "KIA0601(포트 명명), KIA1106(중복 Warn) 등 교차 리소스 참조 결함을 즉시 수정한다(3->3a). "
    "Ambient 네임스페이스의 이중 엣지나 L7 미적용은 KIA1109·KIA0109·KIA1317 경고에 따라 istio.io/use-waypoint 등록 및 "
    "Traffic Ambient Waypoint 필터로 해결한다(4->4a). 붉은 5xx 엣지와 정책 배지가 보이면 Traces·Envoy 탭과 istioctl proxy-config로 확정한다(5->5a). "
    "2a~5a 조치 뒤에는 Graph·Istio Config 갱신을 재확인하고 복합 증상이면 다음 분기를 이어 점검한다. "
    "화면상 정상이지만 이상이 지속되면 단축 호스트명(svc.ns)을 FQDN으로 교정하고, 배포 전 교차 오류는 CI의 istioctl analyze --use-kube=false로 사전 차단한다(6).",
    lead="그래프 공백·KIAxxxx 경고·Ambient L7·5xx 배지 순으로 교차 리소스 결함과 조치를 분기합니다",
)

# ── 1. 직각 연결선 먼저 그림 (z-order 규칙, 대각선 금지) ───────────────────
d.arrow([(CX_L, 156), (CX_L, 190)], INFO, "info")
d.arrow([(376, 238), (510, 238)], WARN, "warn")
d.arrow([(CX_L, 284), (CX_L, 322)], ACC, "acc")
d.arrow([(376, 370), (510, 370)], BAD, "bad")
d.arrow([(CX_L, 416), (CX_L, 454)], INFO, "info")
d.arrow([(376, 502), (510, 502)], WARN, "warn")
d.arrow([(CX_L, 548), (CX_L, 586)], INFO, "info")
d.arrow([(376, 634), (510, 634)], OK, "ok")
d.arrow([(CX_L, 680), (CX_L, 722)], INFO, "info")

# 조치(2a~5a) -> 조치 후 재확인 점선 버스 (교차 0, 대각선 0, 최소 길이 >= 36px)
rx = CX_R + CARD_W // 2  # 880
d.line(rx, 238, BUS_X, 238, OK, 1.2, dash="5 4")
d.line(rx, 370, BUS_X, 370, OK, 1.2, dash="5 4")
d.line(rx, 502, BUS_X, 502, OK, 1.2, dash="5 4")
d.arrow([(BUS_X, 238), (BUS_X, 766), (rx + 2, 766)], OK, "ok", 1.2, "5 4")
d.arrow([(CX_R, 674), (CX_R, 722)], OK, "ok", 1.2, "5 4")

# ── 2. 좌측 주 흐름 도형 (Start Oval / Diamond 3 유일 Focal ACC / Fallback) ─
# Step 1: Start Oval (rx=24)
d.tone(84, 104, 328, 52, INFO, r=24, op="12", sw=1.1)
d.t(CX_L, 126, "1 시작: Kiali 이상", 13, INK, KR, weight=600)
d.t(CX_L, 146, "Graph·Config·Overview", 12, INFO, MONO)

# Step 2: Diamond 1 — 그래프 공백·unknown 분기 (INFO)
d1 = f"{CX_L},192 {CX_L + 128},238 {CX_L},284 {CX_L - 128},238"
d.o.append(f'<polygon points="{d1}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>')
d.t(CX_L, 232, "2 그래프 공백 분기", 13, INFO, KR, weight=600)
d.t(CX_L, 252, "빈 화면·unknown 여부", 13, INK, KR)

# Step 3: Diamond 2 — 유일 Focal (KIAxxxx 교차 검증 분기, ACC 1곳)
d2 = f"{CX_L},324 {CX_L + 128},370 {CX_L},416 {CX_L - 128},370"
d.o.append(f'<polygon points="{d2}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>')
d.t(CX_L, 364, "3 KIA 검증 분기", 13, ACC, KR, weight=600)
d.t(CX_L, 384, "Config Error·Warn 여부", 13, INK, KR)

# Step 4: Diamond 3 — Ambient 이중 엣지·L7 미적용 분기 (INFO)
d3 = f"{CX_L},456 {CX_L + 128},502 {CX_L},548 {CX_L - 128},502"
d.o.append(f'<polygon points="{d3}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>')
d.t(CX_L, 496, "4 Ambient L7 분기", 13, INFO, KR, weight=600)
d.t(CX_L, 516, "이중선·Waypoint 여부", 13, INK, KR)

# Step 5: Diamond 4 — 붉은 5xx 엣지·정책 배지 분기 (INFO)
d4 = f"{CX_L},588 {CX_L + 128},634 {CX_L},680 {CX_L - 128},634"
d.o.append(f'<polygon points="{d4}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>')
d.t(CX_L, 628, "5 5xx·배지 분기", 13, INFO, KR, weight=600)
d.t(CX_L, 648, "붉은 엣지·배지 여부", 13, INK, KR)

# Step 6: 미탐지 FQDN 교정 & CI 사전 차단 분리 카드 (INFO 테두리 통일)
d.box(72, 724, 352, 84, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(CX_L, 748, "6 미탐지·CI 사전 차단", 13, INK, KR, weight=600)
d.t(CX_L, 772, "단축 호스트(svc.ns) → FQDN 교정", 13, MUTED, KR)
d.t(CX_L, 794, "CI: istioctl analyze --use-kube=false", 11, MUTED, MONO)

# ── 3. 우측 판정·조치 카드 (전부 r=6 통일, 좌측 INFO 척추와 색 역할 분리) ───
# 2a: 그래프 공백·unknown 조치 (WARN)
d.tone(CX_R - CARD_W // 2, 198, CARD_W, CARD_H, WARN, r=6, op="12", sw=1.1)
d.t(CX_R, 222, "2a 메트릭·라벨 점검", 13, WARN, KR, weight=600)
d.t(CX_R, 246, "Idle Edges·app·version 라벨", 13, INK, KR)
d.t(CX_R, 266, "Telemetry·discovery 점검", 13, MUTED, KR)

# 3a: KIAxxxx 교차 리소스 결함 조치 (BAD — Error·Warn 병기)
d.tone(CX_R - CARD_W // 2, 330, CARD_W, CARD_H, BAD, r=6, op="12", sw=1.1)
d.t(CX_R, 354, "3a 교차 결함(Error·Warn)", 13, BAD, KR, weight=600)
d.t(CX_R, 378, "KIA1107(subset)·KIA0207(mTLS)", 12, INK, MONO)
d.t(CX_R, 398, "KIA0601(포트)·KIA1106(중복 Warn)", 13, MUTED, KR)

# 4a: Ambient L7 Waypoint·필터 조치 (WARN — KIA1109·0109·1317 경고 계열)
d.tone(CX_R - CARD_W // 2, 462, CARD_W, CARD_H, WARN, r=6, op="12", sw=1.1)
d.t(CX_R, 486, "4a Waypoint 등록·필터", 13, WARN, KR, weight=600)
d.t(CX_R, 510, "KIA1109·KIA0109·KIA1317", 12, INK, MONO)
d.t(CX_R, 530, "use-waypoint·Ambient 필터", 13, MUTED, KR)

# 5a: 5xx 엣지·배지 심층 진단 (OK)
d.tone(CX_R - CARD_W // 2, 594, CARD_W, CARD_H, OK, r=6, op="12", sw=1.2)
d.t(CX_R, 618, "5a 배지·프록시 확정", 13, OK, KR, weight=600)
d.t(CX_R, 642, "CB·Fault·VS·Traces 대조", 13, INK, KR)
d.t(CX_R, 662, "Envoy 탭·istioctl proxy-config", 13, MUTED, KR)

# 조치 후 재확인 카드 (우하단, OK 점선 테두리)
d.o.append(
    f'<rect x="{CX_R - CARD_W // 2}" y="724" width="{CARD_W}" height="84" rx="6" '
    f'fill="{OK}10" stroke="{OK}" stroke-width="1.1" stroke-dasharray="5 4"/>'
)
d.t(CX_R, 748, "조치 후 재확인", 13, OK, KR, weight=600)
d.t(CX_R, 772, "Graph·Config 갱신 확인", 13, INK, KR)
d.t(CX_R, 794, "복합 증상 시 다음 분기 계속", 13, MUTED, KR)

# ── 4. 분기 라벨 (세로선 옆 anchor="start", 가로선 위 선에서 14px 이격) ────
d.t(444, 224, "공백·unknown", 13, WARN, KR, weight=600)
d.t(CX_L + 16, 308, "그래프 정상", 13, MUTED, KR, anchor="start")

d.t(444, 356, "KIA 아이콘", 13, BAD, KR, weight=600)
d.t(CX_L + 16, 440, "검증 정상", 13, MUTED, KR, anchor="start")

d.t(444, 488, "Ambient 이상", 13, WARN, KR, weight=600)
d.t(CX_L + 16, 572, "해당 없음", 13, MUTED, KR, anchor="start")

d.t(444, 620, "5xx·배지", 13, OK, KR, weight=600)
d.t(CX_L + 16, 706, "화면상 정상·이상 지속", 13, MUTED, KR, anchor="start")

# ── 5. 범례 (폭 960 이내 여유 확보) ─────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("진단 분기·사전 차단", INFO),
        ("핵심 KIA 분기", ACC),
        ("공백·Ambient 경고", WARN),
        ("교차 결함(E·W)", BAD),
        ("프록시 확정", OK),
    ],
)

out = ASSETS / "06-03.kiali-validation-triage-tree.svg"
d.save(str(out))
print(f"wrote {out.name}")

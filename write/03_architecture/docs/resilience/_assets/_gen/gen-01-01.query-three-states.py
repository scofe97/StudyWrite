#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
"""요청 Loading 뒤 결과 3상태 전이와 HTTP 200 응답 스키마 검증 상태 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 508
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "QUERY CONTRACT · 3-STATE OUTCOMES",
    "요청 Loading 뒤 결과 3상태 전이와 검증",
    "GET /api/v1/resources 요청이 Loading을 거쳐 타임아웃·연결 실패 시 곧장 Unknown으로 전환되고, 응답 수신 시 HTTP 200·Content-Type·scope 일치·items 배열 검증 관문을 통과해 Loaded·Empty·Unknown 3상태로 갈라지며, Unknown에서 수동 재시도 시 캐시가 없을 때만 Loading으로 돌아가고 이전 캐시가 있으면 성공 전까지 Unknown을 유지한다.",
    lead="요청 중 Loading을 거친 뒤 결과를 Loaded·Empty·Unknown 3상태로 나누고, 실패·오류 시 선택을 차단합니다",
)

# 시작 요청 트리거
d.t(24, 108, "시작: GET /api/v1/resources", 12, INFO, KR, "start", 600)

# 시작 점 (State Machine Start dot)
d.o.append(f'<circle cx="36" cy="224" r="6" fill="{INK}"/>')

# 1 요청 -> Loading
d.arrow([(44, 224), (104, 224)], INFO, "info", sw=1.5)
d.t(74, 210, "1 요청", 12, INFO, KR, "middle", 600)

# Loading 상태 상자
d.tone(104, 184, 128, 80, INFO, r=8, op="12", sw=1.1)
d.t(168, 210, "Loading", 14, INK, MONO, "middle", 600)
d.t(168, 232, "로딩 표시만", 12, MUTED, KR)
d.t(168, 252, "0건 표기 금지", 12, INFO, KR)

# 2a 응답 수신 -> 검증 관문
d.arrow([(232, 224), (300, 224)], INFO, "info", sw=1.5)
d.t(266, 210, "2a 응답", 12, INFO, KR, "middle", 600)

# 상태·스키마 검증 관문 (focal 1곳: ACC)
d.tone(300, 168, 172, 112, ACC, r=8, op="14", sw=1.4)
d.t(386, 194, "상태·스키마 검증", 14, ACC, KR, "middle", 600)
d.t(386, 216, "HTTP 200", 12, INK, MONO)
d.t(386, 236, "Content-Type JSON", 11, MUTED, MONO)
d.t(386, 258, "scope 일치 · items[]", 12, INK, KR)

# 3a Loaded 분기 (OK)
d.arrow([(472, 196), (500, 196), (500, 140), (644, 140)], OK, "ok", sw=1.5)
d.t(572, 128, "3a 200 · items[2]", 11, OK, MONO, "middle", 600)
d.tone(644, 100, 244, 80, OK, r=8, op="12", sw=1.1)
d.t(766, 126, "Loaded · 결과 있음", 14, OK, KR, "middle", 600)
d.t(766, 148, "목록 2건 · lastSuccessAt", 12, INK, KR)
d.t(766, 168, "선택 허용", 12, MUTED, KR)

# 3b Empty 분기 (INFO)
d.arrow([(472, 224), (644, 224)], INFO, "info", sw=1.5)
d.t(558, 212, "3b 200 · items: []", 11, INFO, MONO, "middle", 600)
d.tone(644, 188, 244, 80, INFO, r=8, op="12", sw=1.1)
d.t(766, 214, "Empty · 성공 0건", 14, INFO, KR, "middle", 600)
d.t(766, 236, "0건 안내 · 오류 없음", 12, INK, KR)
d.t(766, 256, "선택 비활성", 12, MUTED, KR)

# 3c 비-200·스키마·범위 오류 -> Unknown (BAD)
d.arrow([(472, 252), (500, 252), (500, 320), (644, 320)], BAD, "bad", sw=1.5)
d.t(572, 308, "3c 비-200·스키마·범위", 12, BAD, KR, "middle", 600)

# 2b 타임아웃·연결 실패 -> Loading에서 곧장 Unknown (BAD dashed)
d.arrow([(196, 264), (196, 364), (644, 364)], BAD, "bad", sw=1.5, dash="4 3")
d.t(412, 352, "2b 타임아웃·연결 실패", 12, BAD, KR, "middle", 600)

# Unknown 상태 상자 (BAD)
d.tone(644, 292, 244, 96, BAD, r=8, op="14", sw=1.2)
d.t(766, 318, "Unknown · 상태 모름", 14, BAD, KR, "middle", 600)
d.t(766, 342, "개수 '—' · 원인 · 재시도", 12, INK, KR)
d.t(766, 366, "Stale 흐림 · 선택 차단", 12, WARN, KR)

# 4 수동 재시도 복귀 (WARN dashed): 캐시 없을 때만 Loading, 이전 캐시 유지 시 Unknown
d.arrow([(766, 388), (766, 424), (140, 424), (140, 264)], WARN, "warn", sw=1.4, dash="5 4")
d.t(452, 412, "4 다시 시도 · 캐시 없을 때 Loading (이전 캐시: Unknown 유지)", 12, WARN, KR, "middle", 600)

LEG_Y = 456
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("진행·0건", INFO),
        ("검증 관문", ACC),
        ("정상 목록", OK),
        ("Unknown", BAD),
        ("Stale·재시도", WARN),
    ],
)

out = d.save("01-01.query-three-states.svg")
print("wrote", out)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""변경 영향도 조회의 도메인 Fail-Closed와 읽기 대체 분기 순서도.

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

W, H = 920, 656
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "DOMAIN FAIL-CLOSED · DECISION FLOW",
    "변경 영향도 조회의 Fail-Closed와 읽기 대체 분기",
    "자원 조회·변경 요청에서 일반 읽기 전용 화면은 Stale 캐시나 불러오지 못함 자리표시로 제한적 대체를 허용하고, 변경·판정·경보 전 조회는 200·스키마·범위·신선도 검증을 통과한 0개일 때만 삭제를 접수하며 접수 후 폴링 상한 초과 시 확인 불가·재전송 금지를 적용하고, 연결 1개 이상은 정상 차단, 실패·오류는 도메인 Fail-Closed로 차단한다.",
    lead="변경·판정 전 조회는 검증 통과 0개일 때만 진행하고, 연결 존재·확인 불가와 일반 읽기를 엄격히 가릅니다",
)


def diamond(cx, cy, hw, hh, color, op="12", sw=1.1):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{color}{op}" stroke="{color}" stroke-width="{sw}"/>')


# 시작 타원 (Oval rx=20)
d.tone(56, 100, 232, 40, INFO, r=20, op="14", sw=1.1)
d.t(172, 125, "시작: 자원 조회·변경 요청", 13, INK, KR, "middle", 600)

# 1 요청 분류
d.arrow([(172, 140), (172, 184)], INFO, "info", sw=1.5)
d.t(184, 166, "1 요청 분류", 12, INFO, KR, "start", 600)

# 분기 1: 변경·판정·경보용 사전 조회인가
diamond(172, 228, 116, 44, INFO, op="12", sw=1.1)
d.t(172, 222, "변경·판정·경보용", 12, INK, KR, "middle", 600)
d.t(172, 242, "사전 조회?", 12, INFO, KR, "middle", 600)

# 2a 아니오 -> 읽기 화면 제한적 대체 (INFO)
d.arrow([(288, 228), (420, 228)], INFO, "info", sw=1.5)
d.t(354, 214, "2a 아니오 · 읽기", 12, INFO, KR, "middle", 600)

d.tone(420, 188, 472, 80, INFO, r=6, op="12", sw=1.1)
d.t(656, 214, "읽기 화면 제한적 대체", 14, INFO, KR, "middle", 600)
d.t(656, 236, "Stale 캐시 · '불러오지 못함' (0건 금지)", 12, INK, KR)
d.t(656, 256, "오래됨 시각 · 선택 및 변경 비활성", 12, MUTED, KR)

# 2b 예 -> 변경 영향도 검증 (ACC)
d.arrow([(172, 272), (172, 324)], ACC, "acc", sw=1.5)
d.t(184, 302, "2b 예 · 변경·판정", 12, ACC, KR, "start", 600)

# 분기 2 (focal 1곳: ACC): 연결 포트 검증
diamond(172, 372, 128, 48, ACC, op="14", sw=1.5)
d.t(172, 366, "연결 포트 검증", 13, ACC, KR, "middle", 600)
d.t(172, 386, "200·스키마·범위·신선도", 12, INK, KR, "middle", 600)

# 3a 0개 확정 -> 삭제 접수 (OK)
d.arrow([(300, 372), (324, 372), (324, 324), (420, 324)], OK, "ok", sw=1.5)
d.t(372, 312, "3a 0개 · 통과", 12, OK, KR, "middle", 600)

d.tone(420, 284, 240, 80, OK, r=6, op="12", sw=1.1)
d.t(540, 310, "영향 없음 · 202 접수", 14, OK, KR, "middle", 600)
d.t(540, 332, '{"ports": []}', 11, INK, MONO)
d.t(540, 352, "범위·신선도 확인 후 실행", 12, MUTED, KR)

# 4 접수 후 폴링 상한 초과 -> 확인 불가 · 재전송 금지 (BAD)
d.arrow([(660, 324), (704, 324)], BAD, "bad", sw=1.5, dash="4 3")
d.t(682, 312, "4 상한", 12, BAD, KR, "middle", 600)

d.tone(704, 284, 188, 80, BAD, r=6, op="14", sw=1.1)
d.t(798, 310, "접수 후 상한 초과", 13, BAD, KR, "middle", 600)
d.t(798, 332, "확인 불가(Unknown)", 12, INK, KR)
d.t(798, 352, "자동 재전송 금지", 12, MUTED, KR)

# 3b 1개 이상 -> 연결 있음 정상 차단 (WARN)
d.arrow([(172, 420), (172, 444), (420, 444)], WARN, "warn", sw=1.5)
d.t(296, 432, "3b 1개 이상 · 연결", 12, WARN, KR, "middle", 600)

d.tone(420, 404, 472, 80, WARN, r=6, op="12", sw=1.1)
d.t(656, 430, "연결 있음 · 정상 차단", 14, WARN, KR, "middle", 600)
d.t(656, 452, '{"ports": ["port-01"]}', 11, INK, MONO)
d.t(656, 472, "연결 목록 표시 · 분리 안내", 12, MUTED, KR)

# 3c 실패·타임아웃·오류 -> 도메인 Fail-Closed 차단 (BAD)
d.arrow([(44, 372), (20, 372), (20, 548), (420, 548)], BAD, "bad", sw=1.5)
d.t(220, 536, "3c 실패·타임아웃·오류", 12, BAD, KR, "middle", 600)

d.tone(420, 508, 472, 80, BAD, r=6, op="14", sw=1.2)
d.t(656, 534, "도메인 Fail-Closed · 차단", 14, BAD, KR, "middle", 600)
d.t(656, 556, "401·5xx·타임아웃·스키마·STALE", 12, INK, KR)
d.t(656, 576, "확인 불가 표시 · 0개 오판 금지", 12, MUTED, KR)

LEG_Y = 608
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("요청·일반 읽기", INFO),
        ("영향 검증", ACC),
        ("0개 진행", OK),
        ("연결 있음 차단", WARN),
        ("Fail-Closed·Unknown", BAD),
    ],
)

out = d.save("01-01.fail-closed-impact-check.svg")
print("wrote", out)

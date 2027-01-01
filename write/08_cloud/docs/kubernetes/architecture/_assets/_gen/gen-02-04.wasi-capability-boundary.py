#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""WASI 기본 거부 권한 경계와 Spin 허용 관문 흐름도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
Wasm 컴포넌트의 외부 접근(아웃바운드 네트워크 3단 관문, files 읽기 전용 스냅샷,
컴포넌트별 variables 매핑)이 기본 거부 아래 어떤 순서로 통과·차단되는지 보인다.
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


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def oval(d, x, y, w, h, label, c=INFO):
    d.tone(x, y, w, h, c, r=20, op="14", sw=1.3)
    d.t(x + w / 2, y + h / 2 + 5, label, 13, INK, KR if has_kr(label) else MONO, "middle", 600)


def step_box(d, x, y, w, h, title, sub, c=INFO):
    d.tone(x, y, w, h, c, r=6, op="12", sw=1.2)
    cx = x + w / 2
    d.t(cx, y + h / 2 - 4, title, 13, c, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + h / 2 + 15, sub, 12, MUTED, KR if has_kr(sub) else MONO, "middle", 400)


def diamond(d, cx, cy, hw, hh, line1, line2, c=INFO, focal=False):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    op = "18" if focal else "12"
    sw = 1.5 if focal else 1.2
    d.o.append(f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>')
    d.t(cx, cy - 3, line1, 12, INK, KR if has_kr(line1) else MONO, "middle", 600)
    d.t(cx, cy + 14, line2, 12, c if focal else MUTED, KR if has_kr(line2) else MONO, "middle", 500)


def badge(d, cx, cy, txt, c):
    w = 24 if len(txt) <= 1 else 30
    d.o.append(
        f'<rect x="{cx - w / 2}" y="{cy - 9}" width="{w}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(cx, cy + 4, txt, 11, c, MONO, "middle", 600)


def draw_zone_right(d, x, y, w, h, label):
    """유입 화살표(좌측)를 피하기 위해 존 라벨을 우측 상단에 배치."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + w - 16, y + 20, label, 12, MUTED, KR if has_kr(label) else MONO, "end", 600)


W, H = 920, 720
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "WASI · CAPABILITY BOUNDARY · SPIN.TOML",
    "WASI 기본 거부와 권한 허용 관문",
    "Wasm 컴포넌트의 외부 네트워크 요청이 allowed_outbound_hosts, TLS CA 번들, Pod NetworkPolicy 세 관문을 순서대로 통과하며, 파일과 변수도 명시 허용만 통과하는 흐름",
    lead="기본 거부 아래 아웃바운드 3단 관문, files 읽기 전용 스냅샷, 컴포넌트별 variables 매핑을 통과해야 접근 허용"
)

# ── 1. 구획 (라벨은 우측 상단 정렬로 유입 화살표 완전 회피) ──────────────────
draw_zone_right(d, 24, 176, 488, 472, "OUTBOUND NETWORK · HTTP/DB/TCP/UDP")
draw_zone_right(d, 548, 176, 348, 212, "FILESYSTEM · files")
draw_zone_right(d, 548, 424, 348, 224, "VARIABLES · [variables]")

# ── 2. 직교 화살표 ────────────────────────────────────────────────────────
# Start -> 분배 버스 (y=156)
d.path("M 460 136 V 156", INFO, 1.4)
# 버스 -> 좌측 네트워크 관문 1 (x=180)
d.path("M 460 156 H 188 Q 180 156 180 164 V 208", INFO, 1.4, m="info")
# 버스 -> 우측 파일 관문 (x=640)
d.path("M 460 156 H 632 Q 640 156 640 164 V 210", INFO, 1.4, m="info")
# 버스 -> 중앙 통로(x=530) -> 우측 변수 관문 (x=640)
d.path("M 530 156 V 398 Q 530 406 538 406 H 632 Q 640 406 640 414 V 454", INFO, 1.4, m="info")

# 좌측 네트워크 3단 관문 (center x=180, hw=136 -> right tip 316, BAD box at 372)
# 1. allowed_outbound_hosts -> No (우측 차단) / Yes (하단 CA 검증)
d.path("M 316 250 H 370", BAD, 1.4, m="bad")
d.t(343, 240, "미일치", 12, BAD, KR, "middle", 600)
d.path("M 180 290 V 338", OK, 1.4, m="ok")
badge(d, 152, 314, "1", OK)
d.t(192, 318, "허용", 12, OK, KR, "start", 600)

# 2. TLS CA -> No (우측 실패) / Yes (하단 NetworkPolicy)
d.path("M 316 378 H 370", BAD, 1.4, m="bad")
d.t(343, 368, "미마운트", 12, BAD, KR, "middle", 600)
d.path("M 180 418 V 466", OK, 1.4, m="ok")
badge(d, 152, 442, "2", OK)
d.t(192, 446, "검증 통과", 12, OK, KR, "start", 600)

# 3. NetworkPolicy -> No (우측 차단) / Yes (최종 통과)
d.path("M 316 506 H 370", BAD, 1.4, m="bad")
d.t(343, 496, "차단", 12, BAD, KR, "middle", 600)
d.path("M 180 546 V 582", OK, 1.4, m="ok")
badge(d, 152, 564, "3", OK)
d.t(192, 568, "허용", 12, OK, KR, "start", 600)

# 우측 상단: files (center x=640, hw=80 -> right tip 720, BAD box at 772, 52px 갭)
d.path("M 720 248 H 770", BAD, 1.4, m="bad")
d.t(745, 238, "없음", 12, BAD, KR, "middle", 600)
d.path("M 640 284 V 320", OK, 1.4, m="ok")
d.t(652, 306, "포함", 12, OK, KR, "start", 600)

# 우측 하단: variables (center x=640, hw=80 -> right tip 720, BAD box at 772, 52px 갭)
d.path("M 720 492 H 770", BAD, 1.4, m="bad")
d.t(745, 482, "미매핑", 12, BAD, KR, "middle", 600)
d.path("M 640 528 V 572", OK, 1.4, m="ok")
d.t(652, 554, "매핑됨", 12, OK, KR, "start", 600)

# ── 3. 노드 ──────────────────────────────────────────────────────────────
oval(d, 256, 96, 408, 40, "시작: Wasm 컴포넌트 외부 자원 접근 (기본 거부)", c=INFO)

# 좌측 네트워크 관문
diamond(d, 180, 250, 136, 40, "allowed_outbound_hosts", "호스트·스킴 일치?", c=ACC, focal=True)
step_box(d, 372, 226, 124, 48, "즉시 차단", "Spin 호스트 거부", c=BAD)

diamond(d, 180, 378, 136, 40, "HTTPS 시 CA 번들", "spin-ca 마운트?", c=INFO)
step_box(d, 372, 354, 124, 48, "TLS 실패", "issuer 검증 오류", c=BAD)

diamond(d, 180, 506, 136, 40, "Pod NetworkPolicy", "이그레스 허용?", c=INFO)
step_box(d, 372, 482, 124, 48, "네트워크 차단", "Pod 밖 드롭", c=BAD)

oval(d, 68, 584, 224, 44, "외부 네트워크 요청 통과", c=OK)

# 우측 파일 관문
diamond(d, 640, 248, 80, 36, "files 스냅샷", "경로 포함?", c=INFO)
step_box(d, 772, 224, 112, 48, "접근 불가", "호스트 격리", c=BAD)
step_box(d, 560, 322, 160, 52, "읽기 전용 마운트", "쓰기 기본 차단", c=OK)

# 우측 변수 관문
diamond(d, 640, 492, 80, 36, "컴포넌트 변수", "매핑 선언?", c=INFO)
step_box(d, 772, 468, 112, 48, "읽기 거부", "Secret 비노출", c=BAD)
step_box(d, 560, 574, 160, 52, "Secret 값 주입", "최소 컴포넌트", c=OK)

# ── 4. 범례 ──────────────────────────────────────────────────────────────
LEG_Y = 672
assert H - (LEG_Y + 24) >= 16
d.legend(LEG_Y, [
    ("검증 관문", INFO),
    ("Spin 아웃바운드 목록", ACC),
    ("명시 허용 통과", OK),
    ("기본 거부 차단", BAD),
])

d.save("02-04.wasi-capability-boundary.svg")

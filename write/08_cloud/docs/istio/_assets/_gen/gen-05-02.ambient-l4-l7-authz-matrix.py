#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix — 집행 지점 4곳 × 인가 속성 5종 지원·fail-close 경계 행렬
"""CNI NetworkPolicy, Ambient ztunnel, Ambient waypoint, Sidecar Envoy 4개 집행 지점의 인가 속성 지원 및 fail-close 경계 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

sys.dont_write_bytecode = True

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

# ── §1 Inputs ───────────────────────────────────────────────────────────────
ROLES = [
    ("CNI NetworkPolicy", "L3·L4 커널"),
    ("Ambient ztunnel", "selector · L4"),
    ("Ambient waypoint", "targetRefs · L7"),
    ("Sidecar Envoy", "selector · L4+L7"),
]

COMPONENTS = [
    ("IP · CIDR · Port", "L3·L4", MONO),
    ("SPIFFE 신원", "mTLS", KR),
    ("HTTP 메서드 · 경로", "L7", KR),
    ("JWT 주체 · 클레임", "L7", KR),
    ("CUSTOM 외부 인가", "ext", KR),
]

# cells[(row, col)] = (value, sub, tone, is_focal)
# tone: "ok" | "warn" | "bad" | "none" | "focal"
CELLS = {
    # Row 0: IP · CIDR · Port
    (0, 0): ("지원", "ipBlock · ports", "ok", False),
    (0, 1): ("지원", "ipBlocks · ports", "ok", False),
    (0, 2): ("지원 (경유 시)", "우회 방지 별도", "ok", False),
    (0, 3): ("지원", "ipBlocks · ports", "ok", False),
    # Row 1: SPIFFE 신원
    (1, 0): ("미지원", None, "none", False),
    (1, 1): ("지원 (직접 수신)", "경유 시 waypoint SA", "warn", False),
    (1, 2): ("지원 (원본 신원)", "HBONE mTLS", "ok", False),
    (1, 3): ("지원 (mTLS)", "STRICT 권장", "ok", False),
    # Row 2: HTTP 메서드 · 경로 (Col 1 이 유일한 Focal — L7 오배치 경고)
    (2, 0): ("미지원", None, "none", False),
    (2, 1): ("불가 · L7 미파싱", "ALLOW 제외 · DENY 상이", "focal", True),
    (2, 2): ("지원", "methods · paths", "ok", False),
    (2, 3): ("지원", "methods · paths", "ok", False),
    # Row 3: JWT 주체 · 클레임
    (3, 0): ("미지원", None, "none", False),
    (3, 1): ("불가 · L7 미파싱", "ALLOW 제외 · DENY 상이", "bad", False),
    (3, 2): ("지원 (JWT)", "RequestAuthN", "ok", False),
    (3, 3): ("지원 (JWT)", "RequestAuthN", "ok", False),
    # Row 4: CUSTOM 외부 인가
    (4, 0): ("미지원", None, "none", False),
    (4, 1): ("미지원 (미적용)", "UnsupportedValue", "bad", False),
    (4, 2): ("지원 (Envoy)", "ext-authz 연동", "ok", False),
    (4, 3): ("지원 (Envoy)", "ext-authz 연동", "ok", False),
}

# ── §2 Layout formulas (4의 배수) ───────────────────────────────────────────
LEFT_PAD = 12
RIGHT_PAD = 36
COMP_COL_W = 200
COMP_ROLE_GAP = 12
ROLE_COL_W = 168
ROLE_COL_GAP = 16
HEADER_Y = 92
HEADER_H = 56
ROW_Y0 = 160
ROW_H = 48
ROW_STRIDE = 56

N_ROLES = len(ROLES)
N_COMPS = len(COMPONENTS)

W = (
    LEFT_PAD
    + COMP_COL_W
    + COMP_ROLE_GAP
    + N_ROLES * ROLE_COL_W
    + (N_ROLES - 1) * ROLE_COL_GAP
    + RIGHT_PAD
)
ROWS_BOTTOM = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H
LEG_Y = ROWS_BOTTOM + 24
H = LEG_Y + 48

assert W == 980 and W % 4 == 0 and H % 4 == 0
assert H - (LEG_Y + 24) >= 16


def role_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


def role_cx(j):
    return role_x(j) + ROLE_COL_W // 2


def row_y(k):
    return ROW_Y0 + k * ROW_STRIDE


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


d = D(
    W,
    H,
    "SECURITY MATRIX · ENFORCEMENT POINT VS AUTHORIZATION ATTRIBUTES",
    "집행 지점별 인가 속성 지원과 Ambient L4·L7 분리 경계",
    "CNI NetworkPolicy, Ambient ztunnel(selector), Ambient waypoint(targetRefs), Sidecar Envoy 4개 집행 지점이 "
    "IP·CIDR·Port, SPIFFE 신원, HTTP 메서드·경로, JWT 주체·클레임, CUSTOM 외부 인가 5개 속성을 "
    "어떻게 처리하는지 격자 행렬로 비교한다. "
    "핵심 경고 지점은 Ambient ztunnel 에 selector 로 HTTP·JWT L7 속성을 적었을 때다. "
    "ztunnel 은 L7 을 파싱하지 못해 ALLOW 정책의 L7 규칙을 생략하므로 남는 ALLOW 규칙이 없으면 전체 트래픽이 차단(fail-close)되며, "
    "L7 단독 DENY 규칙은 1.32.2 부터 적용 범위 전체를 차단하고 그 전 패치에서는 통과시키므로 반드시 targetRefs 로 waypoint 에 부착해야 한다.",
    lead="ztunnel 은 L4 만 평가해 HTTP·JWT 모두 ALLOW 제외(fail-close)·DENY 버전 차가 생기므로 waypoint targetRefs 로 분리합니다",
)

# ── 헤더 행 (y=92, h=56) ────────────────────────────────────────────────────
d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, fill=PAPER2, stroke=RULE, sw=0.9, r=6)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 24, "인가 속성", 13, INK, KR, weight=600)
d.t(LEFT_PAD + COMP_COL_W // 2, HEADER_Y + 42, "계층 기준", 12, MUTED, KR)

for j, (name, code) in enumerate(ROLES):
    x = role_x(j)
    cx = role_cx(j)
    d.box(x, HEADER_Y, ROLE_COL_W, HEADER_H, fill=PAPER2, stroke=MUTED, sw=1.0, r=6)
    d.t(cx, HEADER_Y + 24, name, 12, INK, MONO, weight=600)
    d.t(cx, HEADER_Y + 42, code, 12 if has_kr(code) else 11, MUTED, KR if has_kr(code) else MONO)

# ── 데이터 행 (연결선 없음 — Matrix 규약) ───────────────────────────────────
STYLE = {
    "ok": (f"{OK}14", OK, 0.9, OK, 600),
    "warn": (f"{WARN}16", WARN, 1.0, WARN, 600),
    "bad": (f"{BAD}14", BAD, 1.0, BAD, 600),
    "none": (PAPER2, RULE, 0.7, SOFT, 400),
    "focal": (f"{ACC}1E", ACC, 1.5, ACC, 600),
}

for k, (comp_name, hint, fam) in enumerate(COMPONENTS):
    ry = row_y(k)
    # 좌측 속성 라벨 셀
    d.box(LEFT_PAD, ry, COMP_COL_W, ROW_H, fill=PAPER2, stroke=RULE, sw=0.9, r=4)
    d.t(LEFT_PAD + 12, ry + 29, comp_name, 13 if fam == KR else 12, INK, fam, anchor="start", weight=600)
    d.t(LEFT_PAD + COMP_COL_W - 12, ry + 29, hint, 11, MUTED, MONO, anchor="end")

    # 4개 집행 지점 값 셀
    for j in range(N_ROLES):
        x = role_x(j)
        cx = role_cx(j)
        val, sub, tone, is_focal = CELLS[(k, j)]
        fill, stroke, sw, tcol, weight = STYLE[tone]
        d.o.append(
            f'<rect x="{x}" y="{ry}" width="{ROLE_COL_W}" height="{ROW_H}" rx="4" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        if sub:
            d.t(cx, ry + 20, val, 13, tcol, KR if has_kr(val) else MONO, weight=weight)
            sub_col = ACC if is_focal else MUTED
            sub_size = 13 if has_kr(sub) else 11
            sub_fam = KR if has_kr(sub) else MONO
            d.t(cx, ry + 38, sub, sub_size, sub_col, sub_fam)
        else:
            d.t(cx, ry + 29, val, 13, tcol, KR if has_kr(val) else MONO, weight=weight)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("지원", OK),
        ("조건부 · 주의", WARN),
        ("L7 불가 · 미지원", BAD),
        ("핵심 L7 오배치 경고", ACC),
        ("계층 범위 밖", MUTED),
    ],
)

out = ASSETS / "05-02.ambient-l4-l7-authz-matrix.svg"
d.save(str(out))
print(f"wrote {out.name}")

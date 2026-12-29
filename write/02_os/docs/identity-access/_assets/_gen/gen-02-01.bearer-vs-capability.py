#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: RFC 6750(Bearer §1.2), RFC 7519(JWT §4.1), RFC 7662(Introspection), RFC 8705(mTLS Bound §3.1), RFC 9449(DPoP §4.2·§6.1)
# 타입 스펙: type-dp-security-matrix
"""토큰 모델 4종(세션 ID · 광범위 Bearer JWT · 단명 Capability · DPoP/mTLS) × 보안·운영 4축 비교 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (4열·한글 13px 수용: W=968 <= 1000, right_pad=48 로 범례선 정렬)
left_pad = 12
right_pad = 48
comp_col_w = 204
comp_role_gap = 12
role_col_w = 164
role_col_gap = 12
header_h = 56
row_h = 52
row_stride = 60

roles = [
    ("무상태 검증", "Stateless"),
    ("탈취 피해", "Blast Radius"),
    ("즉시 폐기", "Revocation"),
    ("권한 단위", "Delegation"),
]

components = [
    ("세션 ID", "저장소 조회"),
    ("광범위 Bearer", "장기 · 다목적"),
    ("단명 Capability", "aud · 5m"),
    ("DPoP · mTLS", "발신자 바인딩"),
]

# cells[row][col] = (value, state, focal_sub)
grid = [
    [
        ("불가 (조회)", "warn", None),
        ("세션 전체", "warn", None),
        ("즉시 삭제", "ok", None),
        ("세션 단위", "info", None),
    ],
    [
        ("로컬 검증", "ok", None),
        ("만료까지 전역", "bad", None),
        ("불가 (exp)", "bad", None),
        ("포괄 권한", "bad", None),
    ],
    [
        ("로컬 검증", "ok", None),
        ("단일 aud·수분", "warn", None),
        ("짧은 TTL", "warn", None),
        ("최소 작업", "ok", None),
    ],
    [
        ("로컬+증명", "ok", None),
        ("키 없으면 무효", "focal", "jkt · x5t#S256"),
        ("TTL·목록", "info", None),
        ("발신자+aud", "ok", None),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 160
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W % 4 == 0 and H % 4 == 0 and H - (legend_y + 24) >= 16


def is_ascii(txt):
    return all(ord(c) < 128 or c in "·#+" for c in str(txt))


d = D(
    W,
    H,
    "TOKEN SECURITY MODEL MATRIX",
    "토큰 모델 4종 보안·운영 축 비교",
    "세션 ID, 광범위 Bearer JWT, 단명 Capability 토큰, Sender-Constrained(DPoP·mTLS) 토큰 네 모델을 "
    "무상태 검증, 탈취 피해 범위, 즉시 폐기, 권한 위임 단위 네 축으로 비교한다. "
    "DPoP·mTLS 의 탈취 피해 칸이 키 바인딩(cnf.jkt·x5t#S256)으로 토큰만 훔쳐도 무효가 되는 핵심 지점이다.",
    lead="단명 Capability 는 aud 와 TTL 로 피해 범위를 줄이고, DPoP·mTLS 는 발신자 키 바인딩으로 탈취 토큰 재사용 자체를 막습니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 24, "토큰 모델", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 44, "vs. 보안 축", 13, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 24, rname, 13, INK, KR, weight=600)
    d.t(rx + role_col_w / 2, header_y + 44, rsub, 11, MUTED, MONO)

STYLE = {
    "ok": (OK, "12", 0.9),
    "warn": (WARN, "12", 0.9),
    "bad": (BAD, "14", 1.0),
    "info": (INFO, "12", 0.9),
}

for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    c_asc = is_ascii(cname)
    d.t(left_pad + 12, ry + 22, cname, 12 if c_asc else 13, INK, MONO if c_asc else KR, anchor="start", weight=600)
    h_asc = is_ascii(hint)
    d.t(left_pad + 12, ry + 42, hint, 11 if h_asc else 13, MUTED, MONO if h_asc else KR, anchor="start")

    for j, (val, st, sub) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        v_asc = is_ascii(val)
        fam = MONO if v_asc else KR
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 22, val, 13, ACC, fam, weight=600)
            d.t(cx_mid, ry + 42, sub, 11, ACC, MONO)
        else:
            col, op, sw = STYLE[st]
            d.tone(cx_box, ry, role_col_w, row_h, col, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 31, val, 11 if v_asc else 13, col, fam, weight=600)

d.legend(
    legend_y,
    [
        ("핵심(키 바인딩)", ACC),
        ("강점 · 최소 권한", OK),
        ("조건부 · 절충", WARN),
        ("취약 · 불가", BAD),
        ("운영 결합", INFO),
    ],
)

out = ASSETS / "02-01.bearer-vs-capability.svg"
d.save(str(out))
print(f"wrote {out.name}")

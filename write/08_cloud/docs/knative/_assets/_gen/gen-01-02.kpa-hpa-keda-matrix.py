#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""오토스케일러 4종(Knative KPA·Knative HPA class·K8s 내장 HPA·KEDA) × 판단 축 4종 선택 경계 매트릭스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (모든 상수 4의 배수, W=920, right_pad=48 legend선 일치, 12px/920=1.304%)
left_pad = 12
right_pad = 48
comp_col_w = 180
comp_role_gap = 12
role_col_w = 158
role_col_gap = 12
header_h = 52
row_h = 56
row_stride = 64

roles = [
    ("Knative KPA", "Serving 기본"),
    ("Knative HPA class", "확장 모듈"),
    ("K8s 내장 HPA", "autoscaling/v2"),
    ("KEDA ScaledObject", "Operator + HPA"),
]

components = [
    ("주력 지표", "기준 신호"),
    ("0↔1·첫 요청 버퍼", "Scale-to-Zero"),
    ("스파이크 반응 속도", "주기 · 급등"),
    ("최적 워크로드", "Push·Pull·CPU"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad"
grid = [
    [
        ("concurrency·rps", "CPU·메모리 미지원", "ok"),
        ("CPU·Mem·Custom", "동시성 내장 지표 없음", "warn"),
        ("CPU·Mem·Custom", "Resource 후행", "warn"),
        ("60+ 외부 Scaler", "큐 랙·외부 지표", "ok"),
    ],
    [
        ("지원 · Activator", "타임아웃·큐 내 버퍼", "focal"),
        ("미지원 (min>=1)", "평시 Serve(0시 Proxy)", "bad"),
        ("조건부(v1.37 Beta)", "Resource·버퍼 불가", "warn"),
        ("지원(Operator)", "HTTP 버퍼 없음", "warn"),
    ],
    [
        ("2초 · Panic 6초", "Panic 임계 200%", "ok"),
        ("15초 · Panic 없음", "behavior 위임", "warn"),
        ("15초 · Panic 없음", "2-Pass·behavior", "warn"),
        ("폴링 30s·HPA 15s", "0→1·1→N 분리", "warn"),
    ],
    [
        ("HTTP Push", "I/O 대기·웹훅", "ok"),
        ("ksvc CPU 연산", "상시 기동 컴퓨트", "ok"),
        ("상시 무상태 API", "CPU 비례 서비스", "ok"),
        ("Queue Pull", "Kafka·SQS·배치", "ok"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W == 920 and W % 4 == 0 and H % 4 == 0 and H - (legend_y + 24) >= 16

d = D(
    W,
    H,
    "DECISION MATRIX · KNATIVE KPA VS HPA CLASS VS K8S HPA VS KEDA",
    "오토스케일러 4종 선택 경계 매트릭스",
    "Knative KPA, Knative HPA class, Kubernetes 내장 HPA, KEDA ScaledObject 4종을 "
    "주력 지표, 0↔1 Scale-to-Zero 및 첫 요청 버퍼링, 스파이크 반응 속도(Panic), 최적 워크로드 4개 축으로 대조한 매트릭스. "
    "Knative KPA 만이 0 파드 상태에서 Activator 로 첫 HTTP 요청을 타임아웃·큐 한도 안에서 버퍼링해 깨우고 2초 주기 Panic 모드로 대응한다.",
    lead="KPA 는 HTTP 동시성과 0→1 첫 요청 버퍼링에, HPA 는 CPU 상시 연산에, KEDA 는 외부 큐 Pull 에 맞습니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "판단 축", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "핵심 4개 기준", 12, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in txt)


def pick_font(txt):
    return KR if has_kr(txt) else MONO


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13 if has_kr(rname) else 12, INK, pick_font(rname), weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 12 if has_kr(rsub) else 11, MUTED, pick_font(rsub))

STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
}

# Data rows
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 10, ry + 23, cname, 12, INK, KR, anchor="start", weight=600)
    d.t(left_pad + 10, ry + 43, hint, 12 if has_kr(hint) else 11, MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        c = STATE_COLOR[st]
        s1 = 12 if has_kr(line1) else 11
        s2 = 12 if has_kr(line2) else 11
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="18", sw=1.4)
            d.t(cx_mid, ry + 23, line1, s1, ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, s2, INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 23, line1, s1, c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, s2, MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("KPA 고유 차별점(Focal)", ACC),
        ("강점 · 직접 지원", OK),
        ("조건부 · 완만 반응", WARN),
        ("미지원 · 제약", BAD),
    ],
)

out = ASSETS / "01-02.kpa-hpa-keda-matrix.svg"
d.save(str(out))
print("wrote", out.name)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-er — Knative Serving 4계층 CRD(Service · Configuration · Revision · Route) YAML 필드 및 소유 관계 연결도
"""Service(ksvc) 단일 매니페스트가 Configuration·불변 Revision·Route로 분해·연결되는 필드 관계도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색."""
    a = [int(c[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# 필드 연결도 표준 스타일 (diagram-draw.md 규약)
HL_INSET = 8
TEXT_X = 18
ROW = 22
HL_H = 18
HEAD = 34
BOT = 10
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS = 11

W, H = 960, 620
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "ER · KNATIVE SERVING V1 CRD FIELD OWNERSHIP",
    "Knative Service(ksvc) 4계층 CRD 소유 및 YAML 필드 연결",
    "serving.knative.dev/v1 Service(ksvc) 단일 리소스의 spec.template이 1:1 Configuration을 갱신하고, "
    "Configuration은 템플릿 변경마다 저장소 경로를 포함한 이미지 다이제스트(status.containerStatuses[0].imageDigest)를 고정한 "
    "불변 Revision(order-00001, order-00002)과 하위 Deployment(queue-proxy 포함)·KPA를 1:N으로 생성한다. "
    "한편 ksvc의 spec.traffic은 1:1 Route로 동기화되며, Route는 revisionName으로 각 Revision의 metadata.name(stable 90%·canary 10%)을 "
    "가리키고 latestRevision: true(latest 0%) 항목으로 Configuration의 status.latestReadyRevisionName을 참조해 KIngress 규칙을 만든다.",
    lead="spec.template은 Configuration과 불변 Revision을 만들고, spec.traffic은 Route로 트래픽을 나눕니다",
)

# 연결 쌍별 강조색 (4종 이하 상태색 + focal ACC 1곳)
C_TPL = mix(INFO, PAPER2, HL_STROKE_MIX)
C_TRF = mix(WARN, PAPER2, HL_STROKE_MIX)
C_REV = mix(OK, PAPER2, HL_STROKE_MIX)
C_RDY = mix(MUTED, PAPER2, 0.75)

MK = {}
for _c, _n in ((C_TPL, "p_tpl"), (C_TRF, "p_trf"), (C_REV, "p_rev"), (C_RDY, "p_rdy")):
    MK[_c] = _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def rc(by, n):
    """행 n(1부터)의 중심 y."""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" '
        f'height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def entity(bx, by, bw, title, rows, marks, border=RULE, focal=False):
    h = HEAD + len(rows) * ROW + BOT
    if focal:
        d.tone(bx, by, bw, h, ACC, r=6, op="14", sw=1.5)
        d.line(bx, by + HEAD - 4, bx + bw, by + HEAD - 4, f"{ACC}55", 0.8)
        t_col = ACC
    else:
        d.box(bx, by, bw, h, PAPER2, border, 1.1, 6)
        d.line(bx, by + HEAD - 4, bx + bw, by + HEAD - 4, RULE, 0.8)
        t_col = INK

    d.t(bx + TEXT_X, by + 21, title, 13 if has_kr(title) else 12, t_col, KR if has_kr(title) else MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        fam = KR if has_kr(txt) else MONO
        sz = 13 if has_kr(txt) else (10 if len(txt) >= 38 else FS)
        d.t(bx + TEXT_X, cy + 4, txt, sz, INK if col else MUTED, fam, "start")
    return h


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash)


# 1. 엔티티 좌표 배치 (2열, 좌/우 사이 160px 연결 통로 확보; 선 교차 0을 위해 Route latestRevision 항목을 1행 배치)
LX, LW = 24, 340
RX, RW = 524, 392

SY = 100
SVC_ROWS = [
    "name: order",
    "spec.template: order:v2",
    "spec.traffic: 90/10/0%",
    "url: order.default.example.com",
]
SH = HEAD + len(SVC_ROWS) * ROW + BOT  # 132 -> 100..232

RY = 324
RTE_ROWS = [
    "latest: latestRevision (0%)",
    "stable: order-00001 (90%)",
    "canary: order-00002 (10%)",
    "owner: Service/order · KIngress",
]
RH = HEAD + len(RTE_ROWS) * ROW + BOT  # 132 -> 324..456

CY = 100
CFG_ROWS = [
    "spec.template: v2 상태",
    "latestCreated: order-00002",
    "latestReady: order-00002",
    "owner: Service/order",
]
CH = HEAD + len(CFG_ROWS) * ROW + BOT  # 132 -> 100..232

R1Y = 304
R1_ROWS = [
    "name: order-00001",
    "digest: order@sha256:a1..",
    "Deploy(queue-proxy) + KPA",
]
R1H = HEAD + len(R1_ROWS) * ROW + BOT  # 110 -> 304..414

R2Y = 436
R2_ROWS = [
    "name: order-00002",
    "digest: order@sha256:9f..",
    "Deploy(queue-proxy) + KPA",
]
R2H = HEAD + len(R2_ROWS) * ROW + BOT  # 110 -> 436..546

LEG_Y = 572
assert H - (LEG_Y + 24) >= 16

# 2. 화살표 먼저 배치 (교차 0, 대각선 0, z-order 준수)
LR = LX + LW  # 364
RL = RX       # 524

# (A) Service.spec.template -> Configuration.spec.template (1:1)
y_tpl_l = rc(SY, 2)
y_tpl_r = rc(CY, 1)
x_tpl_mid = (LR + RL) // 2  # 444
link([(LR - HL_INSET, y_tpl_l), (x_tpl_mid, y_tpl_l), (x_tpl_mid, y_tpl_r), (RL + HL_INSET - 2, y_tpl_r)], C_TPL)
d.t(LR + 12, y_tpl_l - 10, "1", 11, INFO, MONO, "start", 600)
d.t(RL - 12, y_tpl_r - 10, "1", 11, INFO, MONO, "end", 600)
d.t(x_tpl_mid, y_tpl_r - 16, "1:1 소유", 13, INFO, KR, "middle", 600)

# (B) Service.spec.traffic -> Route (1:1, 좌측 수직 직선)
x_trf = LX + 96  # 120
link([(x_trf, SY + SH), (x_trf, RY - 2)], C_TRF)
d.t(x_trf - 10, SY + SH + 16, "1", 11, WARN, MONO, "end", 600)
d.t(x_trf - 10, RY - 10, "1", 11, WARN, MONO, "end", 600)
d.t(x_trf + 12, (SY + SH + RY) // 2 + 4, "spec.traffic 동기화", 13, WARN, KR, "start", 600)

# (C) Configuration -> Revision 1 & Revision 2 (공통 1:N 분기 간선)
x_cfg_down = RX + 176  # 700
y_split = CY + CH + 28  # 260
link([(x_cfg_down, CY + CH), (x_cfg_down, R1Y - 2)], C_TPL)
x_outer = RX + RW + 20  # 936
link([(x_cfg_down, y_split), (x_outer, y_split), (x_outer, rc(R2Y, 1)), (RX + RW + 2, rc(R2Y, 1))], C_TPL)
d.t(x_cfg_down - 10, CY + CH + 16, "1", 11, INFO, MONO, "end", 600)
d.t(x_cfg_down - 10, R1Y - 10, "N", 11, INFO, MONO, "end", 600)
d.t(x_outer - 8, rc(R2Y, 1) - 10, "N", 11, INFO, MONO, "end", 600)
d.t(x_cfg_down + 12, y_split + 24, "1:N 스냅샷 생성", 13, INFO, KR, "start", 600)

# (D) Route.latestRevision(0%) -> Configuration.latestReady (참조 방향 일치, 점선)
y_rt_lat = rc(RY, 1)  # 369
y_rdy = rc(CY, 3)     # 189
x_rdy = LR + 32       # 396
link([(LR - HL_INSET, y_rt_lat), (x_rdy, y_rt_lat), (x_rdy, y_rdy), (RL + HL_INSET - 2, y_rdy)], C_RDY, "4 4")
d.t(x_rdy + 10, 268, "latestRevision 참조", 13, MUTED, KR, "start")

# (E) Route.stable -> Revision order-00001.name (90%)
y_rt_st = rc(RY, 2)   # 391
y_r1 = rc(R1Y, 1)     # 349
x_mid1 = LR + 68      # 432
link([(LR - HL_INSET, y_rt_st), (x_mid1, y_rt_st), (x_mid1, y_r1), (RL + HL_INSET - 2, y_r1)], C_REV)
d.t((x_mid1 + RL) // 2, y_r1 - 12, "90% · stable", 11, OK, MONO, "middle", 600)

# (F) Route.canary -> Revision order-00002.name (10%)
y_rt_cn = rc(RY, 3)   # 413
y_r2 = rc(R2Y, 1)     # 481
x_mid2 = LR + 68      # 432
link([(LR - HL_INSET, y_rt_cn), (x_mid2, y_rt_cn), (x_mid2, y_r2), (RL + HL_INSET - 2, y_r2)], C_REV)
d.t((x_mid2 + RL) // 2, y_r2 - 12, "10% · canary", 11, OK, MONO, "middle", 600)

# 3. 엔티티 상자 렌더 (화살표 끝 마스킹)
entity(LX, SY, LW, "Service (ksvc) · order", SVC_ROWS, {2: C_TPL, 3: C_TRF}, ACC, focal=True)
entity(LX, RY, LW, "Route · order", RTE_ROWS, {1: C_RDY, 2: C_REV, 3: C_REV}, WARN)
entity(RX, CY, RW, "Configuration · order", CFG_ROWS, {1: C_TPL, 3: C_RDY}, INFO)
entity(RX, R1Y, RW, "Revision · order-00001", R1_ROWS, {1: C_REV}, OK)
entity(RX, R2Y, RW, "Revision · order-00002", R2_ROWS, {1: C_REV}, OK)

# 4. 범례 (본문에 실제 사용된 4색과 1:1 일치)
d.legend(
    LEG_Y,
    [
        ("Service 진입 (핵심)", ACC),
        ("Configuration·템플릿", INFO),
        ("불변 Revision", OK),
        ("Route·트래픽 규칙", WARN),
    ],
)

out = ASSETS / "01-01.ksvc-crd-hierarchy-er.svg"
d.save(str(out))
print(f"wrote {out}")

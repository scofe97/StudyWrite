#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-er
"""MeshConfig extensionProviders 와 Telemetry API 3계층(루트·워크로드) 필드 연결도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
원문 필드 순서를 유지하고, 상자 폭은 (들여쓰기 + 글자 수) * CW 최댓값으로 산출한다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# 필드 연결도 확정 상수 (2026-12-07 기준)
HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = 18
HEAD = 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW = 11, 6.6

MESH_YAML = """
defaultConfig: {tracing: {}}
extensionProviders:
  - name: otel-tracing
    opentelemetry:
      service: otlp.obs.svc.cluster.local
      port: 4317
"""

ROOT_YAML = """
apiVersion: telemetry.istio.io/v1
kind: Telemetry
metadata: {namespace: istio-system}
spec:
  tracing:
    - providers: [{name: otel-tracing}]
      randomSamplingPercentage: 1.0
      customTags: {env: {literal: {value: prod}}}
"""

WL_YAML = """
apiVersion: telemetry.istio.io/v1
kind: Telemetry
metadata: {namespace: shop}
spec:
  selector: {matchLabels: {app: order}}
  tracing:
    - randomSamplingPercentage: 10.0
      customTags: {tier: {header: {name: x-tier}}}
"""

COLLECTOR_YAML = """
otlp.obs
:4317 gRPC
"""


def calc_w(yaml_txt, title):
    rows = yaml_txt.strip("\n").split("\n")
    w_body = max(len(r) for r in rows) * CW
    w_title = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in title)
    raw = int(max(w_body, w_title) + 2 * TEXT_X)
    return ((raw + 3) // 4) * 4


def calc_h(yaml_txt):
    rows = yaml_txt.strip("\n").split("\n")
    return HEAD + len(rows) * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


MESH_TITLE = "MeshConfig"
ROOT_TITLE = "루트 Telemetry"
WL_TITLE = "워크로드 Telemetry"
COL_TITLE = "OTLP 수집기"

LW = max(calc_w(MESH_YAML, MESH_TITLE), calc_w(ROOT_YAML, ROOT_TITLE))
RW = max(calc_w(WL_YAML, WL_TITLE), calc_w(COLLECTOR_YAML, COL_TITLE))

# 왼쪽 여백 44px 확보 -> 공급자 참조선을 왼쪽 채널(x=20)로 우회해 교차선 0건 달성
LX = 44
GAP = 108
RX = ((LX + LW + GAP + 3) // 4) * 4
W = ((RX + RW + 28 + 3) // 4) * 4
assert W <= 1000, f"W={W} exceeds 1000"

MY = 100
MH = calc_h(MESH_YAML)
RY = ((MY + MH + 28 + 3) // 4) * 4
RH = calc_h(ROOT_YAML)

CY = 100
CH = calc_h(COLLECTOR_YAML)
WY = RY
WH = calc_h(WL_YAML)

CONTENT_BOT = max(RY + RH, WY + WH)
LEG_Y = ((CONTENT_BOT + 28 + 3) // 4) * 4
H = ((LEG_Y + 48 + 3) // 4) * 4
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "YAML FIELD LINKS · MESHCONFIG & TELEMETRY HIERARCHY",
    "MeshConfig 공급자 등록과 Telemetry 계층 덮어쓰기 필드",
    "MeshConfig 의 extensionProviders 에 등록한 otel-tracing 공급자와 OTLP gRPC 4317 주소를 "
    "istio-system 루트 Telemetry 가 providers.name 으로 참조하고, "
    "shop 네임스페이스 워크로드 Telemetry 가 randomSamplingPercentage(1.0 -> 10.0) 를 덮어쓰며 "
    "customTags(env -> tier) 를 병합 없이 전체 교체하는 필드 연결도.",
    lead="같은 색 테두리가 한 쌍입니다(네임스페이스 계층 생략 · 워크로드는 providers 상속 · 노랑 customTags 는 병합 없이 env 소멸 후 교체)",
)

C_PROV = mix(ACC, PAPER2, HL_STROKE_MIX)
C_OTLP = mix(OK, PAPER2, HL_STROKE_MIX)
C_SAMP = mix(INFO, PAPER2, HL_STROKE_MIX)
C_TAG = mix(WARN, PAPER2, HL_STROKE_MIX)
MK = {}
for _c, _n in ((C_PROV, "prov"), (C_OTLP, "otlp"), (C_SAMP, "samp"), (C_TAG, "tag")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" '
        f'rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def draw_res(bx, by, bw, title, yaml_txt, marks, focal=False):
    rows = yaml_txt.strip("\n").split("\n")
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, C_PROV if focal else RULE, 1.3 if focal else 1.0, 6)
    tf = KR if any("가" <= ch <= "힣" for ch in title) else MONO
    d.t(bx + TEXT_X, by + 21, title, 13, INK, tf, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")
    return h


def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)


# 4개 리소스/수집기 상자 배치 (카드 외곽선은 모두 중립 RULE 로 통일해 범례 색과 혼선 방지)
draw_res(LX, MY, LW, MESH_TITLE, MESH_YAML, {3: C_PROV, 5: C_OTLP, 6: C_OTLP}, focal=False)
draw_res(LX, RY, LW, ROOT_TITLE, ROOT_YAML, {6: C_PROV, 7: C_SAMP, 8: C_TAG})
draw_res(RX, CY, RW, COL_TITLE, COLLECTOR_YAML, {1: C_OTLP, 2: C_OTLP})
draw_res(RX, WY, RW, WL_TITLE, WL_YAML, {7: C_SAMP, 8: C_TAG})

LR = LX + LW
RL = RX

# 1. 주황(ACC focal): 루트 Telemetry providers.name -> MeshConfig extensionProviders[].name (왼쪽 채널 우회, 교차 0)
link(
    [(LX + HL_INSET, rc(RY, 6)), (20, rc(RY, 6)), (20, rc(MY, 3)), (LX + HL_INSET - 2, rc(MY, 3))],
    C_PROV,
)

# 2. 초록(OK): MeshConfig opentelemetry.service / port -> OTLP 수집기
link(
    [(LR - HL_INSET, rc(MY, 5)), (LR + 40, rc(MY, 5)), (LR + 40, rc(CY, 1)), (RL + HL_INSET - 2, rc(CY, 1))],
    C_OTLP,
)
link(
    [(LR - HL_INSET, rc(MY, 6)), (LR + 68, rc(MY, 6)), (LR + 68, rc(CY, 2)), (RL + HL_INSET - 2, rc(CY, 2))],
    C_OTLP,
)

# 3. 파랑(INFO): 워크로드 randomSamplingPercentage (10.0) -> 루트 (1.0) 덮어쓰기 (직선)
link([(RL + HL_INSET, rc(WY, 7)), (LR - HL_INSET + 2, rc(RY, 7))], C_SAMP)

# 4. 노랑(WARN): 워크로드 customTags (tier) -> 루트 customTags (env) 전체 교체 (직선)
link([(RL + HL_INSET, rc(WY, 8)), (LR - HL_INSET + 2, rc(RY, 8))], C_TAG)

d.legend(
    LEG_Y,
    [
        ("공급자 이름 참조", mix(ACC, PAPER2, HL_STROKE_MIX)),
        ("OTLP 전송 주소", mix(OK, PAPER2, HL_STROKE_MIX)),
        ("샘플링 덮어쓰기", mix(INFO, PAPER2, HL_STROKE_MIX)),
        ("태그 전체 교체", mix(WARN, PAPER2, HL_STROKE_MIX)),
    ],
)

out = ASSETS / "06-02.telemetry-provider-field-links.svg"
d.save(str(out))
print(f"wrote {out.name} W={W} H={H} LW={LW} RW={RW}")

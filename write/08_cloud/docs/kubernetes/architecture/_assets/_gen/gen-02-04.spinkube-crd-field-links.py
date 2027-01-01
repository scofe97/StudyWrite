#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-er
"""SpinKube 4대 리소스(SpinApp · SpinAppExecutor · Shim · RuntimeClass) YAML 필드 연결도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
원문 필드 순서를 보존하며 참조(실선)와 RCM 생성(점선)을 구분해 직교 화살표로 잇는다.
스타일 상수(ROW=22, HL_H=18, HEAD=32, BOT=11, HL_STROKE_MIX=0.55, HL_FILL_ALPHA="18")는
kubernetes-in-action 09-04 기준 생성기를 그대로 따른다.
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


# ---- 필드 쌍 강조 스타일 (확정 상수) ----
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

SPIN_APP = """
apiVersion: core.spinkube.dev/v1alpha1
kind: SpinApp
metadata: {name: order-webhook}
spec:
  executor: containerd-shim-spin
"""

EXECUTOR = """
apiVersion: core.spinkube.dev/v1alpha1
kind: SpinAppExecutor
metadata:
  name: containerd-shim-spin
spec:
  deploymentConfig:
    runtimeClassName: wasmtime-spin-v2
"""

SHIM = """
apiVersion: runtime.spinkube.dev/v1alpha1
kind: Shim
metadata: {name: spin-v2}
spec:
  nodeSelector:
    spin: "true"
  runtimeClass:
    name: wasmtime-spin-v2
    handler: spin-v2
"""

RUNTIME_CLASS = """
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: wasmtime-spin-v2
handler: spin-v2
scheduling:
  nodeSelector:
    spin: "true"
"""


def box_width(yaml_txt, title):
    rows = yaml_txt.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(title) * 7.4) + 2 * TEXT_X)


def box_height(yaml_txt):
    rows = yaml_txt.strip("\n").split("\n")
    return HEAD + len(rows) * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


LX = 60
LW = max(box_width(SPIN_APP, "SpinApp"), box_width(EXECUTOR, "SpinAppExecutor"))
LW = ((LW + 3) // 4) * 4

RX = LX + LW + 124
RW = max(box_width(SHIM, "Shim"), box_width(RUNTIME_CLASS, "RuntimeClass"))
RW = ((RW + 3) // 4) * 4

Y1 = 104
H_APP = box_height(SPIN_APP)
H_SHIM = box_height(SHIM)
Y2_L = Y1 + H_APP + 40
Y2_R = Y1 + H_SHIM + 44
H_EXE = box_height(EXECUTOR)
H_RC = box_height(RUNTIME_CLASS)

BOTTOM = max(Y2_L + H_EXE, Y2_R + H_RC)
LEG_Y = ((BOTTOM + 24 + 3) // 4) * 4
W = max(920, ((RX + RW + 84 + 3) // 4) * 4)
H = ((LEG_Y + 44 + 3) // 4) * 4
assert W <= 1000 and W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W, H,
    "SPINKUBE · CRD FIELD LINKS",
    "SpinKube 리소스 필드 연결 구조",
    "SpinApp, SpinAppExecutor, Shim, RuntimeClass 네 매니페스트가 실선 참조와 점선 RCM 생성으로 연결되는 구조",
    lead="실선: 리소스 참조(SpinApp·Executor는 같은 네임스페이스) · 점선: RCM이 RuntimeClass 생성"
)

C_EXEC, C_RC, C_HDL, C_NODE = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN))
MK = {}
for _c, _n in ((C_EXEC, "exec"), (C_RC, "rc"), (C_HDL, "hdl"), (C_NODE, "node")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>'
    )


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" '
        f'fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def res(bx, by, bw, title, yaml_txt, marks):
    rows = yaml_txt.strip("\n").split("\n")
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, title, 13, INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")
    return h


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash=dash)


res(LX, Y1, LW, "SpinApp", SPIN_APP, {5: C_EXEC})
res(LX, Y2_L, LW, "SpinAppExecutor", EXECUTOR, {4: C_EXEC, 7: C_RC})
res(RX, Y1, RW, "Shim", SHIM, {6: C_NODE, 8: C_RC, 9: C_HDL})
res(RX, Y2_R, RW, "RuntimeClass", RUNTIME_CLASS, {4: C_RC, 5: C_HDL, 8: C_NODE})

LR = LX + LW
RR = RX + RW

# 1. SpinApp.spec.executor -> SpinAppExecutor.metadata.name (실선 참조, 같은 네임스페이스)
link([
    (LX + HL_INSET, rc(Y1, 5)),
    (LX - 20, rc(Y1, 5)),
    (LX - 20, rc(Y2_L, 4)),
    (LX + HL_INSET - 2, rc(Y2_L, 4)),
], C_EXEC)
d.t(LX + 16, Y1 + H_APP + 24, "같은 ns", 12, C_EXEC, KR, "start", 600)

# 2. SpinAppExecutor.runtimeClassName -> RuntimeClass.metadata.name (실선 참조, 중앙 채널)
link([
    (LR - HL_INSET, rc(Y2_L, 7)),
    (LR + 60, rc(Y2_L, 7)),
    (LR + 60, rc(Y2_R, 4)),
    (RX + HL_INSET - 2, rc(Y2_R, 4)),
], C_RC)

# 3~5. Shim -> RuntimeClass (점선: RCM이 생성)
d.t(RX + RW / 2, Y1 + H_SHIM + 26, "RCM 생성", 12, MUTED, KR, "middle", 600)

# 3. Shim.spec.runtimeClass.name -> RuntimeClass.metadata.name (우측 채널 1, 점선)
link([
    (RR - HL_INSET, rc(Y1, 8)),
    (RR + 18, rc(Y1, 8)),
    (RR + 18, rc(Y2_R, 4)),
    (RR - HL_INSET + 2, rc(Y2_R, 4)),
], C_RC, dash="5 3")

# 4. Shim.spec.runtimeClass.handler -> RuntimeClass.handler (우측 채널 2, 점선)
link([
    (RR - HL_INSET, rc(Y1, 9)),
    (RR + 36, rc(Y1, 9)),
    (RR + 36, rc(Y2_R, 5)),
    (RR - HL_INSET + 2, rc(Y2_R, 5)),
], C_HDL, dash="5 3")

# 5. Shim.spec.nodeSelector -> RuntimeClass.scheduling.nodeSelector (우측 채널 3, 점선)
link([
    (RR - HL_INSET, rc(Y1, 6)),
    (RR + 54, rc(Y1, 6)),
    (RR + 54, rc(Y2_R, 8)),
    (RR - HL_INSET + 2, rc(Y2_R, 8)),
], C_NODE, dash="5 3")

d.legend(LEG_Y, [
    ("executor (참조)", INFO),
    ("RuntimeClass", OK),
    ("handler (생성)", ACC),
    ("nodeSelector (생성)", WARN),
])

d.save("02-04.spinkube-crd-field-links.svg")

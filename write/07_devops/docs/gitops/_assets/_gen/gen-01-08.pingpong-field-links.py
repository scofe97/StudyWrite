#!/usr/bin/env python3
# 타입 스펙: type-er
# 01-08 §2 — Rollout(alb·pingPong) <-> Ingress(actions.<rootService>·use-annotation) <-> ping/pong Service YAML 필드 연결도
# 필드 순서 조정 선언: 선 교차를 완전히 제거하기 위해 Rollout.spec.strategy.canary 안에서 trafficRouting 을 pingPong 위에 배치했다(YAML 매핑 키 순서는 동작에 무관).
# 간결화 선언: 각 리소스 apiVersion/kind 및 상위 경로(spec.strategy)는 상자 제목에 표기하고 본체에는 필드 연결에 참여하는 핵심 YAML 블록만 남겼다.
# 도식 상태 선언: Ingress ForwardConfig JSON의 Weight(0/100)는 승격 직후 상태를 예시로 나타낸다.
# 본문 근거: 01-08 §2 「PingPong과 가중치 전환 구조」
# 공식 근거: Argo Rollouts v1.11.0 (validation.go rootService 필수, alb.go ForwardConfig, service.go rollouts-pod-template-hash),
#           AWS Load Balancer Controller v3.8.0 (enhanced_backend_builder.go use-annotation)
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    ACC,
    INFO,
    INK,
    MONO,
    MUTED,
    OK,
    PAPER2,
    RULE,
    WARN,
    D,
)


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색."""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# ── 1. 필드 연결도 표준 상수 (diagram-draw 정본) ───────────────────────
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

ROLLOUT = """
canary:
  trafficRouting:
    alb:
      ingress: my-api-ing
      rootService: my-api-root
      servicePort: 80
  pingPong:
    pingService: my-api-ping
    pongService: my-api-pong
"""

INGRESS = """
metadata:
  name: my-api-ing
  annotations:
    alb.ingress.kubernetes.io/actions.my-api-root:
      {"ServiceName":"my-api-ping","Weight":0}
      {"ServiceName":"my-api-pong","Weight":100}
spec:
  rules:
  - backend:
      service:
        name: my-api-root
        port:
          name: use-annotation
"""

PING_SVC = """
metadata:
  name: my-api-ping
spec:
  selector:
    rollouts-pod-template-hash: <v1>
"""

PONG_SVC = """
metadata:
  name: my-api-pong
spec:
  selector:
    rollouts-pod-template-hash: <v2>
"""


def rows_of(yaml_txt):
    return yaml_txt.strip("\n").split("\n")


def box_h(yaml_txt):
    return HEAD + len(rows_of(yaml_txt)) * ROW + BOT


def rc(by, n):
    """행 n(1부터)의 중심 y."""
    return by + HEAD + (n - 1) * ROW + ROW // 2


# ── 2. 레이아웃 좌표 계산 (4의 배수, 선 교차 0건) ──────────────────────
W = 960
LX = 36                 # 좌측 외부 레일 x=16 확보 (pingService -> ping-svc)
LW = 364                # 좌측 열 x = 36..400
RX = 504                # 중앙 복도 x = 400..504 (레일 432, 452, 476)
RW = 404                # 우측 열 x = 504..908 (우측 외부 레일 x=932 확보)

RY = 100                # Rollout (9행, h=241 -> 100..341)
IY = 100                # Ingress (13행, h=329 -> 100..429)
SY = 472                # ping/pong Service (5행, h=153 -> 472..625)
LEGEND_Y = SY + box_h(PING_SVC) + 27  # 652
H = LEGEND_Y + 52       # 704 (하단 여백 = 30 >= 16)

d = D(
    W,
    H,
    "GITOPS · 01-08 · FIELD LINKS",
    "PingPong · rootService · use-annotation 필드 연결",
    "Rollout의 ingress·rootService가 Ingress의 actions.<rootService> 어노테이션과 백엔드 이름을 잇고, "
    "Ingress의 port.name: use-annotation 스위치가 ForwardConfig 가중치(승격 직후 0:100 예시)를 활성화하며, "
    "pingService·pongService가 실제 두 Service 이름과 짝을 이루는 YAML 필드 연결도.",
    "같은 색 테두리가 이름 참조 쌍입니다. 주황색 use-annotation이 승격 직후(0:100) ForwardConfig를 켭니다",
)

C_ROOT = mix(INFO, PAPER2, HL_STROKE_MIX)
C_ANNOT = mix(ACC, PAPER2, HL_STROKE_MIX)
C_PING = mix(OK, PAPER2, HL_STROKE_MIX)
C_PONG = mix(WARN, PAPER2, HL_STROKE_MIX)

MK = {}
for _c, _n in ((C_ROOT, "root"), (C_ANNOT, "annot"), (C_PING, "ping"), (C_PONG, "pong")):
    MK[_c] = "pp_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="pp_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
        f'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def hl(bx, cy, bw, col, sw=HL_SW):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" '
        f'height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{sw}"/>'
    )


def res(bx, by, bw, title, yaml_txt, marks, focal_rows=()):
    rows = rows_of(yaml_txt)
    h = box_h(yaml_txt)
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, title, 12, INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col, sw=1.4 if n in focal_rows else HL_SW)
        ind = len(txt) - len(txt.lstrip())
        d.t(
            round(bx + TEXT_X + ind * CW, 1),
            cy + 4,
            txt.lstrip(),
            FS,
            INK if col else MUTED,
            MONO,
            "start",
        )
    return h


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash)


# ── 3. 리소스 4개 상자 그리기 ──────────────────────────────────────────
res(
    LX,
    RY,
    LW,
    "Rollout · my-api",
    ROLLOUT,
    {4: C_ROOT, 5: C_ROOT, 8: C_PING, 9: C_PONG},
)
res(
    RX,
    IY,
    RW,
    "Ingress · my-api-ing",
    INGRESS,
    {2: C_ROOT, 4: C_ROOT, 5: C_PING, 6: C_PONG, 11: C_ROOT, 13: C_ANNOT},
    focal_rows=(13,),
)
res(
    LX,
    SY,
    LW,
    "Service · my-api-ping",
    PING_SVC,
    {2: C_PING, 5: C_PING},
)
res(
    RX,
    SY,
    RW,
    "Service · my-api-pong",
    PONG_SVC,
    {2: C_PONG, 5: C_PONG},
)

# ── 4. 직각 연결선 (교차 0건) ──────────────────────────────────────────
LR = LX + LW            # 400
RR = RX + RW            # 908

# (1) Rollout.ingress -> Ingress.metadata.name (중앙 레일 x=452, y=209 -> 165)
link(
    [(LR - HL_INSET, rc(RY, 4)), (452, rc(RY, 4)), (452, rc(IY, 2)), (RX + HL_INSET - 2, rc(IY, 2))],
    C_ROOT,
)
# (2) Rollout.rootService -> Ingress.actions.my-api-root (중앙 레일 x=476, y=231 -> 209)
link(
    [(LR - HL_INSET, rc(RY, 5)), (476, rc(RY, 5)), (476, rc(IY, 4)), (RX + HL_INSET - 2, rc(IY, 4))],
    C_ROOT,
)
# (3) Rollout.rootService -> Ingress.backend.service.name (중앙 레일 x=476, y=231 -> 363)
link(
    [(476, rc(RY, 5)), (476, rc(IY, 11)), (RX + HL_INSET - 2, rc(IY, 11))],
    C_ROOT,
)
# (4) Ingress.port.name: use-annotation -> Ingress.actions.my-api-root (FOCAL ACC, 우측 레일 x=932)
link(
    [(RR - HL_INSET, rc(IY, 13)), (932, rc(IY, 13)), (932, rc(IY, 4)), (RR - HL_INSET + 2, rc(IY, 4))],
    C_ANNOT,
)
# (5) Rollout.pingService -> Service my-api-ping (좌측 레일 x=16, y=297 -> 537)
link(
    [(LX + HL_INSET, rc(RY, 8)), (16, rc(RY, 8)), (16, rc(SY, 2)), (LX + HL_INSET - 2, rc(SY, 2))],
    C_PING,
)
# (6) Rollout.pongService -> Service my-api-pong (x=432 하강 -> y=452 우회 -> x=476 하강 -> y=537)
link(
    [
        (LR - HL_INSET, rc(RY, 9)),
        (432, rc(RY, 9)),
        (432, 452),
        (476, 452),
        (476, rc(SY, 2)),
        (RX + HL_INSET - 2, rc(SY, 2)),
    ],
    C_PONG,
)

# ── 5. 범례 (폭 960 내 여유 배치) ──────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("rootService", C_ROOT),
        ("use-annotation", C_ANNOT),
        ("pingService", C_PING),
        ("pongService", C_PONG),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "01-08.pingpong-field-links.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)

# 타입 스펙: type-er
# 20-01 §2 YAML 필드 연결도 — 좌측 ConfigMap YAML과 우측 Pod YAML(env·envFrom·volumes)의 참조 필드 1:1 연결
# 본문: Pod의 configMapKeyRef·envFrom·volumes[].configMap이 ConfigMap의 metadata.name과 data 키를
#   참조하고, env(PATTERN)·envFrom(prefix: CONFIG_)·volumeMounts(mountPath)·volumes(items·mode)가
#   컨테이너 환경변수와 마운트 파일로 매핑된다(CONFIG_application.properties도 주입되나 POSIX 셸 비호환).
# 배치 결정: 원서 Ex 20-1·20-3·20-4·20-6의 참조 필드 순서를 유지하되, 글자량 예산을 위해
#   보일러플레이트(spec·containers·server.port)를 줄이고 좌우 중앙 복도 5레인으로 선 교차를 최소화했다.
# 스타일 상수: 2026-12-07 확정 기준(gen-09-04.secret-field-links.py) ROW=22, HL_H=18, HL_STROKE_MIX=0.55 준수.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# ---- 필드 쌍 강조 스타일 (확정 기준) ----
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

CM_YAML = """
name: random-generator-config
data:
  PATTERN: Configuration Resource
  SEED: "432576345"
  application.properties: |
"""

RESULT_LINES = [
    ("ENV: PATTERN·CONFIG_PATTERN·CONFIG_SEED", "env"),
    ("CONFIG_application.properties (셸 비호환)", "skip"),
    ("/config/spring/myapp.properties (0400)", "file"),
]

POD_YAML = """
env:
- name: PATTERN
  valueFrom:
    configMapKeyRef:
      name: random-generator-config
      key: PATTERN
envFrom:
- configMapRef:
    name: random-generator-config
  prefix: CONFIG_
volumeMounts:
- name: config-volume
  mountPath: /config
volumes:
- name: config-volume
  configMap:
    name: random-generator-config
    items:
    - key: application.properties
      path: spring/myapp.properties
      mode: 0400
"""


def width_of(rows, kind):
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(kind) * 7.6) + 2 * TEXT_X)


cm_rows = CM_YAML.strip("\n").split("\n")
pod_rows = POD_YAML.strip("\n").split("\n")
res_rows = [r[0] for r in RESULT_LINES]

LX, TY = 28, 100
LW = max(width_of(cm_rows, "ConfigMap"),
         width_of(res_rows, "주입 결과"))
RW = width_of(pod_rows, "Pod · random-generator")

CM_H = HEAD + len(cm_rows) * ROW + BOT
POD_H = HEAD + len(pod_rows) * ROW + BOT
RES_H = HEAD + len(res_rows) * ROW + BOT

CORRIDOR = 148
RX = LX + LW + CORRIDOR
W = max(920, RX + RW + 44)
W = ((W + 3) // 4) * 4

# Result 상자는 row 10(y=341)과 row 13(y=407) 사이에서 C_ENV·C_FILE 교차를 줄이도록 y=320에 배치
RES_Y = 320
LEG_Y = TY + POD_H + 24
H = LEG_Y + 48

d = D(W, H, "KUBERNETES PATTERNS · 20-01",
      "Pod가 ConfigMap을 참조하는 YAML 필드 연결",
      "우측 Pod 매니페스트의 configMapKeyRef, envFrom, volumeMounts, volumes 필드가 좌측 ConfigMap의 이름·키와 "
      "컨테이너 내부 환경변수(PATTERN·CONFIG_PATTERN·CONFIG_SEED)·파일 경로로 1:1 연결되는 필드 연결도.",
      lead="같은 색 테두리가 한 쌍이며 화살표는 찾는 쪽(Pod)에서 대상(ConfigMap·결과)으로 향합니다")

C_NAME, C_KEY, C_ENV, C_FILE = (mix(c, PAPER2, HL_STROKE_MIX) for c in (OK, ACC, INFO, WARN))
C_VOL = mix(MUTED, PAPER2, 0.78)
MK = {}
for _c, _n in ((C_NAME, "name"), (C_KEY, "key"), (C_ENV, "env"), (C_FILE, "file"), (C_VOL, "vol")):
    MK[_c] = "p_" + _n
    d.o.insert(d.o.index("</defs>"),
               f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
               f'markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" '
               f'height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def draw_yaml(bx, by, bw, kind, rows, marks):
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        stripped = txt.lstrip()
        ind = len(txt) - len(stripped)
        x0 = round(bx + TEXT_X + ind * CW, 1)
        fill = INK if col else MUTED
        # YAML 시퀀스 하이픈('- ')은 별도 토큰으로 찍어 산문 불릿 오탐을 피하면서 고정폭 정렬 유지
        if stripped.startswith("- "):
            d.t(x0, cy + 4, "-", FS, fill, MONO, "start")
            d.t(round(x0 + 2 * CW, 1), cy + 4, stripped[2:], FS, fill, MONO, "start")
        else:
            d.t(x0, cy + 4, stripped, FS, fill, MONO, "start")
    return h


def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)


# ── 상자 렌더링 ──────────────────────────────────────────────────────────────
# ConfigMap 행: 1 name, 3 PATTERN, 4 SEED(envFrom 대상), 5 application.properties
draw_yaml(LX, TY, LW, "ConfigMap", cm_rows,
          {1: C_NAME, 3: C_KEY, 4: C_ENV, 5: C_KEY})

# 컨테이너 주입 결과 상자
d.box(LX, RES_Y, LW, RES_H, PAPER2, RULE, 1.0, 6)
d.t(LX + TEXT_X, RES_Y + 21, "주입 결과", 13, INK, KR, "start", 600)
for n, (txt, kind) in enumerate(RESULT_LINES, 1):
    cy = rc(RES_Y, n)
    if kind == "env":
        hl(LX, cy, LW, C_ENV)
        d.t(LX + TEXT_X, cy + 4, txt, FS, INK, MONO, "start")
    elif kind == "file":
        hl(LX, cy, LW, C_FILE)
        d.t(LX + TEXT_X, cy + 4, txt, FS, INK, MONO, "start")
    else:
        hl(LX, cy, LW, C_ENV)
        d.t(LX + TEXT_X, cy + 4, txt, FS, MUTED, KR, "start")

# Pod 상자
# 행 번호: 2 env name(PATTERN), 5 name(ref), 6 key(PATTERN), 9 name(envFrom), 10 prefix,
#          12 volMount name, 13 mountPath, 15 vol name, 17 name(vol), 19 key(app.props), 20 path, 21 mode
draw_yaml(RX, TY, RW, "Pod · random-generator", pod_rows,
          {2: C_ENV, 5: C_NAME, 6: C_KEY, 9: C_NAME, 10: C_ENV,
           12: C_VOL, 13: C_FILE, 15: C_VOL,
           17: C_NAME, 19: C_KEY, 20: C_FILE, 21: C_FILE})

# ── 연결선 (우측 Pod -> 좌측 ConfigMap / 결과) ────────────────────────────────
LR = LX + LW
RL = RX

X_NAME = RL - 24
X_KEY1 = RL - 48
X_KEY2 = RL - 72
X_ENV = RL - 96
X_FILE = RL - 120

# 초록(OK): 세 곳의 name: random-generator-config -> ConfigMap metadata.name (행 1)
d.path(f"M {RL + HL_INSET} {rc(TY, 5)} L {X_NAME} {rc(TY, 5)}", C_NAME, ARROW_SW)
d.path(f"M {RL + HL_INSET} {rc(TY, 9)} L {X_NAME} {rc(TY, 9)}", C_NAME, ARROW_SW)
d.path(f"M {RL + HL_INSET} {rc(TY, 17)} L {X_NAME} {rc(TY, 17)}", C_NAME, ARROW_SW)
link([(X_NAME, rc(TY, 17)), (X_NAME, rc(TY, 1)), (LR - HL_INSET + 2, rc(TY, 1))], C_NAME)

# 주황(ACC): key: PATTERN (행 6) -> ConfigMap data.PATTERN (행 3)
link([(RL + HL_INSET, rc(TY, 6)), (X_KEY1, rc(TY, 6)),
      (X_KEY1, rc(TY, 3)), (LR - HL_INSET + 2, rc(TY, 3))], C_KEY)

# 주황(ACC): key: application.properties (행 19) -> ConfigMap data.application.properties (행 5)
link([(RL + HL_INSET, rc(TY, 19)), (X_KEY2, rc(TY, 19)),
      (X_KEY2, rc(TY, 5)), (LR - HL_INSET + 2, rc(TY, 5))], C_KEY)

# 파랑(INFO): env name: PATTERN (행 2) · prefix: CONFIG_ (행 10) -> ConfigMap SEED (행 4) 및 결과 ENV (행 1·2)
d.path(f"M {RL + HL_INSET} {rc(TY, 2)} L {X_ENV} {rc(TY, 2)}", C_ENV, ARROW_SW)
d.path(f"M {RL + HL_INSET} {rc(TY, 10)} L {X_ENV} {rc(TY, 10)}", C_ENV, ARROW_SW)
d.line(X_ENV, rc(TY, 2), X_ENV, rc(RES_Y, 2), C_ENV, ARROW_SW)
link([(X_ENV, rc(TY, 4)), (LR - HL_INSET + 2, rc(TY, 4))], C_ENV)
link([(X_ENV, rc(RES_Y, 1)), (LR - HL_INSET + 2, rc(RES_Y, 1))], C_ENV)
link([(X_ENV, rc(RES_Y, 2)), (LR - HL_INSET + 2, rc(RES_Y, 2))], C_ENV)

# 회색(MUTED): Pod 내부 volumeMounts[].name (행 12) -> volumes[].name (행 15) (우측 여백 경유)
PR = RX + RW
link([(PR - HL_INSET, rc(TY, 12)), (PR + 16, rc(TY, 12)),
      (PR + 16, rc(TY, 15)), (PR - HL_INSET + 2, rc(TY, 15))], C_VOL)

# 노랑(WARN): mountPath (행 13) · path (행 20) · mode (행 21) -> 결과 FILE (행 3) 버스 합류
d.path(f"M {RL + HL_INSET} {rc(TY, 13)} L {X_FILE} {rc(TY, 13)}", C_FILE, ARROW_SW)
d.path(f"M {RL + HL_INSET} {rc(TY, 20)} L {X_FILE} {rc(TY, 20)}", C_FILE, ARROW_SW)
d.path(f"M {RL + HL_INSET} {rc(TY, 21)} L {X_FILE} {rc(TY, 21)}", C_FILE, ARROW_SW)
link([(X_FILE, rc(TY, 21)), (X_FILE, rc(RES_Y, 3)), (LR - HL_INSET + 2, rc(RES_Y, 3))], C_FILE)

# ── 범례 ─────────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("ConfigMap 이름", C_NAME),
    ("참조 키", C_KEY),
    ("env · envFrom", C_ENV),
    ("볼륨명", C_VOL),
    ("경로 · mode", C_FILE),
])

d.save("20-01.field-links.svg")
print("ok gen-20-01.field-links", W, H, LW, RW)

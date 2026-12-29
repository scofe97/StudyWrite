# 사실 출처: 07-01.K8s 위 Jenkins·동적 Pod.md 「2. Helm 차트와 JCasC 경계」의 values 코드 블록과
#           그 값을 `helm template jenkins jenkins/jenkins --version 5.14.10 -n jenkins -f values-07-01.yaml` 로 렌더한 결과
# 타입 스펙: type-er
# 렌더 값 출처: jenkins/jenkins 차트 5.14.10 (앱 2.580.3). 상자 안 YAML 은 렌더 결과(rendered.yaml)에서 글자 그대로 옮겼다.
#   줄인 곳은 `...` 한 줄로 표시했다. 줄인 것: 오브젝트 맨 앞의 `# Source:` 주석, 공통 라벨 네 줄, 연결과 무관한 env·설정 키,
#   StatefulSet 의 나머지 컨테이너·볼륨. values 키 순서는 중앙 점선 교차를 없애도록 §2 코드 블록과 동일하게 정렬했다.
# 화살표: 찾는 쪽 -> 찾아지는 쪽. 점선은 values 값이 렌더되며 복사된 길, 실선은 필드가 라벨·경로로 다른 필드를 찾는 길이다.
"""07-01 §2 values 의 네 값과 렌더된 오브젝트 필드의 연결 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.helm-values-field-links.py
"""
import os
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, ACC, OK, WARN, BAD, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO  # noqa: E402

# ---- 상자에 들어가는 YAML (렌더 파일과 글자 그대로. `...` 한 줄은 생략 표시) ----
VALUES = """
controller:
  JCasC:
    configScripts:
      system-message: |    # 키는 설정 파일 이름이 됨
        jenkins:
          systemMessage: "Managed as code"
  numExecutors: 0          # 차트 기본값
agent:
  containerCap: 20         # Agent Pod 상한 (기본 10)
persistence:
  size: "20Gi"             # JENKINS_HOME PVC
"""
SYS = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: "jenkins-jenkins-config-system-message"
  namespace: jenkins
  labels:
    ...
    jenkins-jenkins-config: "true"
data:
  system-message.yaml: |-
    jenkins:
      systemMessage: "Managed as code"
"""
DEF = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: "jenkins-jenkins-jcasc-config"
  labels:
    ...
    jenkins-jenkins-config: "true"
data:
  jcasc-default-config.yaml: |-
    jenkins:
      ...
      numExecutors: 0
      ...
      clouds:
      - kubernetes:
          containerCapStr: "20"
          ...
"""
PVC = """
kind: PersistentVolumeClaim
apiVersion: v1
metadata:
  name: jenkins
  ...
spec:
  ...
  resources:
    requests:
      storage: "20Gi"
"""
STS = """
apiVersion: apps/v1
kind: StatefulSet
spec:
  template:
    spec:
      initContainers:
        - name: config-reload-init
          env:
            ...
            - name: LABEL
              value: "jenkins-jenkins-config"
            ...
            - name: FOLDER
              value: "/var/jenkins_home/casc_configs"
            ...
      containers:
        - name: jenkins
          env:
            ...
            - name: CASC_JENKINS_CONFIG
              value: /var/jenkins_home/casc_configs
            ...
"""

# ---- 렌더 파일 대조 ----
RENDER = pathlib.Path(os.environ.get("JK0701_RENDER", "/private/tmp/cc-jk0701helmfl/rendered.yaml"))
MD = pathlib.Path(__file__).resolve().parents[2]


def rows_of(yaml):
    return yaml.strip("\n").split("\n")


def check_render(yaml, doc_marker):
    """`...` 줄을 뺀 모든 줄이 렌더 파일의 해당 오브젝트 안에 같은 순서로 글자 그대로 있는지 확인한다."""
    docs = [x for x in RENDER.read_text(encoding="utf-8").split("\n---\n") if doc_marker in x]
    assert len(docs) == 1, (doc_marker, len(docs))
    lines = docs[0].split("\n")
    pos = 0
    for r in rows_of(yaml):
        if r.strip() == "...":
            continue
        pos = lines.index(r, pos) + 1


if RENDER.exists():
    check_render(SYS, 'name: "jenkins-jenkins-config-system-message"')
    check_render(DEF, 'name: "jenkins-jenkins-jcasc-config"')
    check_render(PVC, "kind: PersistentVolumeClaim")
    check_render(STS, "kind: StatefulSet")
    print("렌더 대조 통과")
else:
    print("렌더 파일 없음 — 대조 생략")
_md = next(MD.glob("07-01.*.md"), None)
if _md is not None:
    _blk = re.search(r"```yaml\n(controller:.*?)\n```", _md.read_text(encoding="utf-8"), re.S)
    if _blk:
        assert _blk.group(1) == VALUES.strip("\n"), "07-01 §2 values 블록과 다르다"

# ---- 스타일 상수 (diagram-draw 「필드 연결도」 표 값) ----
HL_INSET = 8
TEXT_X = 18
ROW = 22
HL_H = ROW - 4
HEAD = ROW + 10
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS, CW, CWK = 11, 6.6, 11.0


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


def tw(s):
    return sum(CWK if unicodedata.east_asian_width(ch) in "WF" else CW for ch in s)


def width(yaml, kind):
    w = max(tw(r) for r in rows_of(yaml))
    return int(max(w, tw(kind) * 1.1) + 2 * TEXT_X)


def height(yaml):
    return HEAD + len(rows_of(yaml)) * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


def row_no(yaml, needle, nth=1):
    hits = [i for i, r in enumerate(rows_of(yaml), 1) if needle in r]
    return hits[nth - 1]


# 색: 한 쌍마다 하나. 라벨 찾기(C_LBL)는 방향 시인성을 위해 고대비 BAD 사용
C_SYS, C_NUM, C_CAP, C_SIZE, C_DIR = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN, INK))
C_LBL = BAD

# ---- 레이아웃 (D 를 만들기 전에 높이를 계산한다) ----
PX, TOP = 32, 108
LEFT_W = max(width(VALUES, "values (07-01 §2)"), width(PVC, "PersistentVolumeClaim · jenkins"))
GAP = 84
RX = PX + LEFT_W + GAP
RIGHT_W = max(width(SYS, "ConfigMap (system-message)"),
              width(DEF, "ConfigMap (기본 JCasC)"),
              width(STS, "StatefulSet · jenkins (발췌)"))
W = RX + RIGHT_W + 32
assert W <= 1000, W

SY = TOP
DY = TOP + height(VALUES) + 52
BY = TOP
CY = BY + height(SYS) + 40
EY = CY + height(DEF) + 40
H = EY + height(STS) + 124
H = (H + 3) // 4 * 4

d = D(W, H, "JENKINS · 07-01 §2 · HELM VALUES",
      "values 네 줄은 렌더된 오브젝트의 어느 필드가 되는가",
      "07-01 §2 의 values 가 helm template 으로 렌더되어 두 JCasC ConfigMap 과 PVC 의 필드가 되는 길, 그리고 StatefulSet 의 config-reload-init 이 라벨로 두 ConfigMap 을 찾아 casc_configs 폴더에 복사하는 길을 보여 주는 필드 연결도.",
      lead="점선은 values 값이 렌더되며 복사된 길, 실선은 StatefulSet 이 라벨·경로로 필드를 찾는 길입니다")

MK = {}
for _c, _n, _sz in ((C_SYS, "sys", 6.5), (C_NUM, "num", 6.5), (C_CAP, "cap", 6.5),
                    (C_SIZE, "size", 6.5), (C_LBL, "lbl", 8.0), (C_DIR, "dir", 6.5)):
    MK[_c] = "m_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="m_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="{_sz}" markerHeight="{_sz}" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" '
        f'fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def res(bx, by, bw, kind, yaml, marks):
    rows = rows_of(yaml)
    h = height(yaml)
    assert h == HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")
    return h


def link(pts, col, dash=None, sw=ARROW_SW):
    d.arrow(pts, col, MK[col], sw, dash)


# 강조할 줄
v_sys, v_num, v_cap, v_size = (row_no(VALUES, k) for k in ("system-message:", "numExecutors", "containerCap", "size:"))
s_key, s_msg = row_no(SYS, "system-message.yaml"), row_no(SYS, "systemMessage")
s_lbl = row_no(SYS, "jenkins-jenkins-config:")
d_lbl = row_no(DEF, "jenkins-jenkins-config:")
d_num, d_cap = row_no(DEF, "numExecutors"), row_no(DEF, "containerCapStr")
p_sto = row_no(PVC, "storage")
e_lbl = row_no(STS, '"jenkins-jenkins-config"')
e_dir1, e_dir2 = row_no(STS, "/var/jenkins_home/casc_configs", 1), row_no(STS, "/var/jenkins_home/casc_configs", 2)

res(PX, SY, LEFT_W, "values (07-01 §2)", VALUES,
    {v_sys: C_SYS, v_sys + 1: C_SYS, v_sys + 2: C_SYS, v_num: C_NUM, v_cap: C_CAP, v_size: C_SIZE})
res(PX, DY, LEFT_W, "PersistentVolumeClaim · jenkins", PVC, {p_sto: C_SIZE})
res(RX, BY, RIGHT_W, "ConfigMap (system-message)", SYS,
    {s_key: C_SYS, s_key + 1: C_SYS, s_msg: C_SYS, s_lbl: C_LBL})
res(RX, CY, RIGHT_W, "ConfigMap (기본 JCasC)", DEF, {d_lbl: C_LBL, d_num: C_NUM, d_cap: C_CAP})
res(RX, EY, RIGHT_W, "StatefulSet · jenkins (발췌)", STS, {e_lbl: C_LBL, e_dir1: C_DIR, e_dir2: C_DIR})

PR, RL = PX + LEFT_W, RX
# values -> 렌더 오브젝트 (복사, 점선) — 위→아래 순서 정렬로 중앙 점선 교차 0회
X_CAP, X_NUM, X_SYS = PR + 18, PR + 38, PR + 58
link([(PR - HL_INSET, rc(SY, v_sys)), (X_SYS, rc(SY, v_sys)), (X_SYS, rc(BY, s_key)), (RL + HL_INSET - 2, rc(BY, s_key))], C_SYS, "5 4")
link([(PR - HL_INSET, rc(SY, v_num)), (X_NUM, rc(SY, v_num)), (X_NUM, rc(CY, d_num)), (RL + HL_INSET - 2, rc(CY, d_num))], C_NUM, "5 4")
link([(PR - HL_INSET, rc(SY, v_cap)), (X_CAP, rc(SY, v_cap)), (X_CAP, rc(CY, d_cap)), (RL + HL_INSET - 2, rc(CY, d_cap))], C_CAP, "5 4")

# values size -> PVC storage: 왼쪽 여백으로 돌아 내려간다
XL = PX - 16
link([(PX + HL_INSET, rc(SY, v_size)), (XL, rc(SY, v_size)), (XL, rc(DY, p_sto)), (PX + HL_INSET - 2, rc(DY, p_sto))], C_SIZE, "5 4")

# StatefulSet LABEL -> 두 ConfigMap 라벨 키 (찾는 쪽 -> 찾아지는 쪽), 오른쪽 여백으로 올라가 분기
XR = RX + RIGHT_W + 16
link([(RX + RIGHT_W - HL_INSET, rc(EY, e_lbl)), (XR, rc(EY, e_lbl)), (XR, rc(BY, s_lbl)), (RX + RIGHT_W - HL_INSET + 2, rc(BY, s_lbl))], C_LBL, None, 1.8)
link([(XR, rc(CY, d_lbl)), (RX + RIGHT_W - HL_INSET + 2, rc(CY, d_lbl))], C_LBL, None, 1.8)

# StatefulSet 본 컨테이너 CASC_JENKINS_CONFIG -> initContainer(config-reload-init)가 쓰는 FOLDER
XD = RX - 18
link([(RX + HL_INSET, rc(EY, e_dir2)), (XD, rc(EY, e_dir2)), (XD, rc(EY, e_dir1)), (RX + HL_INSET - 2, rc(EY, e_dir1))], C_DIR)

# 보조 메모 (왼쪽 하단 빈 공간)
d.t(PX, DY + height(PVC) + 28, "containerCap(정수) → containerCapStr(문자열)", 12, MUTED, KR, "start")
d.t(PX, DY + height(PVC) + 48, "... 은 렌더 결과 생략 (차트 5.14.10)", 12, SOFT, KR, "start")

# 범례 (색 6종 + 선 모양 2종)
LY = H - 76
d.line(12, LY, W - 12, LY, RULE, 0.8)
d.t(12, LY + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 72
for lab, c in (("system-message", C_SYS), ("numExecutors", C_NUM), ("containerCap", C_CAP),
               ("persistence.size", C_SIZE), ("라벨 찾기", C_LBL), ("casc 폴더", C_DIR)):
    d.o.append(f'<rect x="{lx}" y="{LY + 12}" width="14" height="12" rx="2" fill="{c}{HL_FILL_ALPHA}" stroke="{c}" stroke-width="1.1"/>')
    d.t(lx + 20, LY + 22, lab, 11, MUTED, KR, "start")
    lx += int(32 + tw(lab) * 0.95)
assert lx < W, lx

# 둘째 범례 줄: 점선/실선 구분
LY2 = LY + 46
sx = 72
for lab, dash, col, mk in (
    ("점선 · values 렌더 복사", "5 4", MUTED, "ar"),
    ("실선 · 라벨·경로 참조 (찾는 쪽 → 찾아지는 쪽)", None, C_LBL, MK[C_LBL]),
):
    d.arrow([(sx, LY2 - 4), (sx + 32, LY2 - 4)], col, mk, 1.5, dash)
    d.t(sx + 40, LY2, lab, 11, MUTED, KR, "start")
    sx += int(60 + tw(lab) * 1.05)

d.save("07-01.helm-values-field-links.svg")
print("ok", W, H, LEFT_W, RIGHT_W)

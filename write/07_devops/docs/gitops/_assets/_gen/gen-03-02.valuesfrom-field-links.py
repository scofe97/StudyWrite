#!/usr/bin/env python3
# 타입 스펙: type-er
# 03-02 §2 — kustomization.yaml -> ConfigMap(wave 0) -> HelmRelease(wave 1) -> HelmRepository(type: oci) YAML 필드 연결도.
# 필드 순서 조정 선언: 선 교차를 완전히 제거하기 위해 HelmRelease.spec 안에서 valuesFrom 을 chart 위로,
# valuesFrom 항목 안에서 valuesKey 를 name 위로 배치했다(YAML 매핑 키 순서는 동작에 무관).
# 간결화 선언: 각 리소스 apiVersion/kind 는 상자 제목에 표기하고 본체에는 연결에 참여하는 핵심 YAML 블록만 남겼다.
# 본문 근거: 03-02 §2 「OCI 차트 반입과 values 분리」.
# 공식 근거: Kustomize v5+ (sortOptions.order: fifo, generatorOptions.disableNameSuffixHash: true, configMapGenerator),
#           Argo CD Sync Waves (argocd.argoproj.io/sync-wave: "1", 기본 wave 0),
#           Flux HelmRelease v2 (spec.valuesFrom, spec.chart.spec.sourceRef) & HelmRepository v1 (spec.type: oci).
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색."""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# ── 1. 필드 연결도 표준 상수 (diagram-draw 「필드 연결도」 정본) ─────────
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

KUST = """
sortOptions:
  order: fifo
generatorOptions:
  disableNameSuffixHash: true
configMapGenerator:
  - name: argocd-values-cm
    files: [values-cm.yaml]
"""

CM = """
metadata:
  name: argocd-values-cm
  namespace: argocd
data:
  values-cm.yaml: "..."
"""

HR = """
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "1"
spec:
  valuesFrom:
    - kind: ConfigMap
      valuesKey: values-cm.yaml
      name: argocd-values-cm
  chart:
    spec:
      chart: argo-cd
      sourceRef:
        kind: HelmRepository
        name: harbor-oci
"""

REPO = """
metadata:
  name: harbor-oci
  namespace: flux-system
spec:
  type: oci
  url: oci://harbor.example.com/charts
"""


def rows_of(yaml_txt):
    return yaml_txt.strip("\n").split("\n")


def box_h(yaml_txt):
    return HEAD + len(rows_of(yaml_txt)) * ROW + BOT


def rc(by, n):
    """행 n(1부터)의 중심 y."""
    return by + HEAD + (n - 1) * ROW + ROW // 2


# ── 2. 레이아웃 좌표 계산 (4의 배수, 선 교차 0, 직선 정렬) ───────────────
W = 960
LX = 28
LW = 352                # 좌측 열 x = 28..380
RX = 500
RW = 376                # 우측 열 x = 500..876 (우측 외부 레일 876..944 = 68px)

KY = 100                # kustomization.yaml (7행, h=197 -> 100..297)
CMY = KY + 2 * ROW      # 144 (6행, h=175 -> 144..319) — 행5 y=275 == KUST 행7 y=275 정확 일치
HRY = 360               # HelmRelease wave 1 (14행, h=351 -> 360..711)
REPOY = HRY + box_h(HR) - box_h(REPO)   # 536..711 (HelmRelease 바닥 711과 일치)
LEGEND_Y = HRY + box_h(HR) + 25         # 736
H = LEGEND_Y + 52                       # 788 (하단 여백 >= 28px)

d = D(
    W,
    H,
    "GITOPS · 03-02 · FIELD LINKS",
    "valuesFrom · sync-wave · OCI 필드 연결",
    "kustomization.yaml 의 disableNameSuffixHash 와 configMapGenerator 가 고정 이름 ConfigMap 을 만들고, "
    "sync-wave 1 로 지연된 HelmRelease 가 valuesFrom 의 name·valuesKey 로 ConfigMap 을, "
    "chart.spec.sourceRef 로 OCI HelmRepository 를 참조하는 YAML 필드 연결도.",
    "같은 색 테두리가 한 쌍입니다. 화살표는 참조·생성 쪽에서 대상 필드로 향합니다",
)

# 4종 상태색(INFO·WARN·ACC·OK)을 필드 쌍 색으로 혼합해 범례와 일치시킨다
C_CM = mix(INFO, PAPER2, HL_STROKE_MIX)
C_KEY = mix(WARN, PAPER2, HL_STROKE_MIX)
C_WAVE = mix(ACC, PAPER2, HL_STROKE_MIX)
C_OCI = mix(OK, PAPER2, HL_STROKE_MIX)

MK = {}
for _c, _n in ((C_CM, "cm"), (C_KEY, "key"), (C_WAVE, "wave"), (C_OCI, "oci")):
    MK[_c] = "fl_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="fl_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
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


# ── 3. 리소스 4개 상자 그리기 ────────────────────────────────────────────
res(
    LX,
    KY,
    LW,
    "kustomization.yaml",
    KUST,
    {4: C_CM, 6: C_CM, 7: C_KEY},
)
res(
    RX,
    CMY,
    RW,
    "ConfigMap · wave 0",
    CM,
    {2: C_CM, 5: C_KEY},
)
res(
    RX,
    HRY,
    RW,
    "HelmRelease · wave 1",
    HR,
    {3: C_WAVE, 7: C_KEY, 8: C_CM, 14: C_OCI},
    focal_rows=(3,),
)
res(
    LX,
    REPOY,
    LW,
    "HelmRepository · oci",
    REPO,
    {2: C_OCI, 5: C_OCI},
)

# ── 4. 직각 연결선 (교차 0건, 직선 정렬) ────────────────────────────────
LR = LX + LW            # 380
RR = RX + RW            # 876

# (1) kustomization.yaml -> ConfigMap (고정 이름, 좌측 복도)
link(
    [(LR - HL_INSET, rc(KY, 6)), (440, rc(KY, 6)), (440, rc(CMY, 2)), (RX + HL_INSET - 2, rc(CMY, 2))],
    C_CM,
)
# (2) kustomization.yaml -> ConfigMap (values 파일 키, 수평 직선 y=275)
link(
    [(LR - HL_INSET, rc(KY, 7)), (RX + HL_INSET - 2, rc(CMY, 5))],
    C_KEY,
)
# (3) HelmRelease valuesKey -> ConfigMap data 키 (우측 내부 레일 x=904)
link(
    [(RR - HL_INSET, rc(HRY, 7)), (904, rc(HRY, 7)), (904, rc(CMY, 5)), (RR - HL_INSET + 2, rc(CMY, 5))],
    C_KEY,
)
# (4) HelmRelease valuesFrom.name -> ConfigMap metadata.name (우측 외부 레일 x=928)
link(
    [(RR - HL_INSET, rc(HRY, 8)), (928, rc(HRY, 8)), (928, rc(CMY, 2)), (RR - HL_INSET + 2, rc(CMY, 2))],
    C_CM,
)
# (5) HelmRelease sync-wave "1" -> ConfigMap wave 0 선행 보장 (focal, 점선)
link(
    [(RX + HL_INSET, rc(HRY, 3)), (440, rc(HRY, 3)), (440, 340), (688, 340), (688, CMY + box_h(CM) + 2)],
    C_WAVE,
    dash="4 3",
)
d.t(430, 396, "wave 0 선행", 13, ACC, KR, "end", 600)

# (6) HelmRelease sourceRef.name -> HelmRepository metadata.name (좌측 하단 복도)
link(
    [(RX + HL_INSET, rc(HRY, 14)), (440, rc(HRY, 14)), (440, rc(REPOY, 2)), (LR - HL_INSET + 2, rc(REPOY, 2))],
    C_OCI,
)

# ── 5. 범례 ────────────────────────────────────────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("ConfigMap 이름", C_CM),
        ("values 키", C_KEY),
        ("wave 0 선행", C_WAVE),
        ("OCI 소스 참조", C_OCI),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "03-02.valuesfrom-field-links.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)

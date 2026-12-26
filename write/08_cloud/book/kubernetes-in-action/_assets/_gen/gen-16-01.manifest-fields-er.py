# 16-01 §3 — StatefulSet · headless Service · Pod · PVC 키 필드 연결도
# 본문: StatefulSet의 serviceName·selector·volumeClaimTemplates가 headless Service, 생성된 Pod(자동 생성 DNS),
#       전용 PVC 이름(<template>-<name>-<ordinal>)으로 어떻게 이어지는지 보인다.
#       Service selector는 Pod labels를 가리키고, volumeClaimTemplates.metadata.name은 volumeMounts[].name과 일치한다.
# 필드 순서: 교차를 줄이려고 StatefulSet 핵심 필드를 원문 순서대로 두고 오른쪽 열에 Service → Pod → PVC를 세로 배치했다.
# 타입 스펙: type-er — 엔티티(리소스 4종)·핵심 필드·이름/라벨 참조 관계. 같은 색 테두리가 연결 쌍이다.
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO


def mix(c, bg, t):
    """c 를 t 비율, bg 를 1-t 비율로 섞은 16진 색"""
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


# 필드 쌍 강조 스타일 (diagram-draw 「필드 연결도는 상자 폭과 순서부터 정한다」 확정값)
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

W, H = 960, 596
d = D(
    W, H,
    "KUBERNETES IN ACTION · 16-01",
    "StatefulSet · Service · Pod · PVC 필드 연결",
    "StatefulSet의 metadata.name, serviceName, selector, volumeClaimTemplates가 headless Service, 생성된 Pod(자동 생성 DNS), 전용 PVC로 연결되는 관계도.",
    "같은 색 테두리가 연결 쌍 · 화살표는 참조·생성 방향(점선은 자동 생성 DNS)",
)

C_SVC, C_SEL, C_POD, C_PVC = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, ACC, WARN))
MK = {}
for _c, _n in ((C_SVC, "svc"), (C_SEL, "sel"), (C_POD, "pod"), (C_PVC, "pvc")):
    MK[_c] = "p_" + _n
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{_n}" viewBox="0 0 8 8" refX="7" refY="4" '
        f'markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>',
    )


def rc(by, n, extra=0):
    """행 n(1부터)의 중심 y"""
    return by + HEAD + (n - 1) * ROW + ROW // 2 + extra


def box_width(yaml, title):
    rows = yaml.strip("\n").split("\n")
    w = max(len(r) for r in rows) * CW
    return int(max(w, len(title) * 7.6) + 2 * TEXT_X)


def hl(bx, cy, bw, col, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" '
        f'rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"{ds}/>'
    )


def entity(bx, by, bw, title, yaml, marks, focal=False, divider_before=None, kr_rows=None, dashed_marks=None, div_gap=8):
    rows = yaml.strip("\n").split("\n")
    kr_rows = kr_rows or set()
    dashed_marks = dashed_marks or set()
    bh = HEAD + len(rows) * ROW + BOT + (div_gap if divider_before else 0)
    if focal:
        d.o.append(
            f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" '
            f'fill="{PAPER2}" stroke="{ACC}" stroke-width="1.4"/>'
        )
    else:
        d.box(bx, by, bw, bh, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, title, 12, ACC if focal else INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        extra = div_gap if (divider_before and n >= divider_before) else 0
        cy = rc(by, n, extra)
        if divider_before and n == divider_before:
            dy = cy - ROW // 2 - div_gap // 2
            d.line(bx + HL_INSET, dy, bx + bw - HL_INSET, dy, RULE, 0.8, "3 3")
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col, dash="4 3" if n in dashed_marks else None)
        ind = len(txt) - len(txt.lstrip())
        if n in kr_rows:
            d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), 12, MUTED, KR, "start")
        else:
            d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")
    return bh


STS = """
metadata.name: quiz
spec:
  serviceName: quiz-pods
  selector.matchLabels:
    app: quiz
  template:
    labels: { app: quiz }
    volumeMounts[].name: db-data
  volumeClaimTemplates:
    metadata.name: db-data
"""

SVC = """
metadata.name: quiz-pods
spec:
  clusterIP: None
  publishNotReadyAddresses: true
  selector: { app: quiz }
"""

POD = """
metadata.name: quiz-0
labels: { app: quiz }
volumes[].claimName: db-data-quiz-0
자동 생성 DNS (YAML 필드 아님)
quiz-0.quiz-pods.kiada.svc.cluster.local
"""

PVC = """
metadata.name: db-data-quiz-0
accessModes: [ReadWriteOnce]
"""

PX, PY = 24, 96
PW = max(box_width(STS, "StatefulSet · quiz"), 288)  # 288 -> PR = 312
RX = 516                                             # 우측 열 시작 (채널 x: 344, 376, 412, 448, 480)
RW = max(
    box_width(SVC, "Service (headless) · quiz-pods"),
    box_width(POD, "Pod · quiz-0"),
    box_width(PVC, "PVC · db-data-quiz-0"),
    384,
)                                                    # 384 -> 끝 x = 900, 우측 채널 932 < 960

SY = 96
h_svc = entity(RX, SY, RW, "Service (headless) · quiz-pods", SVC, {1: C_SVC, 5: C_SEL})

POY = 268                                            # 96 + 153 + 19 = 268
h_pod = entity(
    RX, POY, RW, "Pod · quiz-0", POD,
    {1: C_POD, 2: C_SEL, 3: C_PVC, 5: C_SVC},
    divider_before=4, kr_rows={4}, dashed_marks={5},
)

PVY = 448                                            # 268 + 161 + 19 = 448
h_pvc = entity(RX, PVY, RW, "PVC · db-data-quiz-0", PVC, {1: C_PVC})

entity(
    PX, PY, PW, "StatefulSet · quiz", STS,
    {1: C_POD, 3: C_SVC, 5: C_SEL, 7: C_SEL, 8: C_PVC, 10: C_PVC},
    focal=True,
)

PR, RL, RR = PX + PW, RX, RX + RW


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash=dash)


# 1) 오렌지(ACC): StatefulSet metadata.name → Pod metadata.name (<name>-<ordinal>)
ch_pod = PR + 32                                     # 344
link([(PR - HL_INSET, rc(PY, 1)), (ch_pod, rc(PY, 1)), (ch_pod, rc(POY, 1)), (RL + HL_INSET - 2, rc(POY, 1))], C_POD)
d.t(PR + 10, rc(PY, 1) - 6, "1", 10, MUTED, MONO, "start")
d.t(RL - 14, rc(POY, 1) - 6, "N", 10, MUTED, MONO, "end")

# 2) 파랑(INFO): serviceName → Service metadata.name(실선) 및 Pod 자동 생성 DNS(점선)
ch_svc = PR + 64                                     # 376
link([(PR - HL_INSET, rc(PY, 3)), (ch_svc, rc(PY, 3)), (ch_svc, rc(SY, 1)), (RL + HL_INSET - 2, rc(SY, 1))], C_SVC)
link([(ch_svc, rc(PY, 3)), (ch_svc, rc(POY, 5, 8)), (RL + HL_INSET - 2, rc(POY, 5, 8))], C_SVC, dash="4 3")
d.t(RL - 14, rc(SY, 1) - 6, "1", 10, MUTED, MONO, "end")

# 3) 초록(OK): StatefulSet selector·template.labels → Pod labels, Service selector → Pod labels(우측)
ch_sel = PR + 100                                    # 412
link([(PR - HL_INSET, rc(PY, 5)), (ch_sel, rc(PY, 5)), (ch_sel, rc(POY, 2)), (RL + HL_INSET - 2, rc(POY, 2))], C_SEL)
d.path(f"M {PR - HL_INSET} {rc(PY, 7)} L {ch_sel} {rc(PY, 7)}", C_SEL, ARROW_SW)
ch_r = RR + 32                                       # 932
link([(RR - HL_INSET, rc(SY, 5)), (ch_r, rc(SY, 5)), (ch_r, rc(POY, 2)), (RR - HL_INSET + 2, rc(POY, 2))], C_SEL)

# 4) 앰버(WARN): volumeMounts[].name · volumeClaimTemplates.metadata.name → Pod volumes[].claimName & PVC metadata.name
#    Pod volumes[].claimName → PVC metadata.name (우측 참조)
ch_pvc_pod = PR + 136                                # 448
ch_pvc_pvc = PR + 168                                # 480
link([(PR - HL_INSET, rc(PY, 8)), (ch_pvc_pod, rc(PY, 8)), (ch_pvc_pod, rc(POY, 3)), (RL + HL_INSET - 2, rc(POY, 3))], C_PVC)
d.path(f"M {PR - HL_INSET} {rc(PY, 10)} L {ch_pvc_pod} {rc(PY, 10)}", C_PVC, ARROW_SW)
link([(ch_pvc_pod, rc(PY, 10)), (ch_pvc_pvc, rc(PY, 10)), (ch_pvc_pvc, rc(PVY, 1)), (RL + HL_INSET - 2, rc(PVY, 1))], C_PVC)
d.t(RL - 14, rc(PVY, 1) - 6, "N", 10, MUTED, MONO, "end")
link([(RR - HL_INSET, rc(POY, 3)), (ch_r, rc(POY, 3)), (ch_r, rc(PVY, 1)), (RR - HL_INSET + 2, rc(PVY, 1))], C_PVC)

d.legend(
    H - 44,
    [
        ("serviceName", INFO),
        ("selector", OK),
        ("Pod 이름", ACC),
        ("PVC 템플릿", WARN),
    ],
)
d.save("16-01.manifest-fields-er.svg")
print("ok", PW, RW, PVY + h_pvc)

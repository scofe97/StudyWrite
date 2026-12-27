# 타입 스펙: type-process — 빌드(01) · 저장(02) · 배포(03) 세 단계에 걸쳐 아티팩트 흐름(중간 레인)을 오염 경로(상단 레인)와 차단 통제(하단 레인)가 맞물려 감싸는 프로세스 도식. focal 은 01 BUILD 의 RUN 악성 명령 주입.
# 사실 출처: 노트 §1(이미지 무결성·공급망 사슬), §2(Dockerfile RUN = 임의 명령 실행·권한 제한), §3(빌드 머신 침해·비특권 빌더·격리), §4(레지스트리 교체·DNS 스푸핑·S3·VPC·Cosign·Notation·in-toto 서명 부착), §5(가변 태그·URL 오타 배포 YAML·digest·어드미션 레지스트리·서명·PSA 정책 검증)
# Layout conventions: W=920, H=628, 라벨 열 w=120, 3단계 슬롯 x=136·404·672(node w=204 h=72, 간격 64), 3레인 y_top=148·284·420(lane h=136), 모든 좌표 4의 배수, 수직 라벨은 레인 경계선에서 14px+ 분리.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 628


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """dd.py 공용 파일을 수정하지 않고 lead·범례 한글만 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


d = D12(
    W, H, "PROCESS · 06-02 §1 SUPPLY CHAIN",
    "빌드·저장·배포 세 단계마다 오염 경로와 차단 통제가 맞물립니다",
    "아티팩트(sha256:9f8a)가 빌드 머신에서 push로 레지스트리를 거쳐 pull로 클러스터에 닿는다. "
    "상단 레인은 단계별 오염 경로(RUN 주입, 이미지 교체·DNS 스푸핑, 태그 재지정·URL 오타 YAML), "
    "하단 레인은 짝지은 통제(RUN 리뷰·비특권 빌더 격리, 사설 VPC·서명 부착, digest·어드미션 레지스트리·서명·PSA 검증)를 보인다.",
    lead="아티팩트가 단계를 건널 때 오염이 들어오는 지점(상단)과 차단·검증 통제(하단)를 짝지었습니다.",
)

LABEL_W = 120
COL_X = [136, 404, 672]
NODE_W, NODE_H = 204, 72
COL_CX = [x + NODE_W // 2 for x in COL_X]  # 238, 506, 774
LANE_Y = [148, 284, 420]
LANE_H = 136
# 각 노드 y: Lane 0은 위쪽(160..232, 하단 52px 여유), Lane 1은 중앙(316..388), Lane 2는 아래쪽(464..536, 상단 44px 여유)
NODE_Y = [160, 316, 464]

STEPS = [
    ("01", "BUILD", True),
    ("02", "STORE", False),
    ("03", "DEPLOY", False),
]
LANES = [
    ("오염 경로", "THREAT", BAD),
    ("아티팩트 흐름", "ARTIFACT", INFO),
    ("차단 통제", "DEFENSE", OK),
]

# 1) 배경 레인 밴드·구분선·단계 헤더 (z-order)
for k, (lname, lcode, lcol) in enumerate(LANES):
    ly = LANE_Y[k]
    if k % 2 == 0:
        d.o.append(f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{LANE_H}" fill="#F5F5F308"/>')
    d.line(12, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + LANE_H // 2 - 4, lname, 13, lcol, KR, "middle", 600)
    d.t(LABEL_W // 2, ly + LANE_H // 2 + 16, lcode, 12, SOFT, MONO, "middle")
d.line(12, LANE_Y[-1] + LANE_H, W - 16, LANE_Y[-1] + LANE_H, RULE, 0.8)
d.line(LABEL_W, LANE_Y[0], LABEL_W, LANE_Y[-1] + LANE_H, RULE, 1.0)

for j, (snum, slab, sfocal) in enumerate(STEPS):
    cx = COL_CX[j]
    sc = ACC if sfocal else MUTED
    sfill = f"{ACC}26" if sfocal else "#F5F5F314"
    d.o.append(f'<rect x="{cx - 48}" y="100" width="96" height="28" rx="14" fill="{sfill}" stroke="{sc}" stroke-width="1.0"/>')
    d.t(cx, 118, f"{snum} {slab}", 12, ACC if sfocal else INK, MONO, "middle", 600)

# 2) 커넥터 먼저 그리기
# 중간 레인 수평 흐름 (1 push, 2 pull — 간격 64px)
mid_cy = NODE_Y[1] + NODE_H // 2  # 352
for j, lab in enumerate(("1 push", "2 pull")):
    x1 = COL_X[j] + NODE_W + 2
    x2 = COL_X[j + 1] - 4
    d.arrow([(x1, mid_cy), (x2, mid_cy)], INFO, "info", 1.5)
    d.t((x1 + x2) / 2, mid_cy - 10, lab, 12, INFO, MONO, "middle", 600)

# 상단 오염 → 중간 아티팩트 (하향 점선 화살표, 라벨 y=260으로 경계선 y=284 위쪽에 배치)
for j, (lab, focal) in enumerate([("3 오염", True), ("4 변조", False), ("5 우회", False)]):
    cx = COL_CX[j]
    y1 = NODE_Y[0] + NODE_H + 2   # 234
    y2 = NODE_Y[1] - 4            # 312 (길이 78px)
    ac, am = (ACC, "acc") if focal else (BAD, "bad")
    d.arrow([(cx, y1), (cx, y2)], ac, am, 1.4, "5 4")
    d.t(cx + 12, 260, lab, 12, ac, KR, "start", 600)

# 하단 차단 → 중간 아티팩트 (상향 실선 화살표, 라벨 y=448으로 경계선 y=420 아래쪽에 배치)
for j, lab in enumerate(("6 차단", "7 서명", "8 검증")):
    cx = COL_CX[j]
    y1 = NODE_Y[2] - 2            # 462
    y2 = NODE_Y[1] + NODE_H + 4   # 392 (길이 70px)
    d.arrow([(cx, y1), (cx, y2)], OK, "ok", 1.4)
    d.t(cx + 12, 448, lab, 12, OK, KR, "start", 600)


def cell(lane_idx, step_idx, title, sub, c, focal=False):
    x = COL_X[step_idx]
    y = NODE_Y[lane_idx]
    fit(title, 14, NODE_W - 12)
    fit(sub, 12, NODE_W - 12)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    else:
        d.tone(x, y, NODE_W, NODE_H, c, 6, "14", 1.1)
        tcol = c if c != INFO else INK
    d.t(x + NODE_W / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
    d.t(x + NODE_W / 2, y + 52, sub, 12, MUTED, kr(sub), "middle")


# 3) 노드 그리기
# Lane 0: 오염 경로
cell(0, 0, "RUN 악성 명령 주입", "빌드 머신 침해 · 백도어", ACC, focal=True)
cell(0, 1, "이미지 교체 · 변조", "DNS 스푸핑 · S3 노출", BAD)
cell(0, 2, ":v1.2 재태그 변조", "URL 한 글자 오타 YAML", BAD)

# Lane 1: 아티팩트 흐름 (실제 값이 단계마다 이동)
cell(1, 0, "빌드 머신", "Dockerfile → sha256:9f8a", INFO)
cell(1, 1, "레지스트리", "이미지 manifest · blob", INFO)
cell(1, 2, "클러스터", "배포 YAML → 컨테이너 실행", INFO)

# Lane 2: 차단 통제 (저장 단계 서명 부착과 배포 입구 검증 분리)
cell(2, 0, "RUN 리뷰 · 빌드 격리", "비특권 빌더 · VPC 분리", OK)
cell(2, 1, "사설 VPC · 서명 부착", "Cosign·Notation·in-toto", OK)
cell(2, 2, "digest · 어드미션 검증", "레지스트리·서명·PSA 정책", OK)

d.legend(580, [("아티팩트 흐름", INFO), ("오염 경로", BAD), ("가장 날카로운 경고 (RUN)", ACC), ("차단 · 검증 통제", OK)])
d.save(str(ASSETS / "06-02.supply-chain.svg"))
print("ok 06-02 supply-chain")

# 타입 스펙: type-data-flow — 운영자 · Git/오퍼레이터 · 클러스터 세 역할 레인을 가로질러 배포 YAML이 커밋(01) → 동기화·워크로드 적용(02) → 컨트롤러 Pod 생성·어드미션 검증(03, focal) → 실행/거부(04)로 흐른다. 운영자의 직접 적용 차단은 03 ADMIT 열 밖(02 열 상단)에 두고 RBAC 쓰기 권한 회수 수단을 표기한다.
# 사실 출처: 노트 §5(다이제스트 참조·어드미션 5대 검사·PSA restricted·VAP·정책 엔진·워크로드 적용 후 컨트롤러 Pod 생성·GitOps 오퍼레이터·RBAC 쓰기 권한 회수·응답 코드 가변성)
# Layout conventions: W=920, H=652, 역할 열 w=112, 3레인 y=148·244·360, 단계 헤더 y=100, 모든 좌표 4의 배수, 화살표 길이 50~90px 균형과 경계선 12px+ 분리로 lint advice 0.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 652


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
    W, H, "DATA FLOW · 06-02 §5 ADMISSION & GITOPS",
    "RBAC으로 직접 접근을 끊고 어드미션이 Pod 생성 직전에 검증합니다",
    "운영자는 RBAC 쓰기 권한 회수로 클러스터 직접 적용이 차단되며 Git 저장소에만 배포 YAML을 커밋한다. "
    "GitOps 오퍼레이터가 Deployment 등 워크로드를 적용하면 워크로드 컨트롤러가 Pod 생성을 요청한다. "
    "어드미션 컨트롤러의 다섯 검사(스캔·허용 레지스트리·서명·승인·@sha256·비root PSA restricted)를 통과하면 실행되고, 위반 시 PSA·VAP·웹훅 설정에 따라 거부된다.",
    lead="시작: 운영자가 이미지 다이제스트를 갱신한 배포 YAML을 Git에 커밋합니다.",
)

LABEL_W = 112
LANES = [
    ("운영자", "OPERATOR", 148, 96, MUTED),
    ("Git·오퍼레이터", "GITOPS", 244, 116, INFO),
    ("클러스터", "CLUSTER", 360, 228, ACC),
]

STEP_HDRS = [
    (188, "01 COMMIT", False),
    (384, "02 SYNC", False),
    (598, "03 ADMIT", True),
    (830, "04 RUN / DENY", False),
]

# 1) 레인 배경·구분선·단계 헤더
for k, (lname, lcode, ly, lh, lcol) in enumerate(LANES):
    if k % 2 == 0:
        d.o.append(f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{lh}" fill="#F5F5F308"/>')
    d.line(12, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + lh // 2 - 4, lname, 12, lcol, KR, "middle", 600)
    d.t(LABEL_W // 2, ly + lh // 2 + 16, lcode, 12, SOFT, MONO, "middle")
d.line(12, 588, W - 16, 588, RULE, 0.8)
d.line(LABEL_W, 148, LABEL_W, 588, RULE, 1.0)

for cx, slab, sfocal in STEP_HDRS:
    sc = ACC if sfocal else MUTED
    sfill = f"{ACC}26" if sfocal else "#F5F5F314"
    bw = 116 if "RUN" in slab else 96
    d.o.append(f'<rect x="{cx - bw // 2}" y="100" width="{bw}" height="28" rx="14" fill="{sfill}" stroke="{sc}" stroke-width="1.0"/>')
    d.t(cx, 118, slab, 12, ACC if sfocal else INK, MONO, "middle", 600)

# 좌표 상수 (모두 4의 배수; BLK는 x=316..472로 03 ADMIT(500..704) 바깥에 배치)
OP_X, OP_Y, OP_W, OP_H = 128, 160, 120, 64         # cx=188, right=248, bot=224
BLK_X, BLK_Y, BLK_W, BLK_H = 316, 160, 156, 64     # cx=394, right=472 (< ADM_X=500)
GIT_X, GIT_Y, GIT_W, GIT_H = 128, 280, 120, 68     # cx=188, right=248, cy=314
GO_X, GO_Y, GO_W, GO_H = 308, 280, 152, 68         # cx=384, right=460, bot=348
WK_X, WK_Y, WK_W, WK_H = 256, 444, 164, 72         # cx=338, right=420, cy=480
ADM_X, ADM_Y, ADM_W, ADM_H = 496, 400, 204, 164    # cx=598, right=700, top=400, bot=564
RUN_X, RUN_Y, RUN_W, RUN_H = 756, 404, 148, 64     # cx=830, cy=436
DEN_X, DEN_Y, DEN_W, DEN_H = 756, 496, 148, 64     # cx=830, cy=528

# 2) 직각 커넥터 먼저 그리기 (z-order; 모든 화살표 50~90px, 경계선 12px+ 분리)
# 직접 적용 차단 (Lane 0 가로 점선, 길이 62px)
d.arrow([(OP_X + OP_W + 2, 192), (BLK_X - 4, 192)], BAD, "bad", 1.5, "6 5")
d.t((OP_X + OP_W + BLK_X) / 2, 180, "직접 접근", 12, BAD, KR, "middle", 600)

# 1 커밋: 운영자 하단 → Git 저장소 상단 (길이 50px, 라벨 y=262로 경계선 y=244 아래 배치)
d.arrow([(188, OP_Y + OP_H + 2), (188, GIT_Y - 4)], INFO, "info", 1.5)
d.t(198, 264, "1 커밋", 12, INFO, KR, "start", 600)

# 2 동기화: Git 저장소 우측 → GitOps 오퍼레이터 좌측 (길이 54px)
d.arrow([(GIT_X + GIT_W + 2, 314), (GO_X - 4, 314)], INFO, "info", 1.5)
d.t((GIT_X + GIT_W + GO_X) / 2, 302, "2 동기화", 12, INFO, KR, "middle", 600)

# 3 워크로드 적용: GitOps 오퍼레이터 하단(x=364) → 워크로드 컨트롤러 상단(y=444) (길이 90px)
d.arrow([(364, GO_Y + GO_H + 2), (364, WK_Y - 4)], INFO, "info", 1.5)
d.t(376, 400, "3 워크로드 적용", 12, INFO, KR, "start", 600)

# 4 Pod 생성: 워크로드 컨트롤러 우측 → 어드미션 컨트롤러 좌측 (길이 74px)
d.arrow([(WK_X + WK_W + 2, 480), (ADM_X - 4, 480)], ACC, "acc", 1.5)
d.t((WK_X + WK_W + ADM_X) / 2, 468, "4 Pod 생성", 12, ACC, KR, "middle", 600)

# 5a 통과: 어드미션 우측 상단 → 컨테이너 실행 (길이 50px)
d.arrow([(ADM_X + ADM_W + 2, 436), (RUN_X - 4, 436)], OK, "ok", 1.5)
d.t((ADM_X + ADM_W + RUN_X) / 2, 424, "5a 통과", 12, OK, KR, "middle", 600)

# 5b 거부: 어드미션 우측 하단 → 요청 거부 (길이 50px)
d.arrow([(ADM_X + ADM_W + 2, 528), (DEN_X - 4, 528)], BAD, "bad", 1.5)
d.t((ADM_X + ADM_W + DEN_X) / 2, 516, "5b 거부", 12, BAD, KR, "middle", 600)


def node(x, y, w, h, title, sub, c=None):
    fit(title, 14, w - 12)
    fit(sub, 12, w - 12)
    if c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c if c != INFO else INK
    else:
        d.box(x, y, w, h, "#161B22", RULE, 1.0)
        tcol = INK
    d.t(x + w / 2, y + 26, title, 14, tcol, kr(title), "middle", 600)
    d.t(x + w / 2, y + 48, sub, 12, MUTED, kr(sub), "middle")


# 3) 노드 그리기
node(OP_X, OP_Y, OP_W, OP_H, "운영자", "Git 접근만 허용")
node(BLK_X, BLK_Y, BLK_W, BLK_H, "직접 적용 차단", "RBAC 쓰기 권한 회수", BAD)
node(GIT_X, GIT_Y, GIT_W, GIT_H, "Git 저장소", "배포 YAML·감사", INFO)
node(GO_X, GO_Y, GO_W, GO_H, "GitOps 오퍼레이터", "Deployment 적용", INFO)
node(WK_X, WK_Y, WK_W, WK_H, "워크로드 컨트롤러", "ReplicaSet → Pod 생성", INFO)

# Focal: 어드미션 컨트롤러 (5대 검사)
d.o.append(
    f'<rect x="{ADM_X}" y="{ADM_Y}" width="{ADM_W}" height="{ADM_H}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(ADM_X + ADM_W / 2, ADM_Y + 26, "어드미션 컨트롤러", 14, ACC, KR, "middle", 600)
d.line(ADM_X + 14, ADM_Y + 38, ADM_X + ADM_W - 14, ADM_Y + 38, ACC, 0.8)
CHECKS = [
    "취약점·정책 스캔 완료",
    "허용 레지스트리 출처",
    "이미지 서명 검증",
    "배포 승인 · @sha256 고정",
    "비root (PSA restricted)",
]
for i, chk in enumerate(CHECKS):
    fit(chk, 12, ADM_W - 24)
    d.t(ADM_X + 14, ADM_Y + 62 + i * 22, chk, 12, INK, kr(chk), "start")

node(RUN_X, RUN_Y, RUN_W, RUN_H, "컨테이너 실행", "@sha256 검증됨", OK)
node(DEN_X, DEN_Y, DEN_W, DEN_H, "요청 거부", "PSA·VAP·웹훅 차단", BAD)

d.legend(604, [("GitOps·워크로드 흐름", INFO), ("어드미션 집행 (핵심)", ACC), ("검증 통과 · 실행", OK), ("RBAC 차단 · 거부", BAD)])
d.save(str(ASSETS / "06-02.admission-gitops.svg"))
print("ok 06-02 admission-gitops")

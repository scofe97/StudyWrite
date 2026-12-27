# 타입 스펙: type-steps — 06-02 전체 지도. 1~5절(무결성→Dockerfile→빌드 머신→레지스트리·서명→배포·GitOps·어드미션)을 왼쪽 연속 단계 레일(01~05)과 독립 행으로 배치한다. focal 은 02 단계(Dockerfile RUN = 임의 명령 실행 경고).
# 사실 출처: 노트 §1(이미지 무결성·공급망 약한 고리), §2(Dockerfile 9모범사례·멀티스테이지·비root·RUN 경고), §3(빌드 머신 침해·VPC·비특권 빌더), §4(사설 레지스트리·S3·pull 인증·Cosign·Notation·in-toto·SLSA), §5(digest 고정·GitOps·어드미션·PSA·VAP·정책 엔진)
# Layout conventions: W=920, 왼쪽 연속 단계 레일 x=20 w=48(메달리온 cx=44 r=16), 독립 행 5개 y0=100 h=72 stride=88, 3열 카드 x=96·376·656 w=232(간격 48), 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 600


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
    W, H, "STEPS · 06-02 OVERVIEW",
    "빌드부터 배포까지 다섯 단계로 이미지 무결성을 지킵니다",
    "06-02 절 순서 지도. 01단계는 §1 이미지 무결성과 공급망 약한 고리, 02단계(핵심)는 §2 Dockerfile 보안과 RUN 통제, "
    "03단계는 §3 빌드 머신 격리와 비특권 빌더, 04단계는 §4 사설 레지스트리·pull 인증·Cosign·Notation·in-toto·SLSA, "
    "05단계는 §5 배포 YAML @sha256 고정 → GitOps 동기화 → 어드미션(PSA·VAP·정책 엔진) 입구 검증이다.",
    lead="1~5절 순서 지도: 각 절의 위협·통제·결과를 왼쪽에서 오른쪽으로 읽습니다.",
)

ROWS = [
    ("01", False,
     ("§1 무결성과 공급망", "빌드·저장·배포 경로", None),
     ("오염 시 임의 코드 실행", "코드 리뷰만으론 부족", BAD),
     ("의도한 이미지 실행", "전 구간 무결성 유지", OK),
     ("위협", "목표")),
    ("02", True,
     ("§2 Dockerfile 보안", "RUN = 임의 명령 실행", ACC),
     ("멀티스테이지 · 비root", "scratch · distroless", INFO),
     ("RUN 리뷰 · 비밀 제외", "불변 이미지 생성", OK),
     ("축소", "통제")),
    ("03", False,
     ("§3 빌드 머신", "프로덕션 코드 생성기", None),
     ("데몬 침해 · 백도어 주입", "root 빌드 도구 경계", BAD),
     ("VPC 분리 · 비특권 빌더", "BuildKit · Buildah 검토", OK),
     ("위험", "격리")),
    ("04", False,
     ("§4 저장 · pull 인증", "VPC 사설 · S3 · Secret", INFO),
     ("Cosign · Notation", "OCI 매니페스트 서명", INFO),
     ("in-toto · SLSA", "단계 메타데이터 검증", OK),
     ("서명", "증명")),
    ("05", False,
     ("§5 배포 YAML · Git", "@sha256 digest 고정", INFO),
     ("GitOps 오퍼레이터", "선언형 동기화 · 감사 이력", INFO),
     ("어드미션 입구 검증", "PSA·VAP·정책 엔진(서명)", OK),
     ("동기화", "검증")),
]

Y0 = 100
ROW_H = 72
STRIDE = 88
RAIL_X, RAIL_W = 20, 48
RAIL_CX = RAIL_X + RAIL_W // 2  # 44
COL_X = [96, 376, 656]
COL_W = 232  # 간격 48px, 656 + 232 = 888 <= 920

# 1) 커넥터·연속 레일 먼저 그리기 (z-order)
for i, (num, focal, c1, c2, c3, (a1, a2)) in enumerate(ROWS):
    ry = Y0 + i * STRIDE
    cy = ry + ROW_H // 2
    # 연속 단계 레일 세그먼트 (서로 맞닿아 순서 표현, 겹침 없음)
    seg_y = Y0 + i * STRIDE - (8 if i > 0 else 0)
    seg_h = STRIDE if i < len(ROWS) - 1 else ROW_H + 8
    if i == 0:
        seg_h = ROW_H + 8
    seg_fill = f"{ACC}1F" if focal else ("#F5F5F30D" if i % 2 == 0 else "#F5F5F317")
    d.o.append(f'<rect x="{RAIL_X}" y="{seg_y}" width="{RAIL_W}" height="{seg_h}" fill="{seg_fill}"/>')
    if focal:
        d.line(RAIL_X, seg_y, RAIL_X + RAIL_W, seg_y, ACC, 1.1)
        d.line(RAIL_X, seg_y + seg_h, RAIL_X + RAIL_W, seg_y + seg_h, ACC, 1.1)

    # 행 내부 직각 화살표 (길이 42px)
    d.arrow([(COL_X[0] + COL_W + 2, cy), (COL_X[1] - 4, cy)], SOFT, "soft", 1.3)
    d.t((COL_X[0] + COL_W + COL_X[1]) / 2, cy - 10, a1, 12, MUTED, KR, "middle", 600)
    d.arrow([(COL_X[1] + COL_W + 2, cy), (COL_X[2] - 4, cy)], SOFT, "soft", 1.3)
    d.t((COL_X[1] + COL_W + COL_X[2]) / 2, cy - 10, a2, 12, MUTED, KR, "middle", 600)

    # 행 사이 점선 구분선 (레일 오른쪽만)
    if i < len(ROWS) - 1:
        dy = ry + ROW_H + 8
        d.line(84, dy, W - 20, dy, RULE, 0.8, "4 4")


def card(x, y, w, h, title, sub, c=None, focal=False):
    fit(title, 14, w - 16)
    fit(sub, 13, w - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c
    else:
        d.box(x, y, w, h)
        tcol = INK
    d.t(x + w / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
    d.t(x + w / 2, y + 52, sub, 13, MUTED, kr(sub), "middle")


# 2) 단계 메달리온과 카드 그리기
for i, (num, focal, c1, c2, c3, _) in enumerate(ROWS):
    ry = Y0 + i * STRIDE
    cy = ry + ROW_H // 2
    mc = ACC if focal else MUTED
    mfill = f"{ACC}22" if focal else PAPER
    # 불투명 배경 마스크 원 + 테두리 원
    d.o.append(f'<circle cx="{RAIL_CX}" cy="{cy}" r="16" fill="{PAPER}"/>')
    d.o.append(f'<circle cx="{RAIL_CX}" cy="{cy}" r="16" fill="{mfill}" stroke="{mc}" stroke-width="{1.5 if focal else 1.1}"/>')
    d.t(RAIL_CX, cy + 4, num, 12, ACC if focal else INK, MONO, "middle", 600)

    card(COL_X[0], ry, COL_W, ROW_H, c1[0], c1[1], c1[2], focal=focal)
    card(COL_X[1], ry, COL_W, ROW_H, c2[0], c2[1], c2[2])
    card(COL_X[2], ry, COL_W, ROW_H, c3[0], c3[1], c3[2])

d.legend(552, [("위협 · 약한 고리", BAD), ("핵심 경고 (RUN)", ACC), ("통제 수단 · 규격", INFO), ("검증 · 격리 달성", OK)])
d.save(str(ASSETS / "06-02.chapter-overview.svg"))
print("ok 06-02 chapter-overview")

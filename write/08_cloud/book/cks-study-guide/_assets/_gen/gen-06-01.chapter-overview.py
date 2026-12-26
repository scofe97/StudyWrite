# 06-01 전체 요약 — 베이스 선택·고정(§1) → 멀티 스테이지·RUN 통합(§2) → 정적 분석 게이트(§3) 파이프라인과 실제 값 변화.
# 본문 근거: 이 노트 「이미지 빌드와 검사 흐름」 및 §1~§3 실측 수치(Node 26, Go 517MB→19.8MB, Hadolint exit 1, Kubesec exit 2).
# 타입 스펙: type-data-flow — 입력 파일과 베이스가 3단계를 거쳐 경량 이미지와 정적 분석 판정으로 변환되고, 범위 밖(06-02)을 하단 띠로 분리한다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 에서 모든 한글 라벨을 12px(1.30%) 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 44 + round(w_est)


W, H = 920, 508
assert W % 4 == 0 and H % 4 == 0

d = D12(
    W, H,
    "CKS STUDY GUIDE · 06-01",
    "이미지 경량화와 정적 분석 파이프라인",
    "앱 코드와 Dockerfile, Pod YAML 에서 시작해 1단계 베이스 선택(distroless/nodejs26 등)과 node:26-alpine digest 고정, "
    "2단계 멀티 스테이지 빌드(517MB에서 distroless/static 19.8MB)와 ubuntu:24.04 단일 RUN 정리(246MB에서 147MB), "
    "3단계 Hadolint(info 이상 위반 시 exit 1)와 Kubesec(score 0 이하 시 exit 2) 정적 분석 게이트로 이어지는 파이프라인이며, "
    "하단 띠에 06-02 범위인 CVE 스캔과 이미지 서명을 분리해 보여 준다.",
    "베이스 고정(§1) · 멀티 스테이지(§2) · 정적 분석(§3)으로 배포 전에 크기와 결함을 줄입니다",
)

# 시작 요청 표시
d.t(24, 104, "시작: 앱 코드 · Dockerfile · Pod YAML 준비", 12, INFO, KR, "start", 600)

SY, SH, SW = 120, 236, 264
X1, X2, X3 = 24, 328, 632

# 단계 간 수평 화살표 (길이 36px 동일)
ARROW_Y = SY + SH // 2  # 238
d.arrow([(X1 + SW + 2, ARROW_Y), (X2 - 2, ARROW_Y)], MUTED, "ar", 1.5)
d.arrow([(X2 + SW + 2, ARROW_Y), (X3 - 2, ARROW_Y)], MUTED, "ar", 1.5)

# 1단계: 베이스 선택·고정 (§1)
d.tone(X1, SY, SW, SH, INFO, 6, "12", 1.1)
d.o.append(f'<rect x="{X1 + 12}" y="{SY + 12}" width="64" height="24" rx="9" fill="{INFO}22" stroke="{INFO}" stroke-width="0.9"/>')
d.t(X1 + 44, SY + 28, "1 · §1", 12, INFO, KR, "middle", 700)
d.t(X1 + 88, SY + 29, "베이스 선택·고정", 14, INK, KR, "start", 600)
d.line(X1 + 12, SY + 46, X1 + SW - 12, SY + 46, RULE, 0.8)

s1_rows = [
    (SY + 74, "node:latest", "1.78GB", WARN, MONO, 12),
    (SY + 104, "node:26-alpine", "256MB", INFO, MONO, 12),
    (SY + 134, "distroless/nodejs26", "254MB · 셸 0", OK, KR, 11),
]
for ry, k, v, col, vfam, ksz in s1_rows:
    d.t(X1 + 16, ry, k, ksz, col, MONO, "start", 600 if col == OK else 400)
    d.t(X1 + SW - 16, ry, v, 12, col, vfam, "end", 600 if col == OK else 400)

d.box(X1 + 12, SY + 160, SW - 24, 60, PAPER2, INFO, 0.9, 6)
d.t(X1 + SW // 2, SY + 184, "node:26-alpine digest 고정", 12, MUTED, KR, "middle")
d.t(X1 + SW // 2, SY + 206, "@sha256:c6ad9e9c...", 12, INFO, MONO, "middle", 600)

# 2단계: 멀티 스테이지·RUN 통합 (§2, 단일 focal ACC)
d.tone(X2, SY, SW, SH, ACC, 6, "14", 1.4)
d.o.append(f'<rect x="{X2 + 12}" y="{SY + 12}" width="64" height="24" rx="9" fill="{ACC}22" stroke="{ACC}" stroke-width="0.9"/>')
d.t(X2 + 44, SY + 28, "2 · §2", 12, ACC, KR, "middle", 700)
d.t(X2 + 88, SY + 29, "멀티 스테이지·RUN", 14, ACC, KR, "start", 600)
d.line(X2 + 12, SY + 46, X2 + SW - 12, SY + 46, RULE, 0.8)

# build -> runtime 내부 변환
d.box(X2 + 12, SY + 58, SW - 24, 48, PAPER2, INFO, 1.0, 6)
d.t(X2 + 24, SY + 78, "golang 빌드 단계", 12, INK, KR, "start", 600)
d.t(X2 + SW - 24, SY + 78, "517MB", 12, INFO, MONO, "end", 600)
d.t(X2 + 24, SY + 96, "컴파일러 · 테스트 도구", 12, MUTED, KR, "start")

d.arrow([(X2 + 36, SY + 108), (X2 + 36, SY + 136)], ACC, "acc", 1.5)
d.t(X2 + 52, SY + 126, "COPY --from=build", 12, ACC, MONO, "start", 600)

d.box(X2 + 12, SY + 138, SW - 24, 48, PAPER2, OK, 1.0, 6)
d.t(X2 + 24, SY + 158, "distroless/static 실행", 12, INK, KR, "start", 600)
d.t(X2 + SW - 24, SY + 158, "19.8MB", 12, OK, MONO, "end", 600)
d.t(X2 + 24, SY + 176, "실행 파일 1개만 복사", 12, MUTED, KR, "start")

d.t(X2 + SW // 2, SY + 214, "ubuntu:24.04 단일 RUN: 246→147MB", 12, INK, KR, "middle")

# 3단계: 정적 분석 게이트 (§3)
d.tone(X3, SY, SW, SH, INFO, 6, "12", 1.1)
d.o.append(f'<rect x="{X3 + 12}" y="{SY + 12}" width="64" height="24" rx="9" fill="{INFO}22" stroke="{INFO}" stroke-width="0.9"/>')
d.t(X3 + 44, SY + 28, "3 · §3", 12, INFO, KR, "middle", 700)
d.t(X3 + 88, SY + 29, "정적 분석 게이트", 14, INK, KR, "start", 600)
d.line(X3 + 12, SY + 46, X3 + SW - 12, SY + 46, RULE, 0.8)

# hadolint 서브카드
d.box(X3 + 12, SY + 58, SW - 24, 76, PAPER2, RULE, 0.9, 6)
d.t(X3 + 24, SY + 80, "Dockerfile → hadolint", 12, INK, MONO, "start", 600)
d.t(X3 + 24, SY + 102, "통과: info 이상 0건 · exit 0", 12, OK, KR, "start")
d.t(X3 + 24, SY + 122, "차단: 태그 누락(DL3006) · exit 1", 12, BAD, KR, "start")

# kubesec 서브카드
d.box(X3 + 12, SY + 144, SW - 24, 76, PAPER2, RULE, 0.9, 6)
d.t(X3 + 24, SY + 166, "Pod YAML → kubesec", 12, INK, MONO, "start", 600)
d.t(X3 + 24, SY + 188, "통과: score > 0 · exit 0", 12, OK, KR, "start")
d.t(X3 + 24, SY + 208, "차단: score ≤ 0 · exit 2", 12, BAD, KR, "start")

# 하단 범위 밖 경계 띠 (06-02 연계)
BY = 376
d.o.append(
    f'<rect x="24" y="{BY}" width="872" height="64" rx="8" '
    f'fill="{WARN}0A" stroke="{WARN}" stroke-width="0.9" stroke-dasharray="5 4"/>'
)
d.t(40, BY + 24, "이 편의 범위 밖 · 06-02 연계", 12, WARN, KR, "start", 600)
d.t(40, BY + 48, "패키지 CVE(Trivy) · 이미지 서명 · 허용 레지스트리 → 06-02", 12, INK, KR, "start")

LEG_Y = 460
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("핵심 경량화(§2)", ACC),
    ("단계·입력", INFO),
    ("축소·통과", OK),
    ("위험·범위 밖", WARN),
    ("CI 차단", BAD),
])

d.save("06-01.chapter-overview.svg")

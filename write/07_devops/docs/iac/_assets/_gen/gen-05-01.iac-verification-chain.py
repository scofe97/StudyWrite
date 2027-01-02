#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-process
"""05-01 §3 — 정적·Plan에서 로컬 기동·클라우드 적용·ArgoCD 수렴 폴링까지 4단 IaC 검증 사슬.

시맨틱 패턴: Stage framework with semantic slots (검증 대상 · 통과 신호 · 놓치는 실패).
선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 05-01 §3 「인프라 적용과 워크로드 수렴 검증」.
출처 근거: flex 기술블로그 backend28 (2026-07-06) · Argo CD Resource Health / argocd app wait 공식 문서.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO, esc


class D12(D):
    """한글 12px+ 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 12, MUTED, KR, "start")
            tw = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 34 + tw


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


# ── 1. Parametric Inputs & Layout Formulas (type-process, 모든 좌표 4의 배수) ──
W = 920
LABEL_X, LABEL_W = 16, 88   # x=16..104
X0 = 128                    # gutter 104..128 = 24px (화살표 균일 24px)
SLOT = 196
CARD_W = 172                # gap between cards = 196 - 172 = 24px
N_STAGES = 4
N_SLOTS = 3

HEAD_Y, HEAD_H = 96, 48     # y=96..144
LANE_Y0, LANE_H = 164, 108  # y=164..488
CELL_H = 84                 # top/bottom pad 12px inside lane
LEG_Y = 508                 # 488 + 20
H = 552                     # LEG_Y + 44 -> 아래 여백 20px >= 16px

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16
assert X0 + (N_STAGES - 1) * SLOT + CARD_W == 888


def col_x(j):
    return X0 + j * SLOT


def col_cx(j):
    return col_x(j) + CARD_W // 2


def lane_top(k):
    return LANE_Y0 + k * LANE_H


def cell_y(k):
    return lane_top(k) + (LANE_H - CELL_H) // 2


d = D12(
    W,
    H,
    "PROCESS · 05-01 · 4-STAGE IAC VERIFICATION CHAIN",
    "정적 계획에서 워크로드 수렴까지 4단계 IaC 검증 사슬",
    "1단계 타입·스키마 및 preview/plan, 2단계 로컬 kind·vcluster Adapter 기동, 3단계 클라우드 apply/up, "
    "4단계 ArgoCD 전 앱 Synced·Healthy 수렴 폴링까지 각 단계의 검증 대상, 통과 신호, 놓치는 실패를 슬롯별로 대조한다.",
    lead="각 단계가 앞 단계의 사각지대를 메우며 4단계 ArgoCD 수렴 폴링까지 통과해야 환경이 준비됩니다",
)

# ── 2. 슬롯 레인 배경 · 구분선 · 좌측 슬롯 라벨 ───────────────────────────────
SLOTS = [
    ("검증 대상", "TARGET", INFO),
    ("통과 신호", "SIGNAL", OK),
    ("놓치는 실패", "GAP", BAD),
]

for k, (kr_name, en_key, col) in enumerate(SLOTS):
    yt = lane_top(k)
    if k % 2 == 0:
        d.o.append(
            f'<rect x="{X0 - 12}" y="{yt}" width="{W - (X0 - 12) - 16}" height="{LANE_H}" fill="{INK}05"/>'
        )
    d.line(LABEL_X, yt, W - 16, yt, RULE, 0.8)
    d.box(LABEL_X, yt + 12, LABEL_W, CELL_H, PAPER2, BAD if k == 2 else RULE, 1.0 if k == 2 else 0.9, 6)
    d.t(LABEL_X + LABEL_W // 2, yt + 46, kr_name, 13, BAD if k == 2 else INK, KR, "middle", 600)
    d.t(LABEL_X + LABEL_W // 2, yt + 68, en_key, 11, BAD if k == 2 else MUTED, MONO, "middle", 500)

d.line(LABEL_X, lane_top(N_SLOTS), W - 16, lane_top(N_SLOTS), RULE, 0.8)
d.line(116, LANE_Y0, 116, lane_top(N_SLOTS), RULE, 1.0)

# ── 3. 시작 트리거 + 단계 간 직각 화살표 (노드보다 먼저 그려 z-order 보장) ───
head_mid = HEAD_Y + HEAD_H // 2  # 120

# 시작 -> 1, 1 -> 2, 2 -> 3, 3 -> 4 (4개 화살표 모두 24px 균일)
d.arrow([(LABEL_X + LABEL_W, head_mid), (col_x(0), head_mid)], INFO, "info", 1.5)
d.arrow([(col_x(0) + CARD_W, head_mid), (col_x(1), head_mid)], OK, "ok", 1.5)
d.arrow([(col_x(1) + CARD_W, head_mid), (col_x(2), head_mid)], INFO, "info", 1.5)
d.arrow([(col_x(2) + CARD_W, head_mid), (col_x(3), head_mid)], ACC, "acc", 1.7)

# 시작 트리거 카드
d.tone(LABEL_X, HEAD_Y, LABEL_W, HEAD_H, INFO, 6, "14", 1.1)
d.t(LABEL_X + LABEL_W // 2, HEAD_Y + 21, "시작: PR", 12, INFO, KR, "middle", 600)
d.t(LABEL_X + LABEL_W // 2, HEAD_Y + 39, "코드 커밋", 12, MUTED, KR, "middle", 400)

# ── 4. 4단계 헤더 카드 (4단계 수렴 폴링이 유일한 Focal 단계) ──────────────────
STAGES = [
    ("1 · 정적·Plan", "컴파일 · preview", INFO, False),
    ("2 · 로컬 기동", "kind · vcluster", OK, False),
    ("3 · 클라우드 적용", "pulumi up · apply", INFO, False),
    ("4 · 수렴 폴링", "ArgoCD wait", ACC, True),
]

for j, (stitle, ssub, scol, is_focal) in enumerate(STAGES):
    x = col_x(j)
    cx = col_cx(j)
    d.o.append(f'<rect x="{x}" y="{HEAD_Y}" width="{CARD_W}" height="{HEAD_H}" rx="6" fill="{PAPER}"/>')
    if is_focal:
        d.tone(x, HEAD_Y, CARD_W, HEAD_H, ACC, 6, "1E", 1.6)
        tc, sc = ACC, INK
    else:
        d.tone(x, HEAD_Y, CARD_W, HEAD_H, scol, 6, "14", 1.2)
        tc, sc = scol if scol == OK else INK, MUTED
    d.t(cx, HEAD_Y + 21, stitle, 13, tc, KR, "middle", 600)
    sub_kr = is_kr(ssub)
    d.t(cx, HEAD_Y + 39, ssub, 12 if sub_kr else 11, sc, KR if sub_kr else MONO, "middle", 500 if is_focal else 400)

# ── 5. 4단계 × 3슬롯 셀 데이터 (유일한 Focal 셀: 4단계 통과 신호) ─────────────
GRID = [
    # Row 0: 검증 대상
    [
        ("타입 · 스키마", "상태 그래프 차분", INFO, False),
        ("클러스터 · 매니페스트", "컴포넌트 실제 기동", OK, False),
        ("VPC · EKS · IAM", "클라우드 API 생성", INFO, False),
        ("전체 Application", "선언 vs 클러스터", INFO, False),
    ],
    # Row 1: 통과 신호 (4단계 통과 신호가 유일한 Focal 노드)
    [
        ("빌드 · 단위 테스트", "plan · preview 0오류", INFO, False),
        ("로컬 K8s Ready", "의존성 해소 확인", OK, False),
        ("API 성공 · State 저장", "인프라 리소스 완료", INFO, False),
        ("전 앱 Synced", "전 앱 Healthy", ACC, True),
    ],
    # Row 2: 놓치는 실패 (잔여 사각지대 — BAD)
    [
        ("실제 기동 · 의존성", "런타임 연결 오류", BAD, False),
        ("클라우드 IAM · 쿼터", "실제 VPC · LB 제약", BAD, False),
        ("앱 미기동 · OOM", "시크릿 · Ingress 누락", BAD, False),
        ("비즈니스 경로 결함", "E2E · 부하 회귀", BAD, False),
    ],
]

for k in range(N_SLOTS):
    y = cell_y(k)
    for j in range(N_STAGES):
        line1, line2, col, is_focal = GRID[k][j]
        x = col_x(j)
        cx = col_cx(j)
        d.o.append(f'<rect x="{x}" y="{y}" width="{CARD_W}" height="{CELL_H}" rx="6" fill="{PAPER}"/>')
        if is_focal:
            d.tone(x, y, CARD_W, CELL_H, ACC, 6, "1E", 1.6)
            c1, c2 = ACC, INK
        elif k == 2:
            d.tone(x, y, CARD_W, CELL_H, BAD, 6, "10", 1.1)
            c1, c2 = BAD, MUTED
        else:
            d.box(x, y, CARD_W, CELL_H, PAPER2, col, 1.0, 6)
            c1, c2 = INK, MUTED
        f1 = KR if is_kr(line1) else MONO
        f2 = KR if is_kr(line2) else MONO
        s1 = 13 if f1 == KR else 12
        s2 = 12 if f2 == KR else 11
        d.t(cx, y + 32, line1, s1, c1, f1, "middle", 700 if is_focal else 600)
        d.t(cx, y + 58, line2, s2, c2, f2, "middle", 600 if is_focal else 400)

# ── 6. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("정적·클라우드 적용", INFO),
        ("로컬 Adapter 기동", OK),
        ("수렴 폴링(Focal)", ACC),
        ("단계별 사각지대", BAD),
    ],
)

out = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "05-01.iac-verification-chain.svg")
d.save(str(out))
print(f"wrote {pathlib.Path(out).name} {W}x{H}")

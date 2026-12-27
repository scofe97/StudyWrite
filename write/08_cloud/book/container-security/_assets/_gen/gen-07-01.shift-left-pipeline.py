# 타입 스펙: type-data-flow — 컨테이너 이미지가 1 개발자 데스크톱 → 2 빌드 직후(focal) → 3 레지스트리 → 4 어드미션 컨트롤 네 지점을 지나며 차단·경보가 발생하고, 5 재빌드 순환으로 왼쪽에 복귀하는 데이터 흐름.
# 사실 출처: 노트 §5(Shift Left · 개발자 재빌드 vs 운영 긴급 재빌드·롤아웃 · 네 지점 표 · 빌드 직후 HIGH·CRITICAL 발견 시 실패 · 레지스트리 일간 정기 재스캔 · 서명된 스캔 증명 어드미션 검증), §7(패치 = 이미지 재빌드).
# Layout conventions: W=920, 카드 폭 192 · 칸 사이 32(x=28·252·476·700), 카드 h=148 · 결과 상자 h=52. 모든 좌표 4의 배수.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, ACC, OK, WARN, BAD, INFO, KR, MONO, RULE

W, H = 920, 552
X = [28, 252, 476, 700]
CW = 192


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """공용 dd.py 를 수정하지 않고 lead·범례 한글을 12px(폭 920의 1.3%)로 맞춘다."""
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
            x += 34 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "DATA FLOW · 07-01 §5",
    "스캔은 빌드 직후 게이트부터 걸고, 발견한 취약점은 개발자가 재빌드해 고칩니다",
    "이미지가 1 개발자 데스크톱, 2 빌드 직후(핵심 게이트), 3 레지스트리, 4 어드미션 컨트롤 네 지점을 지나며 스캔된다. "
    "빌드 직후는 HIGH·CRITICAL 발견 시 빌드를 실패시키고, 어드미션 컨트롤은 서명된 스캔 증명이 없으면 배포를 거부한다. "
    "취약점이 나오면 5 재빌드 순환으로 베이스 이미지나 의존성을 올려 왼쪽으로 복귀한다.",
    lead="시작: 로컬 이미지 빌드 → 네 지점을 지날수록 수정 비용이 커집니다. 취약점은 5 재빌드로 되돌립니다.",
)

# 상단 Shift-Left 비용 방향 바
d.box(28, 96, 864, 36, PAPER2, RULE, 0.9, 6)
d.t(44, 119, "왼쪽 (개발) · 저비용 · 개발자 재빌드", 13, OK, KR, "start", 600)
d.t(460, 119, "수정 비용 증가  >>>", 12, MUTED, KR, "middle")
d.t(876, 119, "오른쪽 (운영) · 고비용 · 긴급 재빌드·롤아웃", 13, MUTED, KR, "end", 600)

CY, CH = 152, 148
STAGES = [
    ("1 개발자 데스크톱", "로컬 이미지 스캔", "푸시 전 취약 의존성", "개발자가 즉시 수정", False),
    ("2 빌드 직후", "CI 자동 스캔 게이트", "HIGH·CRITICAL 발견 시", "빌드 실패로 차단", True),
    ("3 레지스트리", "저장 이미지 재스캔", "재빌드 없는 이미지의", "신규 CVE (일간 정기)", False),
    ("4 어드미션 컨트롤", "클러스터 입구 검사", "서명된 스캔 증명 검증", "미검증 배포 차단", False),
]

for j, (name, act, r1, r2, focal) in enumerate(STAGES):
    x = X[j]
    fit(name, 14, CW - 24)
    fit(act, 12, CW - 24)
    fit(r1, 12, CW - 24)
    fit(r2, 12, CW - 24)
    if focal:
        d.tone(x, CY, CW, CH, ACC, 6, "1F", 1.5)
    else:
        d.box(x, CY, CW, CH, PAPER2, RULE, 1.0)
    d.t(x + 14, CY + 30, name, 14, ACC if focal else INK, KR, "start", 600)
    d.t(x + 14, CY + 54, act, 12, MUTED, kr(act), "start")
    d.line(x + 14, CY + 72, x + CW - 14, CY + 72, RULE, 0.8)
    d.t(x + 14, CY + 98, r1, 12, MUTED, kr(r1), "start")
    d.t(x + 14, CY + 122, r2, 12, ACC if focal else INK, kr(r2), "start", 600)
    if j < 3:
        d.arrow([(x + CW + 2, CY + 74), (X[j + 1] - 4, CY + 74)], SOFT, "soft", 1.4)

# 지점별 결과 (수직 화살표 모두 30px)
OY, OH = 336, 52
OUTS = [
    ("소스 · 이미지 푸시", "정상 통과", INFO),
    ("빌드 실패", "배포 자체 차단", BAD),
    ("신규 CVE 경보", "정기 재스캔 감지", WARN),
    ("배포 거부", "CI 우회 차단", BAD),
]
MK = {INFO: "info", BAD: "bad", WARN: "warn"}
for j, (t1, t2, c) in enumerate(OUTS):
    x = X[j]
    fit(t1, 13, CW - 20)
    fit(t2, 12, CW - 20)
    d.tone(x, OY, CW, OH, c, 6, "14", 1.2)
    d.arrow([(x + CW / 2, CY + CH + 2), (x + CW / 2, OY - 4)], c, MK[c], 1.4)
    d.t(x + CW / 2, OY + 22, t1, 13, c, kr(t1), "middle", 600)
    d.t(x + CW / 2, OY + 42, t2, 12, MUTED, kr(t2), "middle")

# 재빌드 순환 띠 (2~4 지점에서 수직 30px 화살표로 합류 후 좌측 4점 직각 복귀)
BY, BH = 424, 48
d.tone(28, BY, 864, BH, OK, 6, "12", 1.2)
fb_txt = "5 패치 = 이미지 재빌드 · 베이스 태그와 의존성 상향 후 왼쪽으로 복귀"
fit(fb_txt, 14, 832)
d.t(460, BY + 30, fb_txt, 14, OK, KR, "middle", 600)

for j in (1, 2, 3):
    d.arrow([(X[j] + CW / 2, OY + OH + 2), (X[j] + CW / 2, BY - 4)], MUTED, "ar", 1.3)

d.arrow([(28, BY + 24), (12, BY + 24), (12, CY + 74), (24, CY + 74)], OK, "ok", 1.5)

d.legend(496, [("정상 푸시", INFO), ("자동 차단", BAD), ("정기 재스캔", WARN), ("재빌드 순환", OK), ("빌드 게이트 (핵심)", ACC)])
d.save(str(ASSETS / "07-01.shift-left-pipeline.svg"))
print("ok 07-01 shift-left-pipeline")

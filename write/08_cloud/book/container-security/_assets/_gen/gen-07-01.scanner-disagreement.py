# 타입 스펙: type-process — 스캐너 한 번의 실행을 1 패키지 식별 · 2 피드 대조 · 3 결과 보고 세 단계로 나누고, 단계마다 결과가 갈리는 다섯 구조적 원인을 실선 카드 5장으로 배치한다. 5대 원인 바깥의 추가 요인(도구·피드 결함)은 별도 점선 띠로 분리하고, focal 은 유일한 정답 집합이 없다는 결론 띠다.
# 사실 출처: 노트 §4(다섯 원인 표 · 문서(-doc) 하위 패키지 · Debian shadow passwd/uidmap · NVD 백포트 · Red Hat OVAL v2 수정분 vs -including-unpatched · 오래된 피드/NVD 선별 보강 · won't fix 정책/VEX · 추가 요인 스캐너 파서/권고 결함 · 유일한 정답 집합 없음).
# Layout conventions: W=920, 열 폭 272 · 칸 사이 28(x=24·324·624), 머리 h=44, 카드 h=108 · stride 120, 추가 요인 점선 띠 y=408, focal 결론 띠 y=476. 모든 좌표 4의 배수.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, ACC, WARN, BAD, INFO, KR, MONO, RULE

W, H = 920, 600
COLX = [24, 324, 624]
CW = 272
HY = 104
CY0, CH, STRIDE = 168, 108, 120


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
            x += 44 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "PROCESS · 07-01 §4",
    "같은 이미지가 스캐너마다 다르게 나오는 다섯 원인은 세 단계에 흩어져 있습니다",
    "동일 컨테이너 이미지를 입력받아 1 패키지 식별, 2 피드 대조, 3 결과 보고 세 단계를 거칠 때 "
    "하위 패키지·패키지 이름은 식별 단계에서, 정보 출처·피드 신선도는 대조 단계에서, "
    "수정 포기 정책은 보고 단계에서 오탐·미탐·정책 차이를 만든다. "
    "별도 추가 요인으로 스캐너 파서 버그와 업스트림 권고 오류가 겹칠 수 있다.",
    lead="시작: 동일 컨테이너 이미지 입력 → 세 단계의 다섯 구조적 원인과 별도 추가 요인이 결과를 가릅니다.",
)

HEADS = ["1 패키지 식별", "2 피드 대조", "3 결과 보고"]
for j, name in enumerate(HEADS):
    x = COLX[j]
    d.box(x, HY, CW, 44, PAPER2, RULE, 1.0)
    d.t(x + CW / 2, HY + 28, name, 14, INK, KR, "middle", 600)
    if j < 2:
        d.arrow([(x + CW + 2, HY + 22), (COLX[j + 1] - 4, HY + 22)], SOFT, "soft", 1.3)


def badge(right_x, cy, lab, c):
    bw = int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)) + 16
    bx = right_x - bw
    d.o.append(
        f'<rect x="{bx}" y="{cy - 11}" width="{bw}" height="22" rx="9" '
        f'fill="{c}18" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(bx + bw / 2, cy + 4, lab, 12, c, KR, "middle", 600)
    return bx


# 다섯 구조적 원인 (열 0·1은 2장씩, 열 2는 2행 높이 1장)
CARDS_4 = [
    (0, 0, "하위 패키지", "문서(-doc) 하위 패키지만 설치", "전체 설치로 과대 가정", [("오탐", WARN)]),
    (0, 1, "패키지 이름", "Debian 소스 이름 shadow", "바이너리 passwd · uidmap 불일치", [("미탐", BAD)]),
    (1, 0, "정보 출처", "NVD만 조회 · 백포트 누락", "OVAL 수정분 vs unpatched", [("오탐", WARN), ("범위", INFO)]),
    (1, 1, "피드 신선도", "중단된 옛 릴리스 피드 조회", "NVD 선별 보강 미등재 공백", [("오탐", WARN), ("미탐", BAD)]),
]

for col, row, name, v1, v2, badges in CARDS_4:
    x = COLX[col]
    y = CY0 + row * STRIDE
    d.box(x, y, CW, CH, PAPER2, RULE, 1.0)
    rx = x + CW - 14
    for lab, c in reversed(badges):
        rx = badge(rx, y + 24, lab, c) - 6
    fit(name, 14, rx - (x + 14) - 4)
    fit(v1, 12, CW - 28)
    fit(v2, 12, CW - 28)
    d.t(x + 14, y + 29, name, 14, INK, KR, "start", 600)
    d.line(x + 14, y + 46, x + CW - 14, y + 46, RULE, 0.8)
    d.t(x + 14, y + 70, v1, 12, MUTED, kr(v1), "start")
    d.t(x + 14, y + 94, v2, 12, MUTED, kr(v2), "start")

# 다섯 번째 원인: 열 2 전체 높이 (CH * 2 + 12 = 228)
x2, y2, h2 = COLX[2], CY0, CH * 2 + 12
d.box(x2, y2, CW, h2, PAPER2, RULE, 1.0)
rx = badge(x2 + CW - 14, y2 + 24, "정책", INFO) - 6
fit("수정 포기 정책", 14, rx - (x2 + 14) - 4)
d.t(x2 + 14, y2 + 29, "수정 포기 정책", 14, INK, KR, "start", 600)
d.line(x2 + 14, y2 + 46, x2 + CW - 14, y2 + 46, RULE, 0.8)
for k, ln in enumerate([
    "고치지 않기로 한(won't fix)",
    "미수정 숨김 옵션 기준 차이",
    "예: Trivy --ignore-unfixed",
    "VEX 선언 · 예외 관리 차이",
]):
    fit(ln, 12, CW - 28)
    d.t(x2 + 14, y2 + 76 + k * 34, ln, 12, MUTED, kr(ln), "start")

# 별도 추가 요인 띠 (5대 구조적 원인과 분리된 점선 영역)
AY, AH = 408, 52
d.o.append(
    f'<rect x="24" y="{AY}" width="872" height="{AH}" rx="6" '
    f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="5 4"/>'
)
rx = badge(882, AY + 26, "미탐", BAD) - 6
rx = badge(rx, AY + 26, "오탐", WARN) - 10
add_title = "추가 요인 · 도구 · 피드 결함"
add_desc = "스캐너 파서 버그 · 업스트림 보안 권고 오류 (세 단계 전반)"
fit(add_title, 13, 230)
fit(add_desc, 12, rx - 264)
d.t(40, AY + 31, add_title, 13, INK, KR, "start", 600)
d.t(264, AY + 31, add_desc, 12, MUTED, KR, "start")

# 결론 띠 (focal)
BY = 476
d.tone(24, BY, 872, 48, ACC, 6, "1F", 1.5)
concl = "같은 이미지 · 다른 결과 · 유일한 정답 집합 없음 (피드 지원 · 예외 관리 · VEX 병행)"
fit(concl, 14, 844)
d.t(460, BY + 30, concl, 14, ACC, KR, "middle", 600)

d.legend(544, [("오탐", WARN), ("미탐", BAD), ("정책 · 범위", INFO), ("핵심 결론", ACC)])
d.save(str(ASSETS / "07-01.scanner-disagreement.svg"))
print("ok 07-01 scanner-disagreement")

# 타입 스펙: type-data-flow — 세 위협 경로가 각각의 대응 완화(조합)로 들어가 리스크 도달 확률이 억제되는 흐름. 자동차 키 비유(완화 1개로 3경로 차단)와 컨테이너 대응(경로별 완화 3종 조합 + 잔여 리스크)을 나란히 대조한다. focal 은 완화 영역.
# 사실 출처: 노트 §1(리스크·위협·완화 정의, 자동차 키 비유와 한계), §2(취약 코드·root 이미지·노출 시크릿·공급망 변조), §5(최소 권한·non-root 실행·이미지 스캔·시크릿 분리)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 920, 532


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
        for item in items:
            lab, c = item[0], item[1]
            dash = item[2] if len(item) > 2 else None
            if dash is not None:
                s.line(x, y + 18, x + 18, y + 18, c, 1.5, dash if dash else None)
                s.t(x + 24, y + 22, lab, 12, MUTED, KR, "start")
                x += 42 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
            else:
                s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
                s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
                x += 42 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "DATA-FLOW · 01-01 §1",
    "경로별 완화 조합이 위협을 막아 리스크 도달 가능성을 낮춥니다",
    "세 위협 경로(취약 코드 원격 실행·root 이미지 과도 권한·시크릿 노출과 공급망 변조, 자동차 키 비유의 세 경로)가 "
    "각각 짝이 맞는 컨테이너 완화(지속적 이미지 스캔과 패치·non-root와 최소 권한·시크릿 분리와 서명 검증)에서 차단되어 "
    "오른쪽 리스크(민감 데이터 유출·연산 자원 탈취)로의 도달 가능성이 억제된다. 비유는 완화 1개로 3경로를 막지만 컨테이너는 조합이 필요하며 잔여 리스크가 남는다.",
    lead="비유는 완화 하나로 세 경로를 막지만, 컨테이너는 위협마다 짝이 맞는 완화를 조합합니다.",
)

PAIRS = [
    ("1 취약 코드 원격 실행", "비유: 창문 깨고 손 넣기", "지속적 이미지 스캔 · 패치", "취약 패키지 배포 전 탐지"),
    ("2 root 이미지 · 과도 권한", "비유: 우편함에 낚싯대", "non-root · 최소 권한", "호스트 승격 · 과잉 권한 차단"),
    ("3 시크릿 노출 · 공급망 변조", "비유: 초인종 주의 끌기", "시크릿 분리 · 서명 검증", "자격증명 노출 · 변조 방지"),
]

TX, TW, TH = 20, 296, 76
RY0, RSTRIDE = 164, 92
GX, GW = 372, 260
RX, RW = 708, 192
ROWS_H = 2 * RSTRIDE + TH  # 260 (164..424)

# 열 머리
d.t(TX, 104, "위협 — 리스크로 가는 경로", 13, MUTED, KR, "start", 600)
d.t(GX + GW / 2, 104, "완화 — 경로별 차단 (핵심)", 13, ACC, KR, "middle", 600)
d.t(RX + RW / 2, 104, "리스크 — 발생 여파", 13, WARN, KR, "middle", 600)

# 완화 외곽 focal 영역 (y=116..436, 3개 대응 카드를 완전히 감쌈)
d.o.append(
    f'<rect x="{GX}" y="116" width="{GW}" height="320" rx="8" '
    f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.6"/>'
)
ANALOGY_HEAD = "비유: 키 숨기기 1개로 3경로 차단"
fit(ANALOGY_HEAD, 12, GW - 20)
d.t(GX + GW / 2, 138, ANALOGY_HEAD, 12, ACC, KR, "middle", 600)
d.line(GX + 16, 150, GX + GW - 16, 150, RULE, 0.9)

# 리스크 칸 (y=164..424)
d.tone(RX, RY0, RW, ROWS_H, WARN, 6, "14", 1.2)
RISK_TOP = [
    ("민감 데이터 유출", 204, 14, WARN, 600),
    ("연산 자원 탈취", 230, 13, INK, 400),
    ("비유: 차 키 도난 · 탈취", 256, 12, MUTED, 400),
]
for s, y, sz, col, wt in RISK_TOP:
    fit(s, sz, RW - 16)
    d.t(RX + RW / 2, y, s, sz, col, kr(s), "middle", wt)
d.line(RX + 16, 282, RX + RW - 16, 282, RULE, 0.9)
RISK_BOT = [
    ("완화 후에도", 316, 12, MUTED, 400),
    ("잔여 리스크 남음", 342, 13, WARN, 600),
    ("위험 완전 제거 불가", 368, 12, MUTED, 400),
]
for s, y, sz, col, wt in RISK_BOT:
    fit(s, sz, RW - 16)
    d.t(RX + RW / 2, y, s, sz, col, kr(s), "middle", wt)

for i, (th_title, th_sub, mit_title, mit_sub) in enumerate(PAIRS):
    y = RY0 + i * RSTRIDE
    cy = y + TH // 2
    # 왼쪽 위협 카드
    fit(th_title, 14, TW - 24)
    fit(th_sub, 13, TW - 24)
    d.tone(TX, y, TW, TH, BAD, 6, "14", 1.1)
    d.t(TX + 14, y + 30, th_title, 14, BAD, kr(th_title), "start", 600)
    d.t(TX + 14, y + 54, th_sub, 13, MUTED, kr(th_sub), "start")

    # 가운데 경로별 컨테이너 완화 카드 (focal 박스 안에 완전 포함)
    mx, mw = GX + 12, GW - 24
    fit(mit_title, 13, mw - 16)
    fit(mit_sub, 12, mw - 16)
    d.tone(mx, y, mw, TH, INFO, 6, "14", 1.1)
    d.t(mx + mw / 2, y + 30, mit_title, 13, INK, kr(mit_title), "middle", 600)
    d.t(mx + mw / 2, y + 54, mit_sub, 12, MUTED, kr(mit_sub), "middle")

    # 왼쪽 → 가운데 실선 화살표
    d.arrow([(TX + TW + 4, cy), (GX - 4, cy)], BAD, "bad", 1.4)
    d.t((TX + TW + GX) / 2, cy - 10, f"경로 {i + 1}", 12, BAD, KR, "middle", 600)

    # 가운데 → 오른쪽 점선 화살표 (도달 억제)
    d.arrow([(GX + GW + 4, cy), (RX - 4, cy)], SOFT, "soft", 1.3, dash="5 4")

# 가운데 → 오른쪽 점선 의미 표기 (수평 화살표와 겹치지 않는 y 배치)
mid_x = (GX + GW + RX) / 2
d.t(mid_x, RY0 + RSTRIDE + TH // 2 - 12, "도달 억제", 12, MUTED, KR, "middle", 600)
d.t(mid_x, RY0 + RSTRIDE + TH // 2 + 22, "잔여 확률", 12, MUTED, KR, "middle")

d.legend(480, [
    ("위협 (경로)", BAD),
    ("완화 (핵심)", ACC),
    ("컨테이너 대책", INFO),
    ("리스크 (여파)", WARN),
    ("점선: 도달 억제", SOFT, "5 4"),
])
d.save(str(ASSETS / "01-01.risk-threat-mitigation.svg"))
print("ok 01-01 risk-threat-mitigation")

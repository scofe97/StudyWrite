# 타입 스펙: type-steps — 07-01 전체 개념 지도. 취약점 공표(§1) → NVD 한계(§2) → 불변 스캔(§3) → 스캐너 차이(§4) → 파이프라인 배치(§5, focal) → 제로데이·Spring 이중 층(§6~7) 6단계를 단일 수평 레일로 배치한다.
# 사실 출처: 노트 §1(책임 공개·MITRE·CNA·CVE-2014-6271·NVD·CVSS), §2(Ubuntu bash 4.2 백포트·2026 NVD 선별 보강), §3(불변 이미지·런타임 다운로드 금지·일간 정기 재스캔), §4(5대 원인·추가 결함·Trivy·Grype·Clair·SecDB), §5(Shift Left 4지점·CI 빌드 실패·어드미션 서명 증명), §6~7(제로데이·SBOM·VEX·OS/JAR 이중 스캔·재빌드 패치).
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 920, 468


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
    W, H, "STEPS · 07-01 OVERVIEW",
    "취약점 공표에서 스캔 한계를 거쳐 파이프라인 게이트와 이중 층 재빌드로 이어집니다",
    "07-01 전체 지도. 01(§1) 취약점 공표와 CVE·NVD 등재, 02(§2) 배포판 백포트 오탐과 NVD 선별 보강 미탐, "
    "03(§3) 불변 컨테이너 전제와 정기 재스캔, 04(§4) 스캐너 5대 원인과 피드 비교, "
    "05(§5, 핵심) Shift Left 파이프라인 빌드 게이트와 어드미션 차단, "
    "06(§6~7) 제로데이 한계·SBOM·VEX와 Spring OS·JAR 이중 스캔 재빌드로 이어지는 6단계다.",
    lead="왼쪽 01부터 오른쪽 06까지 절 순서대로 읽습니다. 핵심 자동 차단 관문은 05 파이프라인 배치입니다.",
)

OUTER_X = 28
STAGE_W = 144
RAIL_Y, RAIL_H = 164, 56
CARD_Y, CARD_H = 244, 144

STAGES = [
    ("01 · §1", "CVE-2014-6271", "공표 · NVD", "취약점 공표",
     ["책임 있는 공개", "MITRE · CNA", "NVD · CVSS"], False),
    ("02 · §2", "bash 4.2 백포트", "권고 · 선별 보강", "NVD 한계",
     ["배포판 백포트", "선별 보강 공백", "권고 병행 조회"], False),
    ("03 · §3", "불변 이미지", "일간 정기 재스캔", "불변 스캔",
     ["이미지 단위 검사", "다운로드 금지", "정기 재스캔"], False),
    ("04 · §4", "피드 · 이름 차이", "5대 원인 · 결함", "스캐너 차이",
     ["식별·피드·정책", "Trivy · Grype", "피드 신선도"], False),
    ("05 · §5", "빌드 직후 게이트", "어드미션 차단", "파이프라인 배치",
     ["Shift Left 4지점", "CI 빌드 실패", "Kyverno · OPA"], True),
    ("06 · §6~7", "제로데이 · JAR", "SBOM · 재빌드", "한계 · 이중 층",
     ["제로데이 사각", "SBOM · VEX", "OS · JAR 재빌드"], False),
]

for i, (num, val1, val2, title, descs, focal) in enumerate(STAGES):
    sx = OUTER_X + i * STAGE_W
    cx = sx + STAGE_W / 2
    col = ACC if focal else INFO

    # 상단 단계 번호 배지 (rx=12 pill)
    pw = 84
    d.o.append(
        f'<rect x="{cx - pw / 2}" y="104" width="{pw}" height="24" rx="12" '
        f'fill="{col}1F" stroke="{col}" stroke-width="{1.4 if focal else 1.0}"/>'
    )
    fit(num, 12, pw - 12)
    d.t(cx, 120, num, 12, col, MONO, "middle", 600)

    # 수직 안내선
    d.line(cx, 130, cx, RAIL_Y - 2, ACC if focal else RULE, 1.4 if focal else 1.0)

    # 연속 수평 레일 세그먼트 (흐르는 실제 값 표기)
    if focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
    else:
        seg_fill = PAPER2 if i % 2 == 0 else "#1C232E"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{seg_fill}" stroke="{RULE}" stroke-width="0.9"/>'
        )
    fit(val1, 12, STAGE_W - 14)
    fit(val2, 12, STAGE_W - 14)
    d.t(cx, RAIL_Y + 23, val1, 12, ACC if focal else INK, kr(val1), "middle", 600)
    d.t(cx, RAIL_Y + 44, val2, 12, ACC if focal else MUTED, kr(val2), "middle")

    # 레일 아래 절 설명 카드
    card_x = sx + 4
    card_w = STAGE_W - 8
    d.line(cx, RAIL_Y + RAIL_H + 2, cx, CARD_Y - 2, ACC if focal else RULE, 1.4 if focal else 1.0)
    if focal:
        d.o.append(
            f'<rect x="{card_x}" y="{CARD_Y}" width="{card_w}" height="{CARD_H}" rx="6" '
            f'fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>'
        )
    else:
        d.box(card_x, CARD_Y, card_w, CARD_H, PAPER2, RULE, 0.9, 6)

    fit(title, 14, card_w - 14)
    d.t(cx, CARD_Y + 28, title, 14, ACC if focal else INK, kr(title), "middle", 600)
    d.line(card_x + 12, CARD_Y + 44, card_x + card_w - 12, CARD_Y + 44, RULE, 0.8)
    for k, line_txt in enumerate(descs):
        fit(line_txt, 12, card_w - 14)
        d.t(cx, CARD_Y + 72 + k * 26, line_txt, 12, MUTED, kr(line_txt), "middle")

d.legend(412, [("순차 단계 (§1~4 · §6~7)", INFO), ("핵심 자동 관문 (§5 빌드·어드미션)", ACC)])
d.save(str(ASSETS / "07-01.chapter-overview.svg"))
print("ok 07-01 chapter-overview")

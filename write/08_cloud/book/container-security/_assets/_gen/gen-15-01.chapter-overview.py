# 타입 스펙: type-layers — 15-01 전체 지도. §1 네 방어 축에서 출발해 §2 5계층+런타임 19개 체크리스트(focal), §3 시대별 표준 전환, §4 학습 문서·정본 색인으로 이어지는 구조를 수직 적층으로 배치한다.
# 사실 출처: 노트 §1(네 방어 축·위협 모델), §2(5계층·런타임 축·19개 질문), §3(PSA·VAP·Kyverno·Cosign·SBOM·VEX·BPF LSM·CSI·ESO), §4(01-01~14-01·정본 6곳)
# Layout conventions: W=920 H=512, 왼쪽 하향 화살표 x=20(y=124→424), 절 칩 cx=64, 층 상자 x=108 w=788 h=68 stride=80(y=120·200·280·360), 범례 y=456. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 512


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def width_of(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


def fit(t, size, limit):
    w = width_of(t, size)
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
    W, H, "LAYERS · 15-01 OVERVIEW",
    "네 방어 축에서 19개 체크리스트와 현행 표준·정본까지",
    "15-01 전체 지도. 1절 네 방어 축(멘탈 모델·통신 단위·심층 방어·웹 대응)에서 출발해 "
    "2절 5계층+런타임 축 19개 체크리스트(핵심), 3절 시대별 표준 전환(PSA·VAP·Kyverno·Cosign·SBOM·VEX·BPF LSM·CSI·ESO), "
    "4절 학습 문서(01-01~14-01)와 정본 6곳 색인으로 이어진다.",
    lead="위(방어 원리)에서 아래(점검·표준·색인)로 내려오며 배포 전 체크리스트와 자동화 기준을 묶습니다.",
)

# 왼쪽 하향 흐름 화살표
d.arrow([(20, 124), (20, 424)], MUTED, "ar", 1.5)
d.t(108, 108, "점검 흐름: §1 축 → §2 체크리스트 → §3 표준 → §4 색인", 12, MUTED, KR, "start")

LX, LW, LH, STRIDE = 108, 788, 68, 80
LAYERS = [
    ("§1", "4개 축", "네 가지 방어 축", "멘탈 모델 · 통신 단위 · 심층 방어 · 웹 대응", "위협 모델로 빈틈 재평가", INFO, False),
    ("§2", "19항목", "계층별 체크리스트", "실행 권한 · 이미지 · 커널 · 통신 · 호스트 + 런타임", "사전 차단 18 · 실행 감시 1", ACC, True),
    ("§3", "표준화", "달라진 현행 답", "PSA·VAP·Kyverno · Cosign·VEX · BPF LSM · CSI", "API는 교체 · 커널은 유지", WARN, False),
    ("§4", "색인", "문서·정본 연결", "01-01~14-01 학습 노트 · docs 정본 6곳", "실패 항목별 강제 가이드", OK, False),
]

for i, (sec, tag, title, mech, note, c, focal) in enumerate(LAYERS):
    y = 120 + i * STRIDE
    cy = y + LH // 2
    d.chip(64, cy, sec, c if focal else MUTED, 12, 6)
    fit(title, 14, 148)
    fit(mech, 13, 384)
    fit(note, 13, 212)
    assert (LX + 180 + width_of(mech, 13) + 16) <= (LX + LW - 16 - width_of(note, 13)), (mech, note)
    if focal:
        d.o.append(f'<rect x="{LX}" y="{y}" width="{LW}" height="{LH}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.tone(LX, y, LW, LH, c, 6, "14", 1.1)
    d.t(LX + 16, y + 26, tag, 12, c, kr(tag), "start", 600)
    d.t(LX + 16, y + 50, title, 14, ACC if focal else INK, KR, "start", 600)
    d.line(LX + 164, y + 12, LX + 164, y + LH - 12, RULE, 0.8)
    d.t(LX + 180, y + 40, mech, 13, INK, kr(mech), "start", 600)
    d.t(LX + LW - 16, y + 40, note, 13, MUTED, kr(note), "end")

d.legend(456, [
    ("방어 원리", INFO),
    ("19개 체크리스트 (초점)", ACC),
    ("현행 표준 전환", WARN),
    ("학습·정본 색인", OK),
])
d.save(str(ASSETS / "15-01.chapter-overview.svg"))
print("ok 15-01 chapter-overview")

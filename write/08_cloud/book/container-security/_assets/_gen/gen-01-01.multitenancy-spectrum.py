# 타입 스펙: type-dp-security-matrix — 격리가 약한 쪽(공유 머신)에서 강한 쪽(베어메탈)으로 여섯 배치를 세우고, 커널·물리 머신 공유 여부와 경계 주의점(K8s namespace ≠ 커널 격리, Fargate·ACI VM 격리, root dockerd 전제, 타 고객 간 간섭)을 대조한다. 컨테이너와 가상머신 사이에 focal 커널 경계 띠를 배치한다.
# 사실 출처: 노트 §4(공유 머신 Linux 계정·root dockerd=사실상 root, 컨테이너 namespace·cgroup·K8s namespace=API 통제 ≠ 커널 격리, 가상머신 하이퍼바이저·시끄러운 이웃, 컨테이너 인스턴스 Fargate·ACI 태스크/그룹별 VM·하이퍼바이저 격리, 전용 VM 타 고객 간 간섭 없음, 베어메탈 물리 분리)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 684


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
            x += 42 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "DP-SECURITY-MATRIX · 01-01 §4",
    "공유 자원이 많을수록 격리가 약하며, 컨테이너와 VM 사이가 커널 경계입니다",
    "공유 머신·컨테이너·가상머신·컨테이너 인스턴스(Fargate·ACI)·전용 VM·베어메탈 여섯 배치를 격리 강도순으로 배열했다. "
    "공유 머신과 컨테이너는 커널과 물리 머신을 공유하며, Kubernetes namespace는 API 접근 통제이지 커널 격리가 아니다. "
    "가상머신과 컨테이너 인스턴스부터 커널이 분리되고, 전용 VM과 베어메탈에서 물리 머신까지 단일 고객·전용으로 격리된다.",
    lead="위에서 아래로 갈수록 격리가 강합니다. 번호 1~6은 본문 해설·비교표 순서와 일치합니다.",
)

AX = 28
LX, LW = 64, 176
COLS = [(252, 112, "커널"), (376, 128, "물리 머신"), (516, 380, "경계와 주의점")]
HY, HH = 96, 40
RH = 56
# Row 0..1 위쪽(공유 커널), 60px 경계 대역, Row 2..5 아래쪽(분리 커널)
ROW_YS = [152, 220, 336, 404, 472, 540]

ROWS = [
    ("1 공유 머신", "Linux 계정 제어만", ("공유", BAD), ("공유", BAD), "root dockerd·소켓 접근 시 사실상 root"),
    ("2 컨테이너", "namespace · cgroup", ("공유", BAD), ("공유", BAD), "K8s namespace는 API 통제 ≠ 커널 격리"),
    ("3 가상머신", "일반 클라우드 VM", ("분리", OK), ("공유", BAD), "하이퍼바이저 격리 · 시끄러운 이웃 주의"),
    ("4 컨테이너 인스턴스", "Fargate · ACI", ("분리", OK), ("공유", BAD), "태스크·그룹별 VM 격리 · 물리 단독 확인"),
    ("5 전용 VM", "단일 고객 호스트", ("분리", OK), ("단일 고객", WARN), "타 고객 간 이웃 간섭 없음 · 물리 단독"),
    ("6 베어메탈", "물리 머신 임대", ("분리", OK), ("전용", OK), "커널·물리 완전 전용 · 금융·의료·정부"),
]

# 머리 행
d.t(AX, HY + 26, "격리", 12, SOFT, KR, "middle", 600)
d.t(LX + 12, HY + 26, "배치 방식", 13, MUTED, KR, "start", 600)
for cx, cw, name in COLS:
    d.t(cx + 12 if name == "경계와 주의점" else cx + cw / 2, HY + 26, name, 13, MUTED, KR,
        "start" if name == "경계와 주의점" else "middle", 600)
d.line(64, HY + HH, 896, HY + HH, RULE, 0.8)

# 왼쪽 세로 격리 화살표 (약함 → 강함)
d.arrow([(AX, ROW_YS[0] + 4), (AX, ROW_YS[-1] + RH - 4)], SOFT, "soft", 1.4)

for y, (name, sub, kern, phys, note) in zip(ROW_YS, ROWS):
    fit(name, 14, LW - 20)
    fit(sub, 12, LW - 20)
    fit(note, 13, COLS[2][1] - 20)
    d.box(LX, y, LW, RH)
    d.t(LX + 12, y + 24, name, 14, INK, kr(name), "start", 600)
    d.t(LX + 12, y + 46, sub, 12, MUTED, kr(sub), "start")
    for (cx, cw, _), (val, c) in zip(COLS[:2], (kern, phys)):
        fit(val, 13, cw - 16)
        d.tone(cx, y, cw, RH, c, 6, "1F" if c == BAD else "14", 1.1)
        d.t(cx + cw / 2, y + 34, val, 13, c, KR, "middle", 600)
    cx, cw, _ = COLS[2]
    d.box(cx, y, cw, RH)
    d.t(cx + 12, y + 34, note, 13, MUTED, kr(note), "start")

# 컨테이너(y=220..276) | 가상머신(y=336..392) 사이 핵심 경계 (y=306, 상하 16px 여유)
BY = 306
BADGE_TXT = "핵심 경계: 커널 공유(위) ↔ 커널 분리(아래)"
BADGE_W = 316
BADGE_H = 28
BX = 480 - BADGE_W // 2  # 322..638
fit(BADGE_TXT, 13, BADGE_W - 20)
d.line(64, BY, BX - 12, BY, ACC, 1.6, "6 5")
d.line(BX + BADGE_W + 12, BY, 896, BY, ACC, 1.6, "6 5")
d.o.append(
    f'<rect x="{BX}" y="{BY - BADGE_H // 2}" width="{BADGE_W}" height="{BADGE_H}" rx="6" '
    f'fill="{PAPER}" stroke="{ACC}" stroke-width="1.3"/>'
)
d.t(480, BY + 5, BADGE_TXT, 13, ACC, KR, "middle", 600)

d.legend(632, [("공유", BAD), ("단일 고객", WARN), ("분리 · 전용", OK), ("핵심 커널 경계", ACC)])
d.save(str(ASSETS / "01-01.multitenancy-spectrum.svg"))
print("ok 01-01 multitenancy-spectrum")

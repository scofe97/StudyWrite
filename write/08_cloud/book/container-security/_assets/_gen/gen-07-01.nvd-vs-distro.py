# 타입 스펙: type-flowchart — bash 4.2-2ubuntu2.2 한 값이 NVD 범위 검사(1~3)에서는 취약으로 걸리지만, Ubuntu 보안 권고 대조(4~5)에서 Not affected(5a) · Fixed 버전 비교(5b) · 수정판 없음(5c) 세 갈래로 갈린다. focal 은 배포판 권고 상태 분기(5).
# 사실 출처: 노트 §2(Ubuntu 12.04 bash 4.2-2ubuntu2.2 · NVD CVE-2014-6271 영향 범위 4.3 이하 · USN-2362-1 CVE-2014-6271 수정 · USN-2363-1 후속 CVE-2014-7169 4.2-2ubuntu2.3 수정 · 권고 상태 Fixed/Not affected/미수정 · NVD 선별 보강 미탐).
# Layout conventions: W=920, 중심 열 cx=460, 상자 폭 320 · 높이 56, 마름모 폭 256 · 높이 80, 하단 3갈래 y=704 · 버전 비교 결과 y=824. 모든 좌표 4의 배수.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, ACC, OK, WARN, BAD, INFO, KR, MONO, RULE

W, H = 920, 996
CX = 460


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
    W, H, "FLOWCHART · 07-01 §2",
    "같은 bash도 NVD 단독 판정과 배포판 권고 상태에 따라 결론이 갈립니다",
    "Ubuntu 12.04의 bash 4.2-2ubuntu2.2는 NVD CVE-2014-6271 영향 범위 4.3 이하에 들어 취약으로 판정된다. "
    "여기서 멈추면 백포트 오탐이 되며, Ubuntu 보안 권고에서 Not affected(5a)·Fixed(5b)·수정판 없음(5c) 상태를 확인해야 한다. "
    "Fixed 상태에서는 버전 비교로 재빌드 여부와 해당 CVE 수정 완료(후속 CVE-2014-7169는 4.2-2ubuntu2.3)를 가른다.",
    lead="NVD는 기반 버전 범위만 대조합니다. 배포판 권고에서 영향 여부와 백포트 수정 버전을 함께 확인합니다.",
)


def oval(cx, y, w, h, title, sub=None, c=None):
    fit(title, 13, w - 20)
    if c:
        d.tone(cx - w / 2, y, w, h, c, h / 2, "14", 1.2)
    else:
        d.box(cx - w / 2, y, w, h, r=h / 2)
    if sub:
        fit(sub, 12, w - 20)
        d.t(cx, y + h / 2 - 4, title, 13, c or INK, kr(title), "middle", 600)
        d.t(cx, y + h / 2 + 16, sub, 12, MUTED, kr(sub), "middle")
    else:
        d.t(cx, y + h / 2 + 5, title, 13, c or INK, kr(title), "middle", 600)


def step(cx, y, title, sub, c=None, w=320, h=56):
    fit(title, 13, w - 20)
    fit(sub, 12, w - 20)
    if c:
        d.tone(cx - w / 2, y, w, h, c, 6, "14", 1.2)
    else:
        d.box(cx - w / 2, y, w, h)
    d.t(cx, y + 24, title, 13, c or INK, kr(title), "middle", 600)
    d.t(cx, y + 44, sub, 12, MUTED, kr(sub), "middle")


def diamond(cx, cy, w, h, text, focal=False):
    c = ACC if focal else MUTED
    pts = f"{cx} {cy - h / 2} L {cx + w / 2} {cy} L {cx} {cy + h / 2} L {cx - w / 2} {cy} Z"
    fill = f"{ACC}1F" if focal else PAPER2
    d.o.append(f'<path d="M {pts}" fill="{fill}" stroke="{c}" stroke-width="{1.6 if focal else 1.0}"/>')
    fit(text, 13, w - 84)
    d.t(cx, cy + 5, text, 13, ACC if focal else INK, kr(text), "middle", 600)


# 시작
oval(CX, 100, 384, 44, "시작: Ubuntu 12.04 · bash 4.2-2ubuntu2.2")
d.arrow([(CX, 146), (CX, 178)], MUTED, "ar", 1.4)
d.t(CX + 14, 166, "1 NVD 조회", 12, MUTED, KR, "start", 600)

# Step 1: NVD 조회
step(CX, 182, "1 NVD · CVE-2014-6271", "영향 범위 4.3 이하 · 미보강 건은 미탐")
d.arrow([(CX, 240), (CX, 276)], MUTED, "ar", 1.4)

# 분기 1: 버전이 범위 안인가
diamond(CX, 320, 256, 80, "2 4.2가 4.3 이하?")
d.arrow([(CX - 128, 320), (208, 320)], MUTED, "ar", 1.4)
d.t(268, 306, "아니오", 12, MUTED, KR, "middle", 600)
oval(128, 298, 152, 44, "해당 없음")

d.arrow([(CX, 360), (CX, 396)], WARN, "warn", 1.6)
d.t(CX + 14, 382, "예", 12, WARN, KR, "start", 600)

# Step 3: NVD 판정
step(CX, 400, "3 NVD 단독 판정 · 취약", "기반 버전 번호만으로 내린 결론", c=WARN)

# 오른쪽 오탐 경고
d.line(CX + 162, 428, 652, 428, WARN, 1.2, "4 4")
d.tone(656, 400, 240, 56, WARN, 6, "0F", 1.0)
fit("여기서 멈추면 오탐", 13, 220)
fit("고친 백포트 패치 미확인", 12, 220)
d.t(776, 424, "여기서 멈추면 오탐", 13, WARN, KR, "middle", 600)
d.t(776, 444, "고친 백포트 패치 미확인", 12, MUTED, KR, "middle")

# Step 4: 배포판 권고 조회
d.arrow([(CX, 458), (CX, 494)], MUTED, "ar", 1.4)
d.t(CX + 14, 480, "4 배포판 권고 대조", 12, MUTED, KR, "start", 600)
step(CX, 498, "4 Ubuntu 보안 권고 조회", "같은 CVE · 정확한 패키지 문자열", c=INFO)
d.arrow([(CX, 556), (CX, 592)], MUTED, "ar", 1.4)

# 분기 2 (focal): 3갈래 권고 상태
diamond(CX, 636, 256, 80, "5 권고 상태 확인", focal=True)

# 5a 좌측: Not affected
d.arrow([(CX - 128, 636), (156, 636), (156, 724)], INFO, "info", 1.4)
d.t(244, 622, "5a Not affected", 12, INFO, MONO, "middle", 600)
oval(156, 728, 264, 56, "5a 영향 없음", "배포판 구성에 해당 안 됨", c=INFO)

# 5b 중앙: Fixed → 버전 비교
d.arrow([(CX, 676), (CX, 724)], MUTED, "ar", 1.5)
d.t(CX + 14, 706, "5b Fixed", 12, INK, MONO, "start", 600)
step(CX, 728, "5b 수정판 출시 · 버전 비교", "USN-2362-1 기준 4.2-2ubuntu2.2", w=280, h=56)

# 5c 우측: 수정판 없음 (미수정)
d.arrow([(CX + 128, 636), (764, 636), (764, 724)], BAD, "bad", 1.4)
d.t(676, 622, "5c 수정판 없음", 12, BAD, KR, "middle", 600)
oval(764, 728, 264, 56, "5c 미수정 · 완화", "완화 조치 · 예외 관리", c=BAD)

# 5b 하단 버전 비교 분기 (모든 세그먼트 32px 이상)
d.arrow([(392, 786), (392, 818), (264, 818), (264, 844)], BAD, "bad", 1.5)
d.t(382, 806, "설치 < 수정판", 12, BAD, KR, "end", 600)
oval(264, 848, 304, 56, "취약 확정 · 재빌드", "수정 버전으로 이미지 교체", c=BAD)

d.arrow([(528, 786), (528, 818), (664, 818), (664, 844)], OK, "ok", 1.6)
d.t(538, 806, "설치 ≥ 2ubuntu2.2", 12, OK, KR, "start", 600)
oval(664, 848, 344, 56, "이 CVE 수정 완료 (백포트)", "CVE-2014-6271 한정 · 7169는 2.3", c=OK)

d.legend(936, [("배포판 조회 · 영향 없음", INFO), ("NVD 오탐", WARN), ("권고 분기 (핵심)", ACC), ("이 CVE 수정", OK), ("재빌드 · 미수정", BAD)])
d.save(str(ASSETS / "07-01.nvd-vs-distro.svg"))
print("ok 07-01 nvd-vs-distro")

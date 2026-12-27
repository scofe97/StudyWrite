# 타입 스펙: type-process — 컨테이너 생애주기 4단계(코드·빌드·레지스트리·실행) 대표 발생 단계 슬롯 위에 공격 벡터 9종을 배정하는 stage framework. focal 은 9번 컨테이너 이스케이프.
# 사실 출처: 노트 §2(공격 벡터 9종 — 1 취약한 애플리케이션 코드, 2 잘못 설정된 이미지, 3 빌드 머신 공격, 4 공급망 공격, 5 잘못 설정된 컨테이너, 6 취약한 호스트, 7 노출된 시크릿, 8 안전하지 않은 네트워킹, 9 컨테이너 이스케이프)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, WARN, INFO, KR, MONO

W, H = 920, 592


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
    W, H, "PROCESS · 01-01 §2",
    "공격 벡터 9종은 생애주기 4단계에 걸치고 실행 단계에 5종이 몰립니다",
    "컨테이너 생애주기 4단계(1 코드, 2 빌드, 3 레지스트리, 4 실행)에 9종 공격 벡터를 대표 발생 단계 기준으로 배치했다. "
    "코드에 1번, 빌드에 2·3번, 레지스트리에 4번 공급망 공격(빌드~배포 전 구간에 걸침)이 놓이며, "
    "실행 단계에는 잘못된 컨테이너·취약한 호스트·노출된 시크릿·네트워킹·컨테이너 이스케이프 5종이 집중된다.",
    lead="대표 발생 단계 기준 배치입니다. 공급망 공격(4)은 빌드부터 배포 전 구간에 걸칩니다.",
)

CW, GAP, X0 = 204, 20, 20
HY, HH = 104, 60
CY0, CST, CH = 184, 68, 56

STAGES = [
    ("1 코드", "개발 · 의존성", INFO, [
        (1, "취약한 애플리케이션 코드", "의존성 · 알려진 취약점", False),
    ]),
    ("2 빌드", "이미지 생성", INFO, [
        (2, "잘못 설정된 이미지", "root 실행 · 과잉 설정", False),
        (3, "빌드 머신 공격", "빌드 과정 조작 · 삽입", False),
    ]),
    ("3 레지스트리", "저장 · 배포", INFO, [
        (4, "공급망 공격", "이미지 바꿔치기 · 변조", False),
    ]),
    ("4 실행", "호스트 가동 (5종)", WARN, [
        (5, "잘못 설정된 컨테이너", "불필요 권한 · 위험 옵션", False),
        (6, "취약한 호스트", "구버전 호스트 · 런타임", False),
        (7, "노출된 시크릿", "자격증명 · 토큰 노출", False),
        (8, "안전하지 않은 네트워킹", "통신 보호 · 격리 누락", False),
        (9, "컨테이너 이스케이프", "호스트 탈출 · 샌드박싱", True),
    ]),
]

for j, (name, sub, c, cards) in enumerate(STAGES):
    x = X0 + j * (CW + GAP)
    fit(name, 14, CW - 16)
    fit(sub, 13, CW - 16)
    d.tone(x, HY, CW, HH, c, 6, "14", 1.2)
    d.t(x + CW / 2, HY + 26, name, 14, c, kr(name), "middle", 600)
    d.t(x + CW / 2, HY + 48, sub, 13, MUTED, kr(sub), "middle")
    if j < len(STAGES) - 1:
        d.arrow([(x + CW + 2, HY + HH // 2), (x + CW + GAP - 3, HY + HH // 2)], SOFT, "soft", 1.3)
    for i, (n, title, detail, focal) in enumerate(cards):
        y = CY0 + i * CST
        fit(title, 13, CW - 36)
        fit(detail, 12, CW - 36)
        if focal:
            d.o.append(
                f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" '
                f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
            )
        else:
            d.box(x, y, CW, CH)
        d.t(x + 12, y + 23, str(n), 13, ACC if focal else c, MONO, "start", 600)
        d.t(x + 28, y + 23, title, 13, ACC if focal else INK, kr(title), "start", 600)
        d.t(x + 28, y + 45, detail, 12, MUTED, kr(detail), "start")

d.legend(544, [("코드 · 빌드 · 레지스트리", INFO), ("실행 단계 집중 (5종)", WARN), ("이스케이프 (핵심)", ACC)])
d.save(str(ASSETS / "01-01.attack-vectors.svg"))
print("ok 01-01 attack-vectors")

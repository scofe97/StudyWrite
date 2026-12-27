# 타입 스펙: type-architecture — 01-01 전체 개념 지도. §1 위협→완화⇢리스크, §2 행위자 5부류·권한 3축·생애주기 4단계·공격 벡터 9종, §3 보안 경계·공격 체이닝·다층 차단, §4~5 멀티테넌시 격리와 보안 원칙 5가지를 절별 독립 행으로 배치한다. focal 은 §3 보안 경계.
# 사실 출처: 노트 핵심 요약, §1(위협·완화·리스크), §2(행위자 5부류·권한 3축·생애주기 4단계·공격 벡터 9종), §3(보안 경계·공격 체이닝·CVE-2019-5736·non-root·userns·RHEL 7 SELinux enforcing), §4(멀티테넌시 격리·컨테이너 인스턴스·K8s namespace ≠ 커널 격리), §5(보안 원칙 5가지)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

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
    W, H, "ARCHITECTURE · 01-01 OVERVIEW",
    "용어 구분에서 공격 벡터와 경계 체이닝을 거쳐 멀티테넌시와 보안 원칙으로 이어집니다",
    "01-01 전체 개념 지도. §1은 위협이 완화를 거쳐 리스크 도달이 억제되는 층위 구분이다. "
    "§2는 행위자 5부류·권한 3축과 생애주기 4단계에 걸친 공격 벡터 9종이다. "
    "§3은 핵심 접점인 보안 경계와 root 실행 시 단축되는 공격 체이닝, 그리고 non-root·userns·RHEL 7 SELinux enforcing의 다층 차단이다. "
    "§4~5는 경계 강도를 정하는 멀티테넌시 격리와 판단 기준인 보안 원칙 5가지다.",
    lead="절별 독립 행으로 흐름을 나눴습니다. 왼쪽 칩은 해당 절, 화살표 번호는 읽기 순서입니다.",
)


def sec_badge(y_center, label):
    d.chip(48, y_center, label, MUTED, 12, 6)


def card(x, y, w, h, title, subs, c=None, focal=False):
    fit(title, 14, w - 16)
    for s in subs:
        fit(s, 13, w - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tcol = ACC
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c
    else:
        d.box(x, y, w, h)
        tcol = INK
    if len(subs) == 1:
        d.t(x + w / 2, y + 28, title, 14, tcol, kr(title), "middle", 600)
        d.t(x + w / 2, y + 52, subs[0], 13, MUTED, kr(subs[0]), "middle")
    else:
        d.t(x + w / 2, y + 26, title, 14, tcol, kr(title), "middle", 600)
        for n, s in enumerate(subs):
            d.t(x + w / 2, y + 48 + n * 20, s, 13, MUTED, kr(s), "middle")


def row_arrow(x1, x2, yc, lab, dash=None):
    d.arrow([(x1 + 2, yc), (x2 - 4, yc)], SOFT, "soft", 1.3, dash=dash)
    d.t((x1 + x2) / 2, yc - 10, lab, 12, MUTED, kr(lab), "middle", 600)


# ── Row 1: §1 위협 → 완화 ⇢ 리스크 ──────────────────────────────────────────
R1_Y, R1_H = 100, 72
sec_badge(R1_Y + R1_H / 2, "§1")
R_X = [92, 376, 660]
R_W = 224
card(R_X[0], R1_Y, R_W, R1_H, "위협", ["리스크가 현실화되는 경로"], BAD)
card(R_X[1], R1_Y, R_W, R1_H, "완화", ["위협 경로를 억제하는 대책"], OK)
card(R_X[2], R1_Y, R_W, R1_H, "리스크", ["잠재 문제와 발생 여파"])
row_arrow(R_X[0] + R_W, R_X[1], R1_Y + R1_H / 2, "1 대응")
row_arrow(R_X[1] + R_W, R_X[2], R1_Y + R1_H / 2, "2 억제", dash="5 4")

d.line(12, 188, W - 24, 188, RULE, 0.8, "4 4")

# ── Row 2: §2 컨테이너 위협 모델 ───────────────────────────────────────────
R2_Y, R2_H = 204, 84
sec_badge(R2_Y + R2_H / 2, "§2")
card(R_X[0], R2_Y, R_W, R2_H, "행위자 5부류·권한 3축", ["외부·내부·악의·부주의·앱", "자격증명·시스템·네트워크"], INFO)
card(R_X[1], R2_Y, R_W, R2_H, "생애주기 4단계", ["코드 · 빌드 · 레지스트리", "실행 단계 (호스트 가동)"], INFO)
card(R_X[2], R2_Y, R_W, R2_H, "공격 벡터 9종", ["취약 코드 ~ 이스케이프", "실행 단계에 5종 집중"], BAD)
row_arrow(R_X[0] + R_W, R_X[1], R2_Y + R2_H / 2, "3 식별")
row_arrow(R_X[1] + R_W, R_X[2], R2_Y + R2_H / 2, "4 배치")

d.line(12, 304, W - 24, 304, RULE, 0.8, "4 4")

# ── Row 3: §3 보안 경계와 공격 체이닝 ──────────────────────────────────────
R3_Y, R3_H = 320, 84
sec_badge(R3_Y + R3_H / 2, "§3")
card(R_X[0], R3_Y, R_W, R3_H, "보안 경계", ["넘으려면 다른 권한 필요", "컨테이너 자체가 한 경계"], focal=True)
card(R_X[1], R3_Y, R_W, R3_H, "공격 체이닝", ["벡터 연쇄로 경계 돌파", "root 실행 시 단계 단축"], BAD)
card(R_X[2], R3_Y, R_W, R3_H, "다층 차단", ["non-root · userns (1차)", "RHEL 7 SELinux (2차)"], OK)
row_arrow(R_X[0] + R_W, R_X[1], R3_Y + R3_H / 2, "5 연쇄")
row_arrow(R_X[1] + R_W, R_X[2], R3_Y + R3_H / 2, "6 차단")

d.line(12, 420, W - 24, 420, RULE, 0.8, "4 4")

# ── Row 4: §4~5 멀티테넌시와 보안 원칙 ─────────────────────────────────────
R4_Y, R4_H = 436, 84
sec_badge(R4_Y + R4_H / 2, "§4~5")
card(
    92, R4_Y, 356, R4_H,
    "§4 멀티테넌시 격리 수준",
    ["공유·컨테이너 < VM·인스턴스·전용·베어메탈", "K8s namespace(API 통제) ≠ 커널 격리"],
    INFO,
)
card(
    528, R4_Y, 356, R4_H,
    "§5 보안 원칙 5가지",
    ["최소 권한 · 심층 방어 · 공격 표면 축소", "폭발 반경 제한 · 직무 분리 적용"],
    OK,
)
row_arrow(448, 528, R4_Y + R4_H / 2, "7 원칙 적용")

d.legend(544, [("위협 · 공격", BAD), ("보안 경계 (핵심)", ACC), ("모델 · 격리 축", INFO), ("완화 · 방어 원칙", OK)])
d.save(str(ASSETS / "01-01.chapter-overview.svg"))
print("ok 01-01 chapter-overview")

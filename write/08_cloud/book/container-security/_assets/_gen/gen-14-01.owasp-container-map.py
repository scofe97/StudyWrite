# 타입 스펙: type-dp-security-matrix — OWASP Top 10:2017 10대 웹 리스크별로 앱 계층 책임, 컨테이너·플랫폼 대응, 남는 한계 세 열을 격자 행렬로 대조한다. focal 은 알려진 취약점 컴포넌트 행의 이미지 스캔·재빌드 셀.
# 사실 출처: 노트 §1(OWASP Top 10:2017 기준 인젝션·XXE·XSS 앱 단독 책임과 비교 표), §2(인증·민감정보·접근통제·보안설정·역직렬화·알려진 취약점 컴포넌트 6대 대응), §3(이벤트 7종·SIEM·커널 사전 차단), §4(이미지 스캔 투입 대비 최대 효과·한계)
# Layout conventions: §2 격자 공식 적용. W=920 H=644, left_pad=12 comp_col_w=188 gap=12 role_col_w=220 role_gap=12 right_pad=24(12+188+12+660+24+24=920), header_y=96 h=48, row_y=156 stride=42 h=38(10행), legend_y=592. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 644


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
    W, H, "SECURITY-MATRIX · 14-01 §1·§2·§3",
    "OWASP Top 10:2017 리스크별 앱 계층 책임과 컨테이너 대응",
    "OWASP Top 10:2017 10대 웹 리스크(인젝션, XML 외부 엔티티, XSS, 인증 취약, 민감정보 노출, 접근 통제 취약, "
    "보안 설정 오류, 안전하지 않은 역직렬화, 알려진 취약점 컴포넌트, 로깅·모니터링 부족)마다 "
    "앱 계층 책임, 컨테이너·플랫폼 대응, 남는 한계를 비교한 보안 매트릭스. "
    "위 세 행은 컨테이너 고유 수단이 없고, 알려진 취약점 컴포넌트의 이미지 스캔·재빌드가 핵심 출발점이다.",
    lead="2017년판 기준 위 3개는 앱 단독 책임, 아래 7개에 컨테이너 수단이 붙습니다. 최우선 출발점은 이미지 스캔입니다.",
)

LEFT_PAD = 12
COMP_W = 188
GAP_CR = 12
ROLE_W = 220
ROLE_GAP = 12
HEADER_Y, HEADER_H = 96, 48
ROW_Y0, ROW_H, ROW_STRIDE = 156, 38, 42

ROLES = [
    ("앱 계층 책임", "코드 · 파서 · 비즈니스 인가"),
    ("컨테이너 · 플랫폼 대응", "격리 · 설정 · 스캔 · 런타임"),
    ("남는 한계 · 보완", "단독 수단의 사각지대"),
]
ROLE_XS = [LEFT_PAD + COMP_W + GAP_CR + j * (ROLE_W + ROLE_GAP) for j in range(3)]  # 212, 444, 676

# 헤더 행
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
fit("OWASP 2017 리스크", 13, COMP_W - 16)
fit("A1~A10 위협 범주", 12, COMP_W - 16)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 20, "OWASP 2017 리스크", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 38, "A1~A10 위협 범주", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(ROLES):
    rx = ROLE_XS[j]
    fit(name, 14, ROLE_W - 16)
    fit(sub, 12, ROLE_W - 16)
    d.box(rx, HEADER_Y, ROLE_W, HEADER_H, PAPER2, INFO, 1.1, 6)
    d.t(rx + ROLE_W / 2, HEADER_Y + 20, name, 14, INK, kr(name), "middle", 600)
    d.t(rx + ROLE_W / 2, HEADER_Y + 38, sub, 12, MUTED, kr(sub), "middle")

# 데이터 행: (리스크명, [(값, 색, focal), ...])
ROWS = [
    ("인젝션", [
        ("매개변수화 쿼리 · 검증", INFO, False),
        ("고유 수단 없음", BAD, False),
        ("의존성 CVE만 보조 스캔", WARN, False),
    ]),
    ("XML 외부 엔티티", [
        ("외부 엔티티 비활성", INFO, False),
        ("고유 수단 없음", BAD, False),
        ("파서 CVE만 보조 스캔", WARN, False),
    ]),
    ("XSS", [
        ("출력 인코딩 · CSP 헤더", INFO, False),
        ("고유 수단 없음", BAD, False),
        ("브라우저 결함 · CVE 스캔", WARN, False),
    ]),
    ("인증 취약", [
        ("로그인 · 세션 필터", INFO, False),
        ("시크릿 전달 · mTLS", OK, False),
        ("게이트웨이 우회 점검", WARN, False),
    ]),
    ("민감정보 노출", [
        ("저장 · 전송 암호화", INFO, False),
        ("자격 분리 · 시크릿 스캔", OK, False),
        ("암호 알고리즘 수명", WARN, False),
    ]),
    ("접근 통제 취약", [
        ("사용자 권한 인가", INFO, False),
        ("비root · cap · seccomp", OK, False),
        ("폭발 반경만 축소", WARN, False),
    ]),
    ("보안 설정 오류", [
        ("Actuator · 오류 하드닝", INFO, False),
        ("CIS · CSPM · OPA", OK, False),
        ("프록시 · 클라우드 분담", WARN, False),
    ]),
    ("안전하지 않은 역직렬화", [
        ("입력 검증 · 허용 타입", INFO, False),
        ("전용 샌드박스 · 망 제한", OK, False),
        ("코드 결함 별도 수정", WARN, False),
    ]),
    ("알려진 취약점 컴포넌트", [
        ("버전 상향 · 도달성", INFO, False),
        ("이미지 스캔 · 재빌드", ACC, True),
        ("제로데이 · 자사 코드 미탐", WARN, False),
    ]),
    ("로깅 · 모니터링 부족", [
        ("로그인 · 업무 감사", INFO, False),
        ("이벤트 7종 · SIEM", OK, False),
        ("사후 경보 · 사전 차단 병행", WARN, False),
    ]),
]

for k, (comp, cells) in enumerate(ROWS):
    ry = ROW_Y0 + k * ROW_STRIDE
    fit(comp, 13, COMP_W - 20)
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LEFT_PAD + 12, ry + 24, comp, 13, INK, kr(comp), "start", 600)
    for j, (val, c, focal) in enumerate(cells):
        rx = ROLE_XS[j]
        fit(val, 12, ROLE_W - 16)
        if focal:
            d.o.append(f'<rect x="{rx}" y="{ry}" width="{ROLE_W}" height="{ROW_H}" rx="4" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
            d.t(rx + ROLE_W / 2, ry + 24, val, 12, ACC, kr(val), "middle", 600)
        else:
            d.tone(rx, ry, ROLE_W, ROW_H, c, 4, "14", 1.0)
            d.t(rx + ROLE_W / 2, ry + 24, val, 12, c, kr(val), "middle", 600)

d.legend(592, [
    ("앱 책임", INFO),
    ("컨테이너 대응", OK),
    ("고유 수단 없음", BAD),
    ("한계 · 보완", WARN),
    ("최우선 출발 (초점)", ACC),
])
d.save(str(ASSETS / "14-01.owasp-container-map.svg"))
print("ok 14-01 owasp-container-map")

# 타입 스펙: type-line — Bump chart 변형(3시점 순위 이동: 2017 → 2021 → 2025). OWASP Top 10 2017·2021·2025 공식 목록의 순위 상승·하락·개명·통합·신설을 추적한다. focal 은 2017 A9 취약 컴포넌트 → 2021 A06 → 2025 A03 소프트웨어 공급망 실패.
# 사실 출처: OWASP 공식 문서(2026-12-27 조회) — owasp.org/www-project-top-ten/2017/Top_10, owasp.org/Top10/2021/, owasp.org/Top10/2025/0x00_2025-Introduction/ 및 A01~A10 각 페이지.
# Layout conventions: W=920 H=652, 세 수직 축 AX1=260(2017)·AX2=460(2021)·AX3=660(2025), 순위 행 Y0=144 stride=44(1~10위 → y=144..540), 왼쪽 라벨 x=212 end·순위 x=248 end, 오른쪽 순위 x=672 start·라벨 x=708 start, 범례 y=600. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 652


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
            x += 38 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "LINE · BUMP · 14-01 §4",
    "OWASP Top 10 2017·2021·2025 순위와 항목 변화",
    "OWASP Top 10 2017년판, 2021년판, 2025년판(정식 발표) 세 시점의 1~10위 순위 이동과 통합·신설 흐름. "
    "접근 통제 취약은 5위→1위→1위, 보안 설정 오류는 6위→5위→2위로 상승했고, "
    "취약 컴포넌트는 9위→6위→3위 소프트웨어 공급망 실패로 확장·격상됐다.",
    lead="세 축 모두 1~10위 순위 눈금을 공유합니다. 2025년 A02 보안 설정과 A03 공급망이 최상위권에 올랐습니다.",
)

AX1, AX2, AX3 = 260, 460, 660
Y0, STRIDE = 144, 44


def ry(rank):
    return Y0 + (rank - 1) * STRIDE


# 세 시점 수직 축과 축 제목
for x, cap in ((AX1, "2017년판"), (AX2, "2021년판"), (AX3, "2025년판 (정식)")):
    d.line(x, 120, x, ry(10) + 16, RULE, 1.0)
    d.t(x, 108, cap, 13, MUTED, kr(cap), "middle", 600)

# 2017 (왼쪽)
LEFT_2017 = {
    1: "인젝션",
    2: "인증 취약",
    3: "민감정보 노출",
    4: "XML 외부 엔티티",
    5: "접근 통제 취약",
    6: "보안 설정 오류",
    7: "XSS",
    8: "안전하지 않은 역직렬화",
    9: "취약 컴포넌트",
    10: "로깅·모니터링 부족",
}

# 2025 (오른쪽): (이름, 보조 표기)
RIGHT_2025 = {
    1: ("접근 통제 취약", "SSRF 흡수"),
    2: ("보안 설정 오류", "XXE 포함"),
    3: ("소프트웨어 공급망 실패", "9→6→3 확장"),
    4: ("암호화 실패", "민감정보 개명"),
    5: ("인젝션", "XSS 포함"),
    6: ("안전하지 않은 설계", "2021 신설"),
    7: ("인증 실패", "식별·인증 개명"),
    8: ("소프트웨어·데이터 무결성", "역직렬화 포함"),
    9: ("보안 로깅·경보 실패", "경보 강조 개명"),
    10: ("예외 상황 오처리", "2025 신설"),
}

# 연결 구간: (x_a, r_a, x_b, r_b, color, focal, dash)
SEGMENTS = [
    # 2017 -> 2021 -> 2025 (이름 유지: OK)
    (AX1, 5, AX2, 1, OK, False, None),
    (AX2, 1, AX3, 1, OK, False, None),
    (AX1, 6, AX2, 5, OK, False, None),
    (AX2, 5, AX3, 2, OK, False, None),
    (AX1, 1, AX2, 3, OK, False, None),
    (AX2, 3, AX3, 5, OK, False, None),
    # 2017 -> 2021 -> 2025 (개명: WARN)
    (AX1, 3, AX2, 2, WARN, False, None),
    (AX2, 2, AX3, 4, WARN, False, None),
    (AX1, 2, AX2, 7, WARN, False, None),
    (AX2, 7, AX3, 7, WARN, False, None),
    (AX1, 10, AX2, 9, WARN, False, None),
    (AX2, 9, AX3, 9, WARN, False, None),
    # 통합 · 신설 (INFO)
    (AX1, 4, AX2, 5, INFO, False, "4 3"),   # XXE -> 2021 A05 보안 설정 오류
    (AX1, 7, AX2, 3, INFO, False, "4 3"),   # XSS -> 2021 A03 인젝션
    (AX1, 8, AX2, 8, INFO, False, "4 3"),   # 역직렬화 -> 2021 A08 무결성
    (AX2, 8, AX3, 8, INFO, False, None),    # 2021 A08 -> 2025 A08 무결성
    (AX2, 4, AX3, 6, INFO, False, None),    # 2021 A04 신규 -> 2025 A06 설계
    (AX2, 10, AX3, 1, INFO, False, "4 3"),  # 2021 A10 SSRF -> 2025 A01 흡수
    # 최대 상승 · 확장 (FOCAL: ACC) — 가장 위에 그려 가독성 확보
    (AX1, 9, AX2, 6, ACC, True, None),
    (AX2, 6, AX3, 3, ACC, True, None),
]

# 선 그리기 (dd-lint: line 은 대각선 허용)
for xa, ra, xb, rb, c, focal, dash in SEGMENTS:
    d.line(xa, ry(ra), xb, ry(rb), c, 2.6 if focal else 1.5, dash)

# 꼭짓점 점 그리기
DOTS = [
    (AX1, 1, OK, False), (AX1, 2, WARN, False), (AX1, 3, WARN, False),
    (AX1, 4, INFO, False), (AX1, 5, OK, False), (AX1, 6, OK, False),
    (AX1, 7, INFO, False), (AX1, 8, INFO, False), (AX1, 9, ACC, True), (AX1, 10, WARN, False),
    (AX2, 1, OK, False), (AX2, 2, WARN, False), (AX2, 3, OK, False),
    (AX2, 4, INFO, False), (AX2, 5, OK, False), (AX2, 6, ACC, True),
    (AX2, 7, WARN, False), (AX2, 8, INFO, False), (AX2, 9, WARN, False), (AX2, 10, INFO, False),
    (AX3, 1, OK, False), (AX3, 2, OK, False), (AX3, 3, ACC, True),
    (AX3, 4, WARN, False), (AX3, 5, OK, False), (AX3, 6, INFO, False),
    (AX3, 7, WARN, False), (AX3, 8, INFO, False), (AX3, 9, WARN, False), (AX3, 10, INFO, False),
]
for dx, rk, c, focal in DOTS:
    rad = 4.5 if focal else 3.2
    d.o.append(f'<circle cx="{dx}" cy="{ry(rk)}" r="{rad}" fill="{c}"/>')

# 2021 신규 진입(A10 SSRF) 축 하단 보조 표기 (선 밖 빈 공간)
d.t(AX2, ry(10) + 32, "2021 A10 SSRF → 2025 A01 흡수", 12, INFO, kr("2021 A10 SSRF → 2025 A01 흡수"), "middle")

# 왼쪽 2017 라벨
for rk, name in LEFT_2017.items():
    fit(name, 13, 200)
    is_f = (rk == 9)
    d.t(212, ry(rk) + 5, name, 13, ACC if is_f else INK, kr(name), "end", 600 if is_f else 500)
    d.t(248, ry(rk) + 4, f"A{rk}", 12, ACC if is_f else MUTED, MONO, "end", 600 if is_f else 400)

# 오른쪽 2025 라벨
RIGHT_COL = {1: OK, 2: OK, 3: ACC, 4: WARN, 5: OK, 6: INFO, 7: WARN, 8: INFO, 9: WARN, 10: INFO}
for rk, (name, tag) in RIGHT_2025.items():
    c = RIGHT_COL[rk]
    is_f = (rk == 3)
    fit(name, 13, 200)
    fit(tag, 12, 200)
    d.t(672, ry(rk) + 4, f"A{rk:02d}", 12, ACC if is_f else MUTED, MONO, "start", 600 if is_f else 400)
    d.t(708, ry(rk) - 1, name, 13, ACC if is_f else INK, kr(name), "start", 600 if is_f else 500)
    d.t(708, ry(rk) + 15, tag, 12, c, kr(tag), "start")

d.legend(600, [
    ("이름 유지", OK),
    ("개명", WARN),
    ("통합 · 신설", INFO),
    ("최대 상승 · 확장 (초점)", ACC),
])
d.save(str(ASSETS / "14-01.owasp-2017-vs-2025.svg"))
print("ok 14-01 owasp-2017-vs-2025")

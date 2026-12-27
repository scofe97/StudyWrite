# 타입 스펙: type-process — 14-01 전체 개념 지도. 앱·코드, 컨테이너·플랫폼, 관제·표준 세 레인에서 §1 앱 고유 경계 → §2 컨테이너 6대 대응(focal) → §3 이벤트 7종·SIEM·커널 차단 순으로 정리하고, 인과 화살표 없이 별도 열인 §4 우선순위 재점검(2025 개정·이미지 스캔 최우선)으로 마무리한다.
# 사실 출처: 노트 §1(OWASP Top 10:2017 기준 인젝션·XXE·XSS 앱 경계), §2(인증·민감정보·접근통제·보안설정·역직렬화·알려진 취약점 컴포넌트 6대 대응), §3(이벤트 7종·실패 기록·SIEM·커널 사전 차단), §4(OWASP 2017·2021·2025 개정·A02·A03 격상·이미지 스캔 최우선)
# Layout conventions: W=920 H=516, 레인 라벨 x=12..116(w=104), 3레인 y=144·248·352(h=92, stride=104), 4열 x=132·328·524·720(w=180, gap=16), §1→§2→§3 직각 단일 꺾임 화살표(노드 앞 z-order), §3과 §4 사이는 화살표 없이 점선 구분선(x=712), 범례 y=464. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 516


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
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "PROCESS · 14-01 OVERVIEW",
    "OWASP 웹 리스크 대응과 2025 우선순위 재점검 전체 지도",
    "14-01 전체 지도. 앱·코드, 컨테이너·플랫폼, 관제·표준 세 레인에서 1절 앱 고유 경계(인젝션·XXE·XSS), "
    "2절 컨테이너 6대 영역 대응(시크릿·mTLS·최소권한·CIS·샌드박스·이미지 스캔), "
    "3절 이벤트 7종·SIEM 경보·커널 사전 차단 순으로 2017 기준 대응을 정리하고, "
    "인과 화살표가 없는 별도 4절에서 OWASP 2025 개정 흐름을 대조해 우선순위를 재점검한다.",
    lead="1~3절에서 2017 기준 책임 경계·대응·관측을 정리하고, 4절에서 2025 개정 흐름으로 우선순위를 재점검합니다.",
)

# 레이아웃 상수 (4의 배수)
LX, LW = 12, 104
COLS = [132, 328, 524, 720]
CW = 180
LANES = [
    (["앱 · 코드"], 144),
    (["컨테이너", "플랫폼"], 248),
    (["관제 · 표준"], 352),
]
LH = 92
NODE_PAD = 8
NH = LH - NODE_PAD * 2  # 76

# 상단 시작 표지 + 4단계 헤더 (읽기 순서 번호 유지)
d.t(LX + LW / 2, 110, "시작: OWASP", 12, MUTED, kr("시작: OWASP"), "middle", 600)
d.t(LX + LW / 2, 128, "2017 10대 리스크", 12, MUTED, kr("2017 10대 리스크"), "middle")

STEPS = [
    ("1 · §1", "앱 고유 경계", BAD, False),
    ("2 · §2", "컨테이너 대응", ACC, True),
    ("3 · §3", "로깅 · 차단", WARN, False),
    ("4 · §4", "우선순위 점검", OK, False),
]
for j, (num, lab, c, focal) in enumerate(STEPS):
    cx = COLS[j] + CW / 2
    d.o.append(
        f'<rect x="{COLS[j]}" y="96" width="{CW}" height="36" rx="6" '
        f'fill="{c}1F" stroke="{c}" stroke-width="{1.4 if focal else 1.0}"/>'
    )
    fit(f"{num}  {lab}", 13, CW - 16)
    d.t(cx, 119, f"{num}  {lab}", 13, c, kr(lab), "middle", 600)

# 레인 배경·구분선 (노드와 화살표 아래)
for k, (llines, ly) in enumerate(LANES):
    if k % 2 == 0:
        d.o.append(f'<rect x="{LX + LW + 8}" y="{ly}" width="{W - (LX + LW + 24)}" height="{LH}" rx="4" fill="#F5F5F3" opacity="0.025"/>')
    d.box(LX, ly + 8, LW, LH - 16, PAPER2, RULE, 0.9, 6)
    if len(llines) == 1:
        fit(llines[0], 12, LW - 12)
        d.t(LX + LW / 2, ly + LH / 2 + 4, llines[0], 12, INK, kr(llines[0]), "middle", 600)
    else:
        for li, ltxt in enumerate(llines):
            fit(ltxt, 12, LW - 12)
            d.t(LX + LW / 2, ly + LH / 2 - 4 + li * 18, ltxt, 12, INK, kr(ltxt), "middle", 600)
    if k > 0:
        d.line(LX + LW + 8, ly - 6, W - 16, ly - 6, RULE, 0.8, "4 4")

# §3과 §4 사이의 수직 점선 구분선 (3→4 인과 화살표 없음: 별도 재점검 시각)
d.line(712, 96, 712, 444, RULE, 1.0, "4 4")

# 노드 좌표 계산
def nbox(col_i, lane_k):
    x = COLS[col_i]
    y = LANES[lane_k][1] + NODE_PAD
    return x, y, CW, NH

# 화살표 (노드보다 먼저 그린다 — z-order 규칙, 직각 단일 꺾임)
# 1) Step 0 (Lane 0) -> Step 1 (Lane 1)
x0, y0, w0, h0 = nbox(0, 0)
x1, y1, w1, h1 = nbox(1, 1)
d.arrow([(x0 + w0, y0 + h0 // 2), (x1 + w1 // 2, y0 + h0 // 2), (x1 + w1 // 2, y1)], ACC, "acc", 1.5)
d.t(x1 + w1 // 2, y0 + h0 // 2 - 12, "1→2 분리", 12, ACC, KR, "middle", 600)

# 2) Step 1 (Lane 1) -> Step 2 (Lane 2)
x2, y2, w2, h2 = nbox(2, 2)
d.arrow([(x1 + w1, y1 + h1 // 2), (x2 + w2 // 2, y1 + h1 // 2), (x2 + w2 // 2, y2)], ACC, "acc", 1.5)
d.t(x2 + w2 // 2, y1 + h1 // 2 - 12, "2→3 수집", 12, ACC, KR, "middle", 600)

# Step 3 (§4) 은 3절의 인과 결과가 아니라 별도 개정 대조·재점검이므로 3→4 화살표를 두지 않는다.

# 노드 그리기 (빈 셀은 비움)
NODES = [
    (0, 0, "인젝션 · XXE · XSS", "코드 검토 · WAF", "의존성만 스캔", BAD, False),
    (1, 1, "6대 영역 수단", "시크릿 · mTLS · 비root", "CIS · 격리 · 스캔", ACC, True),
    (2, 2, "이벤트 7종 · SIEM", "실패 기록 · 경보", "커널 사전 차단", WARN, False),
    (3, 1, "2025 A02·A03 격상", "이미지 스캔 최우선", "계층 방어 재점검", OK, False),
]

for col_i, lane_k, title, sub1, sub2, c, focal in NODES:
    x, y, w, h = nbox(col_i, lane_k)
    fit(title, 14, w - 16)
    fit(sub1, 12, w - 16)
    fit(sub2, 12, w - 16)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
    d.t(x + w / 2, y + 24, title, 14, c if focal else INK, kr(title), "middle", 600)
    d.t(x + w / 2, y + 46, sub1, 12, MUTED, kr(sub1), "middle")
    d.t(x + w / 2, y + 64, sub2, 12, MUTED, kr(sub2), "middle")

d.legend(464, [
    ("앱 단독 영역 (§1)", BAD),
    ("컨테이너 대응 핵심 (§2)", ACC),
    ("관측 · 차단 (§3)", WARN),
    ("§4 우선순위 재점검", OK),
])
d.save(str(ASSETS / "14-01.chapter-overview.svg"))
print("ok 14-01 chapter-overview")

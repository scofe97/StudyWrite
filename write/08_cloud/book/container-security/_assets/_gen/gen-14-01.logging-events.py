# 타입 스펙: type-data-flow — 앱·컨테이너 런타임·오케스트레이터·호스트 커널 네 계층과 계층 공통 이벤트 1~7이 노드 수집기를 거쳐 중앙 SIEM 경보로 모이는 비동기 경로(A1~A2)와, 호스트 커널 BPF LSM 훅이 SIEM을 기다리지 않고 실행 순간에 막아 차단 결과를 수집기로 보내는 동기 차단 경로(B1~B2). 계층 공통 7 실패한 동작이 focal.
# 사실 출처: 노트 §3(네 계층 + 계층 공통 이벤트 1~7·실패한 동작 정찰 신호·OWASP Top 10:2017 A10의 2016년 침해 식별 평균 191일 통계·SIEM 중앙 수집·호스트 커널 독립 런타임 사전 차단과 드리프트 방지)
# Layout conventions: W=920 H=564, 좌측 5행 라벨 x=12..124(w=112), 이벤트 박스 x=136..344(w=208), 수집 버스 x=376, 우측 2열 x=428(w=192)·x=684(w=212), 상단 통계 카드 y=140..200, 비동기 수집·경보 행 y=224..304(cy=264), 커널 동기 차단·사각지대 행 y=404..484, 범례 y=512. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 564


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
    W, H, "DATA-FLOW · 14-01 §3",
    "네 계층 이벤트 1~7의 SIEM 경보 경로와 커널 사전 차단 경로",
    "앱 계층, 컨테이너 런타임, 오케스트레이터, 호스트 커널과 계층 공통에서 발생하는 이벤트 1~7이 "
    "노드 수집기(A1)를 거쳐 SIEM 경보(A2)로 모이는 비동기 수집 경로와, "
    "호스트 커널 강제 계층이 SIEM을 기다리지 않고 실행 순간에 막아(B1) 차단 결과를 수집기로 보내는(B2) 독립 경로. "
    "OWASP Top 10:2017 A10의 2016년 침해 식별 평균 191일 통계와 실패한 동작 누락 시 정찰 사각지대를 함께 표시한다.",
    lead="A1~A2는 중앙 SIEM 경보 경로, B1~B2는 SIEM을 기다리지 않는 호스트 커널 사전 차단 경로입니다.",
)

# 상단 단계 헤더
HEADERS = [
    (136, 208, "이벤트 1~7", INFO),
    (428, 192, "노드 수집 · 차단", OK),
    (684, 212, "중앙 경보 · 사각지대", WARN),
]
d.t(68, 114, "실행 계층", 12, MUTED, KR, "middle", 600)
for hx, hw, htxt, hc in HEADERS:
    fit(htxt, 13, hw - 12)
    d.o.append(f'<rect x="{hx}" y="96" width="{hw}" height="28" rx="6" fill="{hc}1A" stroke="{hc}" stroke-width="1.0"/>')
    d.t(hx + hw / 2, 115, htxt, 13, hc, kr(htxt), "middle", 600)

# 왼쪽 4개 실행 계층 + 계층 공통 7 실패한 동작 (focal)
LX, LW = 12, 112
EV_X, EV_W = 136, 208
BUS_X = 376

# (layer, ev_title, ev_sub, y, h, focal, bus_y)
ROWS = [
    ("앱 계층", "로그인 · 업무 감사", "앱 인증 · 요청 기록", 140, 56, False, 168),
    ("컨테이너 런타임", "1 시작·종료 · 6 마운트", "이미지 신원 · 볼륨 경로", 204, 56, False, 232),
    ("오케스트레이터", "2 시크릿 · 3 권한 변경", "K8s 감사 · 저장소 접근", 268, 56, False, 296),
    ("계층 공통", "7 실패한 동작 (핵심)", "앱 · 오케스트레이터 · 커널", 332, 56, True, 360),
    ("호스트 커널", "4 페이로드 · 5 연결", "eBPF 관측 · BPF LSM 훅", 404, 80, False, 424),
]

A_MID = 264  # 노드 수집기·SIEM 수평 중심 (y=224..304)
B_Y = 460    # 호스트 커널 → 런타임 사전 차단 직통 수평선 (bus_y=424 아래 36px 분리)

# 연결선 및 화살표 (노드보다 먼저 그린다 — z-order 규칙)
for _, _, _, _, _, focal, by in ROWS:
    d.line(EV_X + EV_W, by, BUS_X, by, ACC if focal else INFO, 1.6 if focal else 1.2)
d.line(BUS_X, ROWS[0][6], BUS_X, ROWS[-1][6], INFO, 1.2)
d.line(BUS_X, A_MID, BUS_X, ROWS[3][6], ACC, 1.6)

# Path A: 비동기 중앙 수집 → SIEM 경보
d.arrow([(BUS_X, A_MID), (428, A_MID)], ACC, "acc", 1.6)
d.t(402, A_MID - 14, "A1", 12, ACC, MONO, "middle", 600)

d.arrow([(620, A_MID), (684, A_MID)], WARN, "warn", 1.6)
d.t(652, A_MID - 14, "A2", 12, WARN, MONO, "middle", 600)

# Path B: 호스트 커널 → 런타임 사전 차단 (SIEM 독립 동기 경로) + 차단 결과 로그 전달
d.arrow([(EV_X + EV_W, B_Y), (428, B_Y)], OK, "ok", 1.6)
d.t(386, B_Y - 14, "B1", 12, OK, MONO, "middle", 600)

d.arrow([(524, 404), (524, 304)], OK, "ok", 1.4, "4 3")
fit("B2 차단 결과 기록", 12, 140)
d.t(536, 360, "B2 차단 결과 기록", 12, OK, KR, "start", 600)

# 왼쪽 5행 라벨 + 이벤트 노드
for layer, ev_title, ev_sub, ly, lh, focal, _ in ROWS:
    fit(layer, 12, LW - 12)
    fit(ev_title, 13, EV_W - 16)
    fit(ev_sub, 12, EV_W - 16)
    d.box(LX, ly + 8, LW, lh - 16, PAPER2, ACC if focal else RULE, 1.2 if focal else 0.9, 6)
    d.t(LX + LW / 2, ly + lh / 2 + 4, layer, 12, ACC if focal else INK, kr(layer), "middle", 600)
    if focal:
        d.o.append(f'<rect x="{EV_X}" y="{ly}" width="{EV_W}" height="{lh}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.box(EV_X, ly, EV_W, lh, PAPER2, RULE, 0.9, 6)
    ty = ly + (24 if lh == 56 else 32)
    sy = ly + (44 if lh == 56 else 56)
    d.t(EV_X + 12, ty, ev_title, 13, ACC if focal else INK, kr(ev_title), "start", 600)
    d.t(EV_X + 12, sy, ev_sub, 12, ACC if focal else MUTED, kr(ev_sub), "start")

# 상단 통계 카드 (2016년 191일 — 원문 없는 인과 제거)
d.tone(428, 140, 468, 60, BAD, 6, "14", 1.1)
fit("침해 식별 지연 통계 (OWASP Top 10:2017 A10)", 13, 436)
fit("2016년 평균 191일 · 중앙 경보로 탐지 시간 단축", 12, 436)
d.t(444, 166, "침해 식별 지연 통계 (OWASP Top 10:2017 A10)", 13, INK, kr("침해 식별 지연 통계 (OWASP Top 10:2017 A10)"), "start", 600)
d.t(444, 186, "2016년 평균 191일 · 중앙 경보로 탐지 시간 단축", 12, MUTED, KR, "start")

# Path A 노드: 노드 수집기 → SIEM · 경보
d.tone(428, 224, 192, 80, INFO, 6, "14", 1.2)
fit("노드 수집기", 14, 176)
fit("에이전트 중앙 전송", 12, 176)
fit("로컬 휘발 방지", 12, 176)
d.t(524, 252, "노드 수집기", 14, INK, KR, "middle", 600)
d.t(524, 272, "에이전트 중앙 전송", 12, MUTED, KR, "middle")
d.t(524, 290, "로컬 휘발 방지", 12, MUTED, KR, "middle")

d.tone(684, 224, 212, 80, WARN, 6, "14", 1.2)
fit("SIEM · 경보", 14, 196)
fit("상관 분석 · 집계", 12, 196)
fit("실패 정찰 경보", 12, 196)
d.t(790, 252, "SIEM · 경보", 14, INK, kr("SIEM · 경보"), "middle", 600)
d.t(790, 272, "상관 분석 · 집계", 12, MUTED, KR, "middle")
d.t(790, 290, "실패 정찰 경보", 12, WARN, KR, "middle")

# Path B 노드: 런타임 사전 차단 (호스트 커널 직통, SIEM 독립)
d.tone(428, 404, 192, 80, OK, 6, "14", 1.2)
fit("런타임 사전 차단", 14, 176)
fit("커널 LSM 동기 거부", 12, 176)
fit("드리프트 방지 · 독립 차단", 12, 176)
d.t(524, 432, "런타임 사전 차단", 14, INK, KR, "middle", 600)
d.t(524, 452, "커널 LSM 동기 거부", 12, MUTED, KR, "middle")
d.t(524, 470, "드리프트 방지 · 독립 차단", 12, OK, KR, "middle")

# 우측 하단 사각지대 경고 카드
d.tone(684, 404, 212, 80, BAD, 6, "14", 1.1)
fit("성공 동작만 기록 시 사각지대", 13, 196)
fit("포트 · 파일 · 권한 정찰 누락", 12, 196)
fit("7 실패한 동작 수집 필수", 12, 196)
d.t(700, 432, "성공 동작만 기록 시 사각지대", 13, INK, KR, "start", 600)
d.t(700, 454, "포트 · 파일 · 권한 정찰 누락", 12, MUTED, KR, "start")
d.t(700, 472, "7 실패한 동작 수집 필수", 12, BAD, KR, "start")

d.legend(512, [
    ("수집 계층", INFO),
    ("실패 신호 (초점)", ACC),
    ("SIEM 경보", WARN),
    ("커널 사전 차단", OK),
    ("지연 · 사각지대", BAD),
])
d.save(str(ASSETS / "14-01.logging-events.svg"))
print("ok 14-01 logging-events")

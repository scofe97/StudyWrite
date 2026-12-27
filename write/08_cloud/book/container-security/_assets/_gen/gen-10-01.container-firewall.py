# 타입 스펙: type-architecture — 최종 사용자·상품 검색 컨테이너·상품 DB 로 이어지는 허용 경로(1·2)와 방화벽 경계에서 X로 끊기는 차단 경로(3a)·위반 보고 경로(3b)를 한 장에 놓는다. focal 은 방화벽 존 안의 검색 컨테이너.
# 사실 출처: 노트 §1(작은 구성 요소의 정상 동작 정의 · 상품 검색 컨테이너 · 상품 데이터베이스 · 결제 게이트웨이 차단 · 규칙 밖 연결 시도 보고)
# Layout conventions: W=920 H=496, 방화벽 존 x=288 y=100 w=320 h=196(하단 경계 y=296), 주 행 y=164 h=72, 하단 행 y=352 h=64, 범례 y=448. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 496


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
    W, H, "ARCHITECTURE · 10-01 §1",
    "상품 검색 컨테이너가 말할 상대는 둘뿐이고, 나머지는 경계에서 끊깁니다",
    "최종 사용자의 검색 요청(1)이 컨테이너 방화벽을 지나 상품 검색 컨테이너로 들어가고, "
    "검색 컨테이너는 상품 데이터베이스만 조회(2)한다. 결제 게이트웨이로 향하는 경로(3a)는 방화벽 경계에서 X로 차단되며, "
    "규칙 밖 연결 시도(3b)는 침해 조사 근거로 보고된다.",
    lead="컨테이너 방화벽은 승인된 목적지로만 트래픽이 흐르게 제한합니다.",
)

# 방화벽 존 — 검색 컨테이너를 감싼다
ZX, ZY, ZW, ZH = 288, 100, 320, 196
d.o.append(f'<rect x="{ZX}" y="{ZY}" width="{ZW}" height="{ZH}" rx="8" fill="none" stroke="{RULE}" stroke-width="1" stroke-dasharray="5 5"/>')
d.t(ZX + 16, ZY + 24, "컨테이너 방화벽", 13, INK, KR, "start", 600)
d.t(ZX + 16, ZY + 44, "네트워크 정책", 12, MUTED, KR, "start")

NH, NY = 72, 164
CY = NY + NH // 2  # 200
MID_X = 448
WALL_Y = ZY + ZH  # 296

# 화살표 (노드보다 먼저 — z-order)
d.arrow([(196, CY), (324, CY)], OK, "ok", 1.6)
d.arrow([(568, CY), (700, CY)], OK, "ok", 1.6)
d.t(242, CY - 12, "1 검색 요청", 12, OK, KR, "middle", 600)
d.t(656, CY - 12, "2 조회", 12, OK, KR, "middle", 600)

# 3a 차단: 검색 컨테이너에서 방화벽 경계(y=296)까지만 내려와 X로 끊김
d.line(MID_X, NY + NH + 4, MID_X, WALL_Y, BAD, 1.8, "5 4")
d.line(MID_X - 8, WALL_Y - 8, MID_X + 8, WALL_Y + 8, BAD, 2.4)
d.line(MID_X + 8, WALL_Y - 8, MID_X - 8, WALL_Y + 8, BAD, 2.4)
d.t(MID_X - 16, 324, "3a 경계 차단 · 이유 없음", 12, BAD, KR, "end", 600)

# 3b 위반 보고 (방화벽 존 -> 연결 시도 보고)
d.arrow([(ZX + ZW, 268), (800, 268), (800, 348)], WARN, "warn", 1.5, "5 4")
d.t(704, 256, "3b 위반 보고", 12, WARN, KR, "middle", 600)


def node(x, y, w, h, t1, t2, c=None, focal=False, dash=False):
    fit(t1, 14, w - 16)
    fit(t2, 13, w - 16)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    elif c:
        ds = ' stroke-dasharray="5 4"' if dash else ""
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}12" stroke="{c}" stroke-width="1.2"{ds}/>')
    else:
        d.box(x, y, w, h)
    d.t(x + w / 2, y + h / 2 - 4, t1, 14, ACC if focal else (c or INK), kr(t1), "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, t2, 13, MUTED, kr(t2), "middle")


node(24, NY, 172, NH, "최종 사용자", "시작: 검색 요청")
node(328, NY, 240, NH, "상품 검색 컨테이너", "마이크로서비스 단위", focal=True)
node(704, NY, 192, NH, "상품 데이터베이스", "승인 조회 대상")
node(328, 352, 240, 64, "결제 게이트웨이", "통신 이유 없음", c=BAD, dash=True)
node(704, 352, 192, 64, "연결 시도 보고", "침해 조사 근거", c=WARN)

d.legend(448, [("허용 경로", OK), ("차단 경로", BAD), ("위반 보고", WARN), ("정상 동작 단위 (초점)", ACC)])
d.save(str(ASSETS / "10-01.container-firewall.svg"))
print("ok 10-01 container-firewall")

# 타입 스펙: type-process — 배포 설계 점검에서 네 방어 축(멘탈 모델·통신 단위·심층 방어·웹 대응)을 병렬로 함께 짚고, 웹 10대 리스크 밖의 약점을 위협 모델과 19개 체크리스트로 재평가해 설계로 돌아가는 순환 지도. focal 은 심층 방어.
# 사실 출처: 노트 §1(네 방어 축 병렬 점검·08-01 gVisor·Kata·Firecracker·10-01 NetworkPolicy·mTLS·01-01 최소 권한과 심층 방어 원칙·2절 5계층 배치·14-01 OWASP Top 10·01-01 위협 모델·19개 체크리스트 순환)
# Layout conventions: W=920 H=640, 복귀 통로 x=24, 행 머리 x=44, 상단 병렬 바 x=112 w=792 y=96 h=32, 4열 x=112·316·520·724 w=180 stride=204(간격 24), 헤더 y=148 h=40, 슬롯 y=196 h=68 stride=76, 분기 버스 y=448, 하단 상자 y=472 h=60, 복귀 버스 y=556, 범례 y=596. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 640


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
            x += 32 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


BAR_X, BAR_Y, BAR_W, BAR_H = 112, 96, 792, 32
COL_X, COL_W, STRIDE = 112, 180, 204
HDR_Y, HDR_H = 148, 40
ROW_Y, ROW_H, ROW_STRIDE = 196, 68, 76
FOCAL = 2

d = D12(
    W, H, "PROCESS · 15-01 §1",
    "네 방어 축은 병렬로 점검하고 약점 재평가로 설계에 돌아갑니다",
    "배포 설계 점검에서 네 방어 축을 병렬로 확인한다. 멘탈 모델은 08-01 샌드박싱, 통신 단위는 10-01 네트워크 보안, "
    "심층 방어는 01-01 최소 권한·심층 방어 원칙과 2절 5계층 배치, 웹 대응은 14-01 OWASP Top 10으로 이어진다. "
    "웹 10대 리스크 밖의 약점은 01-01 위협 모델과 19개 체크리스트로 재평가한 뒤 네 방어 축 설계로 복귀한다.",
    lead="배포 설계에서 네 방어 축(A~D)을 병렬 점검하고, 웹 10대 리스크 밖 약점은 재평가해 설계로 순환합니다.",
)

# 상단 병렬 점검 진입 바 (축 A~D 가 순서가 아니라 병렬 관점임을 표시)
d.box(BAR_X, BAR_Y, BAR_W, BAR_H)
d.t(BAR_X + BAR_W // 2, BAR_Y + 20, "배포 설계 점검 — 네 방어 축 병렬 점검", 13, INK, KR, "middle", 600)

STAGES = [
    ("축 A", "멘탈 모델",
     ["커널 공유 경계와", "격리 한계 판단"],
     ["08-01 샌드박싱", "gVisor · Kata", "Firecracker"],
     ["격리 부족 시", "샌드박스 선택"]),
    ("축 B", "통신 단위",
     ["컨테이너 간·외부", "정상 경로 정의"],
     ["10-01 네트워크", "NetworkPolicy", "mTLS · 메시"],
     ["배포 단위이자", "보안 단위"]),
    ("축 C", "심층 방어",
     ["다중 경계로", "공격 연쇄 차단"],
     ["01-01 보안 원칙", "최소 권한·심층 방어", "2절 5계층 배치"],
     ["한 층 뚫려도", "다음 벽 유지"]),
    ("축 D", "웹 대응",
     ["웹 리스크별", "컨테이너 대응"],
     ["14-01 OWASP", "Top 10 매핑", "스캔 · 설정"],
     ["10개 목록은", "전부가 아님"]),
]
ROWS = ["핵심 판단", "대응 노트", "실무 의미"]

for r, name in enumerate(ROWS):
    d.t(44, ROW_Y + r * ROW_STRIDE + ROW_H // 2 + 4, name, 12, MUTED, KR, "start", 600)

for j, (axis_tag, title, got, chap, quip) in enumerate(STAGES):
    x = COL_X + j * STRIDE
    cx = x + COL_W // 2
    c = ACC if j == FOCAL else INFO

    # 상단 바에서 네 병렬 축으로 분배 (모든 화살표 16px 균일)
    d.arrow([(cx, BAR_Y + BAR_H), (cx, HDR_Y - 4)], SOFT, "soft", 1.2)

    fit(title, 14, COL_W - 56)
    d.tone(x, HDR_Y, COL_W, HDR_H, c, 6, "1F" if j == FOCAL else "14", 1.5 if j == FOCAL else 1.1)
    d.t(x + 12, HDR_Y + 25, axis_tag, 12, ACC if j == FOCAL else MUTED, KR, "start", 600)
    d.t(x + 52, HDR_Y + 26, title, 14, ACC if j == FOCAL else INK, KR, "start", 600)

    for r, lines in enumerate((got, chap, quip)):
        y = ROW_Y + r * ROW_STRIDE
        if j == FOCAL:
            d.tone(x, y, COL_W, ROW_H, ACC, 6, "0F", 1.0)
        else:
            d.box(x, y, COL_W, ROW_H)
        n = len(lines)
        y0 = y + ROW_H / 2 - (n - 1) * 9 + 4
        for k, ln in enumerate(lines):
            fit(ln, 13, COL_W - 16)
            head = r == 1 and k == 0
            d.t(cx, y0 + k * 18, ln, 13, MUTED if r == 1 and not head else INK,
                kr(ln), "middle", 600 if head else 400)

# 분기: 웹 대응(축 D) 아래에서 위협 모델과 19개 체크리스트로 연결
BUS_Y = 448
SX = COL_X + 3 * STRIDE + COL_W // 2  # 814
RX, RW = 112, 384
QX, QW = 520, 384
R_CX, Q_CX = RX + RW // 2, QX + QW // 2  # 304, 712
BOX_Y, BOX_H = 472, 60

d.line(SX, ROW_Y + 2 * ROW_STRIDE + ROW_H, SX, BUS_Y, WARN, 1.5)
d.line(R_CX, BUS_Y, SX, BUS_Y, WARN, 1.5)
d.arrow([(R_CX, BUS_Y), (R_CX, BOX_Y - 4)], WARN, "warn", 1.5)
d.arrow([(Q_CX, BUS_Y), (Q_CX, BOX_Y - 4)], WARN, "warn", 1.5)

d.t((R_CX + Q_CX) // 2, BUS_Y - 10, "웹 10대 리스크 밖의 약점", 12, WARN, KR, "middle", 600)

for x, w, t1, t2 in (
    (RX, RW, "01-01 컨테이너 위협 모델", "행위자·공격 벡터 재평가"),
    (QX, QW, "19개 보안 체크리스트", "환경별 취약 지점 가늠"),
):
    fit(t1, 14, w - 16)
    fit(t2, 13, w - 16)
    d.tone(x, BOX_Y, w, BOX_H, OK, 6, "14", 1.1)
    d.t(x + w // 2, BOX_Y + 24, t1, 14, INK, kr(t1), "middle", 600)
    d.t(x + w // 2, BOX_Y + 46, t2, 13, MUTED, kr(t2), "middle")

# 순환 복귀선: 재평가 결과를 좌측 통로(x=24)로 올려 배포 설계 점검 바에 되돌림
RET_Y = 556
d.line(R_CX, BOX_Y + BOX_H, R_CX, RET_Y, OK, 1.5)
d.line(Q_CX, BOX_Y + BOX_H, Q_CX, RET_Y, OK, 1.5)
d.arrow([(Q_CX, RET_Y), (24, RET_Y), (24, BAR_Y + BAR_H // 2), (BAR_X - 4, BAR_Y + BAR_H // 2)],
        OK, "ok", 1.5, dash="5 4")
d.t((R_CX + Q_CX) // 2, RET_Y + 20, "재평가 결과 반영 · 네 축 설계 순환", 12, OK, KR, "middle", 600)

d.legend(596, [
    ("방어 축 (병렬)", INFO),
    ("체크리스트 핵심 축", ACC),
    ("한계·재평가 분기", WARN),
    ("후속 점검·설계 순환", OK),
])
d.save(str(ASSETS / "15-01.book-arc.svg"))
print("ok 15-01 book-arc")

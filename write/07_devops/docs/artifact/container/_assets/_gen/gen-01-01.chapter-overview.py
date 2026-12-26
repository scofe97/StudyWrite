# 타입 스펙: type-process
# 01-01 컨테이너 안 빌드가 문제가 되는 이유 — 전체 지도
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, PAPER, KR, MONO, esc


class D13(D):
    """공용 dd.py 를 건드리지 않고 lead·chip·legend 한글 크기를 13px 로 올린다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def chip(s, cx, cy, txt, c=MUTED, size=13, pad=8):
        text_s = str(txt)
        is_kr = any("가" <= ch <= "힣" for ch in text_s)
        w = sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in text_s) + pad * 2
        s.o.append(
            f'<rect x="{cx - w / 2:.1f}" y="{cy - 12}" width="{w:.1f}" height="24" rx="4" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="0.9"/>'
        )
        s.t(cx, cy + 5, text_s, size, c, KR if is_kr else MONO)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            lw = sum(13 if "가" <= ch <= "힣" else 8.1 for ch in lab)
            x += int(lw) + 52


W, H = 960, 340

d = D13(
    W,
    H,
    "DEVOPS · CONTAINER · 01-01",
    "컨테이너 안 이미지 빌드 문제와 접근 방식 전체 지도",
    "데몬 부재에서 시작해 DooD·DinD 권한 위임, 쿠버네티스 정책·런타임 차단, 대안별 보안 조건 확인과 남는 RUN 격리 과제로 이어지는 전체 흐름",
    lead="데몬 부재(§1) → DooD·DinD 권한 위임(§2) → 쿠버네티스 차단(§2) → 대안 조건·RUN 과제(§3·§4)",
)

Y0 = 104
BOX_H = 160
CARD_W = 204
XS = [20, 256, 492, 728]

CARDS = [
    ("1. 데몬 부재 (§1)", "CLI·dockerd 분리", "Pod 안 데몬·소켓 단절", "데몬 위치 문제", BAD, False),
    ("2. 우회와 특권 (§2)", "DooD 소켓 공유", "DinD 특권 플래그", "호스트 root 위임", ACC, True),
    ("3. 클러스터 차단 (§2)", "PSS Baseline 차단", "노드 소켓 부재", "정책·런타임 차단", WARN, False),
    ("4. 대안·과제 (§3·4)", "대안별 보안 조건 확인", "남는 과제: RUN 격리", "데몬 없는 빌드", INFO, False),
]

# 화살표 먼저 (z-order)
MID_Y = Y0 + BOX_H // 2
for i in range(len(XS) - 1):
    x1 = XS[i] + CARD_W + 4
    x2 = XS[i + 1] - 4
    d.arrow([(x1, MID_Y), (x2, MID_Y)], MUTED, "ar", 1.4)

# 카드 4개
for x, (title, l1, l2, chip_txt, col, is_focal) in zip(XS, CARDS):
    cx = x + CARD_W // 2
    d.tone(x, Y0, CARD_W, BOX_H, col, 6, "14" if is_focal else "10", 1.4 if is_focal else 1.2)
    d.t(cx, Y0 + 28, title, 14, col, KR, "middle", 600)
    d.line(x + 20, Y0 + 44, x + CARD_W - 20, Y0 + 44, col if is_focal else RULE, 0.8)
    d.t(cx, Y0 + 74, l1, 13, INK, KR, "middle")
    d.t(cx, Y0 + 100, l2, 13, MUTED, KR, "middle")
    d.chip(cx, Y0 + 134, chip_txt, col, 13)

LEG_Y = Y0 + BOX_H + 28
d.legend(
    LEG_Y,
    [
        ("문제 제기", BAD),
        ("우회·특권", ACC),
        ("클러스터 제약", WARN),
        ("비교·다음 과제", INFO),
    ],
)

d.save("01-01.chapter-overview.svg")
print("ok gen-01-01.chapter-overview")

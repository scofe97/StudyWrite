# 타입 스펙: type-flowchart
# 07-04 §4 Jenkins 업그레이드 장애 시 롤백 범위와 forward-fix 판단 흐름
"""07-04 업그레이드 장애 시 롤백 범위와 forward-fix 판단 흐름 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.rollback-boundary.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    BAD,
    INFO,
    KR,
    MONO,
)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


class D2(D):
    """공용 dd.py 를 건드리지 않고 lead·범례 한글 13px 및 우측 정렬을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W = 960
CX = 232
DW, DH = 368, 76  # 마름모 x: 48..416
RX, RW, RH = 504, 432, 60  # 결과 카드 x: 504..936 (우측 여백 24, 범례선과 정렬)
START_Y = 100
START_H = 44
STRIDE = 112
Q_Y = [220, 332, 444, 556]
END_Y = 636
END_H = 60
LEG_Y = 724
H = LEG_Y + 48  # 772 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0


def draw_diamond(d, cx, cy, label):
    pts = f"{cx},{cy - DH // 2} {cx + DW // 2},{cy} {cx},{cy + DH // 2} {cx - DW // 2},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>')
    d.t(cx, cy + 5, label, 13, INK, KR, "middle", 600)


def draw_action(d, y, title, sub, color, focal=False):
    d.o.append(f'<rect x="{RX}" y="{y - RH // 2}" width="{RW}" height="{RH}" rx="6" fill="{PAPER}"/>')
    d.tone(RX, y - RH // 2, RW, RH, color, 6, "1C" if focal else "14", 1.5 if focal else 1.1)
    d.t(RX + 16, y - 5, title, 14, color, KR if is_kr(title) else MONO, "start", 600)
    d.t(RX + 16, y + 18, sub, 13, MUTED, KR if is_kr(sub) else MONO, "start", 400)


d = D2(
    W,
    H,
    "JENKINS · UPGRADE ROLLBACK BOUNDARY",
    "Jenkins 업그레이드 장애 시 롤백 범위와 forward-fix 판단 흐름",
    "업그레이드 중 또는 직후 장애가 발생했을 때 plugins/와 XML 변경 여부, 컷오버 후 신규 쓰기 누적 여부, "
    "플러그인 로딩만 되살리면 되는지 여부, Cold 스냅샷과 전체 JENKINS_HOME 백업 보유 여부에 따라 "
    "1a(1단계) 단순 이미지 복귀, 2a forward-fix(신규 쓰기 보존), 3a(2단계) 이미지+plugins/ 복원, "
    "4a(3단계) 전체 JENKINS_HOME 복원, 4b forward-fix(강제)로 분기하는 흐름도",
    lead="예는 오른쪽 조치로, 아니오는 아래 갈림길로 내려가며 Agent Java 21 은 유지합니다",
)

# 1. 시작 타원 (rx=20)
d.o.append(
    f'<rect x="{CX - 140}" y="{START_Y}" width="280" height="{START_H}" rx="20" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(CX, START_Y + 27, "시작: 업그레이드 장애 감지", 14, INK, KR, "middle", 600)
d.arrow([(CX, START_Y + START_H), (CX, Q_Y[0] - DH // 2 - 2)], SOFT, "soft", 1.3)

# 2. 네 갈림길 (마름모 -> 오른쪽 '예' / 아래 '아니오')
questions = [
    ("1 plugins/·XML 변경 전?", False),
    ("2 컷오버 후 신규 쓰기 누적?", True),
    ("3 플러그인 로딩만 되살리면 되나?", False),
    ("4 Cold 스냅샷·전체 백업 보유?", False),
]
outcomes = [
    ("1a (1단계) 이미지·WAR 단순 복귀", "상태 미변경 · 이전 태그·WAR 재기동", OK, False),
    ("2a forward-fix (신규 쓰기 보존)", "복원 시 신규 빌드·자격증명·Job 유실", ACC, True),
    ("3a (2단계) 이미지 + plugins/ 복원", "requiredCore 해소 · users/·legacyIds 흔적 남음", INFO, False),
    ("4a (3단계) Cold 스냅샷·전체 복원", "legacyIds·users/ 일괄 복귀 · Agent Java 21 유지", OK, False),
]

for i, (q_txt, is_focal) in enumerate(questions):
    y = Q_Y[i]
    r_col, r_mk = (ACC, "acc") if is_focal else (SOFT, "soft")
    d.arrow([(CX + DW // 2, y), (RX - 2, y)], r_col, r_mk, 1.5 if is_focal else 1.3)
    d.t((CX + DW // 2 + RX) // 2, y - 10, "예", 13, ACC if is_focal else MUTED, KR, "middle", 600 if is_focal else 400)

    nxt_y = Q_Y[i + 1] - DH // 2 - 2 if i < 3 else END_Y - 2
    d_col, d_mk = (BAD, "bad") if i == 3 else (SOFT, "soft")
    d.arrow([(CX, y + DH // 2), (CX, nxt_y)], d_col, d_mk, 1.4 if i == 3 else 1.3)
    d.t(CX + 14, y + DH // 2 + 24, "아니오", 13, BAD if i == 3 else MUTED, KR, "start", 600 if i == 3 else 400)

    draw_diamond(d, CX, y, q_txt)
    draw_action(d, y, *outcomes[i])

# 3. 최하단 종결 타원 (4b 롤백 불가 · 강제 forward-fix)
d.o.append(
    f'<rect x="{CX - 184}" y="{END_Y}" width="368" height="{END_H}" rx="20" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3"/>'
)
d.t(CX, END_Y + 25, "4b 롤백 불가 · forward-fix (강제)", 14, BAD, KR, "middle", 600)
d.t(CX, END_Y + 47, "사전 백업 없음 · 현재 코어 원인 수정", 13, MUTED, KR, "middle")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("안전 복원", OK),
        ("플러그인 세트 복원", INFO),
        ("forward-fix (보존)", ACC),
        ("롤백 불가 (강제)", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.rollback-boundary.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

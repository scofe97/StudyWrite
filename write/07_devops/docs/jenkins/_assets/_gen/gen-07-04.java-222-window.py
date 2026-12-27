# 타입 스펙: type-gantt
# 07-04 §1 Java 17·21·25 2+2+2 지원 중첩 막대와 LTS 경계 위 2창구 선전환 타임라인
"""07-04 Java 2+2+2 지원 중첩 구간과 2창구 선전환 타임라인 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-04.java-222-window.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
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
    """공용 dd.py 수정 없이 lead·범례 13px 및 내부 존 헤더를 적용한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def track_zone(self, x, y, w, h, label, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 14, y + 22, label, 13, c, KR if is_kr(label) else MONO, "start", 600)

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


W, H = 960, 540
assert W % 4 == 0 and H % 4 == 0

# 시간축 공식: 2022.0..2028.0 → x=188..932 (744px = 124px/년, 4의 배수 스냅)
X0 = 188
X_END = 932
PX_PER_YEAR = 124


def tx(year):
    return X0 + round((year - 2022.0) * PX_PER_YEAR / 4) * 4


# 1차 공식 문서 기준 LTS 마일스톤 좌표
X_426 = tx(2023.88)        # 2.426.1 (2023-11): Java 21 지원 시작 → 420
X_479 = tx(2024.80)        # 2.479.1 (2024-10): Java 17 필수 → 536
X_541 = tx(2026.06)        # 2.541.1 (2026-01): Java 25 지원 시작 → 692
X_555 = tx(2026.29)        # 2.555.1 (2026-04): Java 21 필수 · Java 17 은퇴 → 720
X_J17_START = tx(2022.46)  # 2.346.1 (2022-06) → 244
X_J21_EOL = tx(2027.71)    # 2027-09 예정 → 896

YEAR_Y = 100
MS_Y = 124
RULE_Y = 136
GRID_BOT = 468

d = D2(
    W,
    H,
    "JENKINS · JAVA 2+2+2 SUPPORT & TWO-WINDOW UPGRADE",
    "Java 2+2+2 지원 중첩 구간과 2창구 선전환 타임라인",
    "2022년부터 2028년까지 Java 17·21·25 의 Jenkins 지원 도입·최소 요구·은퇴 구간과 "
    "LTS 2.426.1·2.479.1·2.555.1 경계를 나란히 배치하고, Java 17·21 공존 다리 기간에서 "
    "창구 1(JVM 선전환)을 마친 뒤 창구 2(코어 점프)로 넘어가는 순서를 보이는 간트 차트",
    lead="2+2+2 정책의 공존 다리 기간(2.426.1~2.541.3) 덕분에 JVM 교체와 코어 점프를 별도 창구로 나눌 수 있습니다",
)

# 1. 시간축 헤더 (연도 줄 + LTS 경계 줄 분리 → 존 헤더와 겹침 0)
d.t(16, YEAR_Y, "연도", 13, MUTED, KR, "start", 600)
d.t(16, MS_Y, "LTS 경계", 13, INFO, KR, "start", 600)
d.line(16, RULE_Y, X_END, RULE_Y, RULE, 1.0)

for yr in range(2022, 2029):
    gx = tx(yr)
    d.t(gx, YEAR_Y, str(yr), 12, SOFT, MONO, "middle", 500)
    d.line(gx, RULE_Y + 2, gx, GRID_BOT, RULE, 0.8, "2 6")

milestones = [
    (X_426, "2.426.1", INFO),
    (X_479, "2.479.1", INFO),
    (X_555, "2.555.1", BAD),
]
for mx, mlbl, mcol in milestones:
    d.t(mx, MS_Y, mlbl, 11.5, mcol, MONO, "middle", 600)
    d.line(mx, RULE_Y + 2, mx, GRID_BOT, mcol, 1.2 if mcol == BAD else 1.0, "4 4")

# 2. 두 트랙 존 구획 (내부 헤더, 좌측 x=30..240)
Z1_Y, Z1_H = 148, 176  # 148..324
d.track_zone(16, Z1_Y, X_END - 16, Z1_H, "Java LTS 지원 구간 (2+2+2)")

Z2_Y, Z2_H = 336, 136  # 336..472
d.track_zone(16, Z2_Y, X_END - 16, Z2_H, "운영 2창구 분리 전략 · 다리 기간 활용")

BAR_H = 28


def draw_bar(x0, x1, y, label, col, focal=False, dash=None):
    w = x1 - x0
    d.o.append(f'<rect x="{x0}" y="{y}" width="{w}" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    op = "24" if focal else "18"
    sw = 1.6 if focal else 1.2
    d.o.append(
        f'<rect x="{x0}" y="{y}" width="{w}" height="{BAR_H}" rx="4" '
        f'fill="{col}{op}" stroke="{col}" stroke-width="{sw}"{ds}/>'
    )
    d.t(x0 + w // 2, y + 19, label, 13, INK, KR if is_kr(label) else MONO, "middle", 600)


# 3. 상단 트랙 3행: Java 17 / Java 21 / Java 25
R1_Y = 184
d.t(172, R1_Y + 19, "Java 17", 13, INK, MONO, "end", 600)
draw_bar(X_J17_START, X_479, R1_Y, "지원 도입 (2.346.1~)", INFO)
draw_bar(X_479 + 4, X_555 - 4, R1_Y, "최소 요구", OK)
draw_bar(X_555 + 4, X_555 + 116, R1_Y, "은퇴", BAD, dash="4 3")

R2_Y = 232
d.t(172, R2_Y + 19, "Java 21", 13, INK, MONO, "end", 600)
draw_bar(X_426, X_555 - 4, R2_Y, "지원 도입 · 다리 기간", INFO)
draw_bar(X_555 + 4, X_J21_EOL, R2_Y, "최소 요구 (~27.09)", OK)

R3_Y = 280
d.t(172, R3_Y + 19, "Java 25", 13, INK, MONO, "end", 600)
draw_bar(X_541, X_END - 8, R3_Y, "지원 도입 (2.541.1~)", INFO)

# 4. 하단 트랙 2행: 창구 1 (Focal ACC) -> 창구 2 (OK)
R4_Y = 372
R5_Y = 424

W1_X0, W1_X1 = X_426 + 24, X_555 - 24  # 444..696 (다리 기간 내부)
W2_X0, W2_X1 = X_555 + 4, X_END - 12   # 724..920 (2.555.1 이후)
mid_x = (W1_X1 + W2_X0) // 2  # 710
d.arrow(
    [(W1_X1, R4_Y + BAR_H // 2), (mid_x, R4_Y + BAR_H // 2), (mid_x, R5_Y + BAR_H // 2), (W2_X0 - 2, R5_Y + BAR_H // 2)],
    ACC,
    "acc",
    1.5,
)

d.t(172, R4_Y + 19, "1 창구 1 (구 LTS)", 13, ACC, KR, "end", 600)
draw_bar(W1_X0, W1_X1, R4_Y, "JVM 선전환 (Java 21)", ACC, focal=True)

d.t(172, R5_Y + 19, "2 창구 2 (새 LTS)", 13, OK, KR, "end", 600)
draw_bar(W2_X0, W2_X1, R5_Y, "코어·플러그인 점프", OK)

# 5. 범례 (하단 여유 24px >= 16px)
LEG_Y = 492
d.legend(
    LEG_Y,
    [
        ("지원 도입", INFO),
        ("최소 요구·코어 점프", OK),
        ("창구 1 JVM 선전환", ACC),
        ("Java 17 은퇴 경계", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-04.java-222-window.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

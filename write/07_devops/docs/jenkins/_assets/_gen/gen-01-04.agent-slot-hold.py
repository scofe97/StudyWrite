# 사실 출처: 01-04.정적·동적 Agent 와 Label.md 「4. agent 지시어와 슬롯 점유」 178~215행
# 타입 스펙: type-gantt
"""01-04 최상위 agent 선언과 stage docker reuseNode 설정별 Executor 슬롯 점유 구간 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-01-04.agent-slot-hold.py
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
    WARN,
    INFO,
    KR,
    MONO,
)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


class D2(D):
    """공용 dd.py 수정 없이 부제목·범례를 13px 한글로 렌더합니다."""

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


W, H = 960, 488
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "JENKINS · AGENT DIRECTIVE & EXECUTOR SLOTS",
    "agent 선언 위치와 reuseNode 별 Executor 슬롯 점유",
    "파이프라인 시간축 위에서 최상위 agent any 단독, 최상위 agent any 와 stage docker(reuseNode false·true), "
    "최상위 agent none 과 stage 별 agent 의 Executor 슬롯 점유 구간과 중첩 개수를 비교하는 간트 차트입니다.",
    lead="최상위 agent any 는 대기 구간도 점유하고, stage docker 기본값(reuseNode: false)은 2슬롯을 겹쳐 씁니다",
)

LP = 16
LW = 228
TX = 260
PW = 228  # 3 phases × 228 = 684 → x=260..944
P1_X, P2_X, P3_X = TX, TX + PW, TX + 2 * PW
TX_END = TX + 3 * PW  # 944

HDR_Y = 104
RULE_Y = 116
GRID_BOT = 424

# 시간축 헤더
d.t(LP + 10, HDR_Y, "파이프라인 구성", 13, MUTED, KR, "start", 600)
for px, label in (
    (P1_X, "Stage 1 · Build"),
    (P2_X, "대기 구간 (승인 · 전환)"),
    (P3_X, "Stage 2 · docker / Deploy"),
):
    d.t(px + PW // 2, HDR_Y, label, 13, INK, KR, "middle", 600)

d.line(LP, RULE_Y, TX_END, RULE_Y, RULE, 1.0)
for gx in (P1_X, P2_X, P3_X, TX_END):
    d.line(gx, RULE_Y + 2, gx, GRID_BOT, RULE, 0.8, "2 5")


def bar(x, y, w, h, label, col, focal=False, muted_empty=False):
    if muted_empty:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
            f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="4 4"/>'
        )
        d.t(x + w // 2, y + h // 2 + 5, label, 13, MUTED, KR, "middle", 400)
        return
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{PAPER}"/>')
    op = "24" if focal else "16"
    sw = 1.6 if focal else 1.1
    d.tone(x, y, w, h, col, 4, op, sw)
    tc = ACC if focal else INK
    d.t(x + w // 2, y + h // 2 + 5, label, 13, tc, KR if is_kr(label) else MONO, "middle", 600)


PAD = 4
BW = PW - 2 * PAD  # 220

# ── Row 1: 최상위 agent any 단독 (y=128..180) ────────────────────────────
R1_Y, R1_H = 128, 52
d.box(LP, R1_Y, LW, R1_H, PAPER2, RULE, 0.9, 4)
d.t(LP + 12, R1_Y + 22, "1 최상위 agent any", 13, INK, KR, "start", 600)
d.t(LP + 12, R1_Y + 41, "전역 노드 끝까지 점유", 13, MUTED, KR, "start")

bar(P1_X + PAD, R1_Y + 8, BW, 36, "슬롯 #1 · Build", INFO)
bar(P2_X + PAD, R1_Y + 8, BW, 36, "슬롯 #1 · 유휴 점유", WARN)
bar(P3_X + PAD, R1_Y + 8, BW, 36, "슬롯 #1 · Deploy", INFO)

# ── Row 2: agent any + stage docker (reuseNode: false — FOCAL) (y=192..284)
R2_Y, R2_H = 192, 92
d.box(LP, R2_Y, LW, R2_H, PAPER2, RULE, 0.9, 4)
d.t(LP + 12, R2_Y + 24, "2 any + stage docker", 13, ACC, KR, "start", 600)
d.t(LP + 12, R2_Y + 46, "reuseNode: false (기본)", 13, MUTED, KR, "start")
d.t(LP + 12, R2_Y + 70, "Stage 2 에서 2슬롯 중첩", 13, ACC, KR, "start", 600)

bar(P1_X + PAD, R2_Y + 8, BW, 32, "슬롯 #1 · 최상위", INFO)
bar(P2_X + PAD, R2_Y + 8, BW, 32, "슬롯 #1 · 유휴 점유", WARN)
bar(P3_X + PAD, R2_Y + 8, BW, 32, "슬롯 #1 · 유지 중", INFO)
bar(P3_X + PAD, R2_Y + 52, BW, 32, "슬롯 #2 · 새 슬롯 할당", ACC, focal=True)

# ── Row 3: agent any + stage docker (reuseNode: true) (y=296..348) ───────
R3_Y, R3_H = 296, 52
d.box(LP, R3_Y, LW, R3_H, PAPER2, RULE, 0.9, 4)
d.t(LP + 12, R3_Y + 22, "3 any + stage docker", 13, OK, KR, "start", 600)
d.t(LP + 12, R3_Y + 41, "reuseNode: true", 12, MUTED, MONO, "start")

bar(P1_X + PAD, R3_Y + 8, BW, 36, "슬롯 #1 · Build", INFO)
bar(P2_X + PAD, R3_Y + 8, BW, 36, "슬롯 #1 · 유휴 점유", WARN)
bar(P3_X + PAD, R3_Y + 8, BW, 36, "슬롯 #1 재사용 (1슬롯)", OK)

# ── Row 4: 최상위 agent none + stage 별 agent (y=360..412) ───────────────
R4_Y, R4_H = 360, 52
d.box(LP, R4_Y, LW, R4_H, PAPER2, RULE, 0.9, 4)
d.t(LP + 12, R4_Y + 22, "4 최상위 agent none", 13, OK, KR, "start", 600)
d.t(LP + 12, R4_Y + 41, "stage 별 agent 배정", 13, MUTED, KR, "start")

bar(P1_X + PAD, R4_Y + 8, BW, 36, "슬롯 #1 · Build", OK)
bar(P2_X + PAD, R4_Y + 8, BW, 36, "슬롯 미점유 (Flyweight)", MUTED, muted_empty=True)
bar(P3_X + PAD, R4_Y + 8, BW, 36, "슬롯 #2 · Deploy", OK)

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 440
d.legend(
    LEG_Y,
    [
        ("최상위 슬롯 점유", INFO),
        ("대기 중 슬롯 낭비", WARN),
        ("2슬롯 중첩 (기본값)", ACC),
        ("최소 점유 · 재사용", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-04.agent-slot-hold.svg"
d.save(str(out_path))
print("saved", out_path)

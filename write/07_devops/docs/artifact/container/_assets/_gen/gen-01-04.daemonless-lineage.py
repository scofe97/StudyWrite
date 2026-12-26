# 타입 스펙: type-timeline
# 01-04.daemonless-lineage — 격리·표준·빌더의 등장 계보
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO


class DL(D):
    """dd.py 를 수정하지 않고 13px 한글 리드·범례를 그리는 로컬 서브클래스."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w_lab = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 44 + w_lab


W, H = 1000, 512

d = DL(
    W, H,
    "CONTAINER · 01-04",
    "격리·표준·빌더의 등장 계보",
    "UNIX V7 chroot 에서 Linux namespace·cgroups, Docker 단일 데몬, OCI 표준 분리, Buildah 와 kaniko 공개, K8s dockershim 제거, kaniko 보관과 포크 전환까지의 계보 연표",
    lead="커널 격리, 단일 root 데몬, OCI 표준과 데몬 없는 빌더의 등장·전환 시점",
)

AXIS_Y = 264

# ── 좌측 레인 머리 ───────────────────────────────────────────────────
d.box(16, 132, 108, 56, PAPER2, INFO, 1.0, 6)
d.t(70, 156, "격리 · 표준", 13, INFO, KR, "middle", 600)
d.t(70, 176, "커널 · OCI", 13, MUTED, KR, "middle")

d.box(16, 336, 108, 56, PAPER2, OK, 1.0, 6)
d.t(70, 360, "런타임 · 빌더", 13, OK, KR, "middle", 600)
d.t(70, 380, "엔진 · CI", 13, MUTED, KR, "middle")

# ── 시간축 기준선 (축 단절 // 두 곳: V7→2.4.19, 2008→2013; 2013~2025 비례) ──
d.line(136, AXIS_Y, 184, AXIS_Y, MUTED, 1.6)
# 축 단절 1 (//)
d.line(188, AXIS_Y + 8, 194, AXIS_Y - 8, MUTED, 1.4)
d.line(196, AXIS_Y + 8, 202, AXIS_Y - 8, MUTED, 1.4)

d.line(208, AXIS_Y, 320, AXIS_Y, MUTED, 1.6)
# 축 단절 2 (//)
d.line(324, AXIS_Y + 8, 330, AXIS_Y - 8, MUTED, 1.4)
d.line(332, AXIS_Y + 8, 338, AXIS_Y - 8, MUTED, 1.4)

# 2013 ~ 2025 실선
d.line(344, AXIS_Y, 956, AXIS_Y, MUTED, 1.6)

# ── 사건 정의 ────────────────────────────────────────────────────────
# 상단 레인: 커널 격리와 OCI 표준
UPPER = [
    # (dot_x, card_x, card_y, card_w, color, date_txt, label_txt, label_fam)
    (160, 136, 92, 92, INFO, "UNIX V7", "chroot", MONO),
    (232, 176, 172, 112, INFO, "Linux 2.4.19", "mount ns", MONO),
    (304, 244, 92, 148, INFO, "2008.01 · 2.6.24", "cgroups · PID ns", MONO),
    (368, 316, 172, 132, INFO, "2013.02 · 3.8", "user ns 비특권", KR),
    (472, 424, 92, 100, INFO, "2015.06", "OCI 설립", KR),
    (564, 488, 172, 192, INFO, "2017.07", "OCI image·runtime 1.0", MONO),
    (732, 644, 92, 180, INFO, "2021.05", "OCI distribution 1.0", MONO),
]

# 하단 레인: 런타임·빌더·CI 변화
LOWER = [
    # (dot_x, card_x, card_y, card_w, color, date_txt, label_txt, label_fam, is_focal)
    (384, 288, 300, 204, WARN, "2013.03", "Docker v0.1 · root 데몬", KR, False),
    (552, 464, 380, 164, OK, "2017.06", "Buildah v0.1 공개", KR, False),
    (600, 568, 300, 128, OK, "2018.04", "kaniko 공개", KR, False),
    (776, 668, 380, 212, BAD, "2022.05", "K8s 1.24 dockershim 제거", KR, False),
    (908, 792, 300, 160, ACC, "2025.06", "kaniko 보관 · 포크", KR, True),
]

CARD_H = 56

# ── 지시선 먼저 (z-order) ─────────────────────────────────────────────
for dot_x, cx, cy, cw, c, _, _, _ in UPPER:
    d.line(dot_x, cy + CARD_H, dot_x, AXIS_Y - 5, c, 1.1)

for dot_x, cx, cy, cw, c, _, _, _, is_focal in LOWER:
    d.line(dot_x, AXIS_Y + (6 if is_focal else 5), dot_x, cy, c, 1.4 if is_focal else 1.1)

# ── 상단 카드 및 축 점 ────────────────────────────────────────────────
for dot_x, cx, cy, cw, c, dt, lb, lfam in UPPER:
    d.box(cx, cy, cw, CARD_H, PAPER2, c, 1.0, 6)
    d.o.append(f'<circle cx="{dot_x}" cy="{AXIS_Y}" r="4.5" fill="{c}" stroke="{PAPER}" stroke-width="1.2"/>')
    d.t(cx + cw // 2, cy + 22, dt, 13, c, MONO, "middle", 600)
    d.t(cx + cw // 2, cy + 44, lb, 13, INK, lfam, "middle")

# ── 하단 카드 및 축 점 ────────────────────────────────────────────────
for dot_x, cx, cy, cw, c, dt, lb, lfam, is_focal in LOWER:
    d.tone(cx, cy, cw, CARD_H, c, 6, "12" if is_focal else "10", 1.4 if is_focal else 1.1)
    r = "6" if is_focal else "4.5"
    sw = "1.5" if is_focal else "1.2"
    d.o.append(f'<circle cx="{dot_x}" cy="{AXIS_Y}" r="{r}" fill="{c}" stroke="{PAPER}" stroke-width="{sw}"/>')
    d.t(cx + cw // 2, cy + 22, dt, 13, c, MONO, "middle", 600)
    d.t(cx + cw // 2, cy + 44, lb, 13, INK, lfam, "middle", 600 if is_focal else 400)

# ── 범례 ────────────────────────────────────────────────────────────
LEG_Y = 464
d.legend(LEG_Y, [
    ("격리·표준", INFO),
    ("데몬 없는 빌더", OK),
    ("단일 root 데몬", WARN),
    ("dockershim 제거", BAD),
    ("보관·포크 전환", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-04.daemonless-lineage.svg")
d.save(out_path)
print("ok gen-01-04.daemonless-lineage")

# 사실 출처: 01-04.정적·동적 Agent 와 Label.md 「3. Label 은 관리자가 붙인 약속」 130~143행
# 타입 스펙: type-data-flow
"""01-04 라벨 칸 문자열이 이름표 집합이 되고 잡의 라벨 식과 맞는지 갈리는 흐름 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-01-04.label-parse.py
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
    OK,
    BAD,
    INFO,
    KR,
    MONO,
)


def fam(txt):
    return KR if any("가" <= c <= "힣" for c in txt) else MONO


class D2(D):
    """공용 dd.py 수정 없이 부제목과 범례를 13px 한글로 렌더합니다."""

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


W, H = 992, 420
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "JENKINS · LABEL PARSE",
    "라벨 칸 문자열이 이름표 집합이 되는 과정",
    "라벨 칸에 따옴표 없이 적은 team-a build 는 이름표 둘로 나뉘어 큐에 남고, "
    "큰따옴표로 묶으면 이름표 하나로 Executor 에 배정됩니다.",
    lead="같은 문자열도 큰따옴표 유무에 따라 이름표 집합이 갈립니다",
)

X0 = 16
CW, GAP = 172, 24
CH = 56
COLS = [X0 + i * (CW + GAP) for i in range(5)]  # 16, 212, 408, 604, 800 → right 972

# 열 머리
HY, HH = 92, 28
for x, title in zip(
    COLS, ["라벨 칸", "Label.parse", "이름표 집합", "잡 라벨 식 대조", "빌드"]
):
    d.box(x, HY, CW, HH, PAPER2, RULE, 1.0)
    d.t(x + CW // 2, HY + 19, title, 13, INK, fam(title), "middle", 600)


def track(y, name, col, rows):
    d.o.append(
        f'<rect x="{X0 - 4}" y="{y}" width="{W - 2 * (X0 - 4)}" height="104" rx="6" '
        f'fill="{PAPER2}" stroke="{RULE}" stroke-width="0.8"/>'
    )
    d.t(X0 + 8, y + 20, name, 13, col, KR, "start", 600)
    cy = y + 36
    for i, (l1, l2, c1, c2, stroke) in enumerate(rows):
        x = COLS[i]
        d.box(x, cy, CW, CH, PAPER, stroke, 1.2)
        f1 = fam(l1)
        f2 = fam(l2)
        s1 = 12 if f1 == MONO else 13
        s2 = 12 if f2 == MONO else 13
        d.t(x + CW // 2, cy + 23, l1, s1, c1, f1, "middle", 600 if c1 != INK else 500)
        d.t(x + CW // 2, cy + 44, l2, s2, c2, f2, "middle")
        if i < len(rows) - 1:
            last = i == len(rows) - 2
            mk = "bad" if (last and rows[-1][4] == BAD) else "ok" if last else "ar"
            ac = BAD if mk == "bad" else OK if mk == "ok" else MUTED
            d.arrow(
                [(x + CW + 2, cy + CH // 2), (COLS[i + 1] - 2, cy + CH // 2)],
                ac,
                mk,
                1.3,
            )


track(
    132,
    "따옴표 없음",
    BAD,
    [
        ("team-a build", "입력", INK, MUTED, INFO),
        ("공백 기준 분리", "토큰 2개", INK, MUTED, RULE),
        ("{team-a, build}", "이름표 2개", INK, MUTED, RULE),
        ('"team-a build"', "단일 이름표 불일치", INK, BAD, BAD),
        ("큐에 남음", "노드 정상 · Pod 미생성", BAD, MUTED, BAD),
    ],
)
track(
    248,
    "큰따옴표로 묶음",
    OK,
    [
        ('"team-a build"', "입력", INK, MUTED, INFO),
        ("따옴표 안은 묶음", "토큰 1개", INK, MUTED, RULE),
        ("{team-a build}", "이름표 1개", INK, MUTED, RULE),
        ('"team-a build"', "단일 이름표 일치", INK, OK, OK),
        ("Executor 배정", "맞는 노드로", OK, MUTED, OK),
    ],
)

d.legend(
    372,
    [
        ("라벨 칸 입력", INFO),
        ("일치 없음 · 큐 대기", BAD),
        ("일치 · 배정", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-04.label-parse.svg"
d.save(str(out_path))
print("saved", out_path)

# 타입 스펙: type-sequence — 클라이언트·레지스트리·이미지 관리자 3레인의 시간순 pull 시퀀스. 재태그 이전 :1.0 → A, 관리자 재태그 :1.0 → B, 재태그 이후 :1.0 → B vs @sha256:<digest A> → A(보존된 경우). 상단 띠는 레이어 blob→매니페스트·index→다이제스트(focal) 계산 경로.
# 사실 출처: 노트 §5(레이어 blob·매니페스트/index·SHA-256 다이제스트·가변 태그 재지정 전후 pull 1~7단계·이미지 A 보존 조건).
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 824


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class Seq12(Seq):
    """W=920 에서 kr-ratio 100% 와 한글 스택 준수를 위한 지역 Seq 서브클래스."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(s, names, y0=184, lane_w=212):
        s.LX = {}
        centers = [136, 460, 784]
        for (nm, sub), x in zip(names, centers):
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, kr(nm), "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, kr(sub), "middle")
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 12, c, kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, kr(sub), "middle")

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(12 if "가" <= ch <= "힣" else 7.6 for ch in txt) + 24
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="5" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
        s.t(x, y + 4, txt, 12, c, kr(txt), "middle", 600)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 48 + sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)


d = Seq12(
    W, H, "SEQUENCE · 06-01 §5",
    "재태그 뒤에는 같은 태그가 다른 이미지를 주고, 다이제스트만 불변입니다",
    "상단 띠는 레이어 blob에서 매니페스트·index를 거쳐 SHA-256 다이제스트가 계산되는 경로다. "
    "아래 시퀀스는 클라이언트가 pull app:1.0으로 이미지 A를 받은 뒤 관리자가 :1.0을 이미지 B로 재태그하면, "
    "이후 pull app:1.0은 이미지 B를 주지만 pull @sha256:<digest A>는 A가 보존된 경우 여전히 이미지 A를 돌려주는 1~7단계 흐름이다.",
    lead="번호 1~7은 본문 해설 순서와 일치합니다. 점선 화살표는 레지스트리 응답입니다.",
)

# 상단 띠: 다이제스트 도출 경로
NW, NH, SY = 220, 56, 100
SX = [28, 350, 672]
STRIP = [
    ("레이어 blob", "내용 해시로 중복 없이 저장", INFO, False),
    ("매니페스트 · index", "config + layer 목록", INFO, False),
    ("다이제스트 (불변)", "sha256:<원문 해시>", ACC, True),
]
for j, (title, sub, c, focal) in enumerate(STRIP):
    x = SX[j]
    fit(title, 13, NW - 16)
    fit(sub, 12, NW - 16)
    d.tone(x, SY, NW, NH, c, 6, "1A" if focal else "12", 1.5 if focal else 1.1)
    d.t(x + NW / 2, SY + 23, title, 13, c, kr(title), "middle", 600)
    d.t(x + NW / 2, SY + 44, sub, 12, MUTED, kr(sub), "middle")

for j, lab in enumerate(("집합", "SHA-256")):
    y = SY + NH / 2
    x1, x2 = SX[j] + NW, SX[j + 1]
    d.arrow([(x1 + 2, y), (x2 - 4, y)], SOFT, "soft", 1.3)
    d.t((x1 + x2) / 2, y - 10, lab, 12, MUTED, kr(lab), "middle", 600)

# 시퀀스 레인
d.lanes([("클라이언트", "docker pull"), ("레지스트리", "OCI registry"), ("이미지 관리자", "push · tag")], y0=184)
d.rails(756)
C, R, M = "클라이언트", "레지스트리", "이미지 관리자"


def phase_tag(y_top, txt):
    d.box(28, y_top, 96, 24, PAPER2, RULE, 0.9, 6)
    d.t(76, y_top + 16, txt, 12, MUTED, KR, "middle", 600)


# 구간 1: 재태그 이전
phase_tag(246, "재태그 이전")
d.msg(C, R, "1  pull app:1.0", 296, MUTED, "ar", sub="태그로 첫 요청")
d.state(R, ":1.0 → 이미지 A", 342, INFO)
d.msg(R, C, "2  sha256:<digest A>", 382, INFO, "info", dash="5 4", sub="이미지 A 반환")
d.msg(M, R, "3  tag :1.0 → B", 434, WARN, "warn", sub="패치본으로 재태그")
d.state(R, ":1.0 → 이미지 B", 480, WARN)

# 구간 구분선 (글자·배지와 12px 이상 분리해 text-line 완전 회피)
d.line(28, 508, 892, 508, RULE, 1.0, "4 6")

# 구간 2: 재태그 이후
phase_tag(520, "재태그 이후")
d.msg(C, R, "4  pull app:1.0", 572, MUTED, "ar", sub="같은 태그로 재요청")
d.msg(R, C, "5  sha256:<digest B>", 624, WARN, "warn", dash="5 4", sub="이미지 B (변경됨)")
d.msg(C, R, "6  pull @sha256:<digest A>", 676, OK, "ok", sub="다이제스트 고정 요청")
d.msg(R, C, "7  sha256:<digest A>", 728, OK, "ok", dash="5 4", sub="이미지 A (보존된 경우 불변)")

d.legend(776, [("다이제스트 기준 (핵심)", ACC), ("이미지 A · 구조", INFO), ("재태그 변경 (주의)", WARN), ("불변 고정 (안전)", OK)])
d.save(str(ASSETS / "06-01.tag-vs-digest.svg"))
print("ok 06-01 tag-vs-digest")

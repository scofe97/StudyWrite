# 타입 스펙: type-flowchart — 배포 전 스캔 단계에서 이미지 속 파일의 암호화 해시 지문을 기록하고, 런타임에 컨테이너 안 프로세스가 execve를 호출할 때마다 호스트 커널·노드 구획의 강제 도구가 지문을 대조한다. 이름이 productsearch로 같아도 스캔 지문과 일치하는 원본은 허용(4a), 지문이 다른 주입 파일은 permission denied로 거부(4b)하는 쌍 경로 흐름이다. focal 은 호스트 강제 도구의 지문 대조 노드.
# 사실 출처: 노트 §4(스캔 단계 파일 지문 기록·sha256 해시 예시·OverlayFS lowerdir vs upperdir·/tmp 주입·이름 위장 우회 불가·호스트 커널·노드 계층 분리·permission denied).
# Layout conventions: W=920 H=560, 상단 스캔 구역 x=16 w=664 y=92 h=116(박스 x=28·260·488, 화살표 58px·54px), 하단 좌측 컨테이너 구역 x=16 w=360 y=236 h=248(입력 x=28 w=336), 구역 간격 96px(화살표 120px, 라벨 3 execve 여백 확보), 하단 우측 호스트 커널·노드 구역 x=472 w=432 y=236 h=248(대조 x=488 w=176, 출력 x=736 w=156, 화살표 66px). 모든 좌표 4의 배수.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, ACC, OK, WARN, BAD, INFO, KR, MONO, RULE

W, H = 920, 560


class D12(D):
    """공용 dd.py 수정 없이 lead와 legend 한글을 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(40 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


def zone(x, y, w, h, label, anchor="start"):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="#F5F5F305" stroke="{RULE}" stroke-width="1" stroke-dasharray="6 5"/>'
    )
    tx = x + w - 16 if anchor == "end" else x + 16
    d.t(tx, y + 24, label, 12, MUTED, KR, anchor, 600)


d = D12(
    W, H, "FLOWCHART · 13-01 §4",
    "스캔 파일 지문이 런타임 실행의 허가증이 됩니다",
    "배포 전 스캐너가 이미지 속 productsearch 파일의 해시 지문(sha256:a1b2...)을 목록으로 남긴다. "
    "런타임에 컨테이너 안 프로세스가 execve를 호출하면 호스트 커널·노드 구획의 강제 도구가 파일 지문을 대조해 "
    "일치하는 원본은 허용하고, 같은 이름으로 위장한 주입 파일(sha256:9f0e...)은 permission denied로 막는다.",
    lead="시작: 배포 전 이미지 스캔 — 호스트 커널·노드에서 암호화 해시 지문으로 위장 주입을 가릅니다.",
)

# 구역: 스캔 단계 / 컨테이너 안 / 호스트 커널·노드 분리 (우측 구역 제목은 세로 화살표 x=576 회피를 위해 우측 정렬)
zone(16, 92, 664, 116, "스캔 단계 · 배포 전")
zone(16, 236, 360, 248, "런타임 · 컨테이너 안")
zone(472, 236, 432, 248, "런타임 · 호스트 커널 · 노드", anchor="end")

# 스캔 행 (1 → 2) — 화살표 길이 58px · 54px
SY, SH = 132, 60
d.arrow([(198, SY + 30), (256, SY + 30)], INFO, "info", 1.4)
d.t(227, SY + 20, "1 스캔", 12, INFO, KR, "middle", 600)
d.arrow([(430, SY + 30), (484, SY + 30)], INFO, "info", 1.4)
d.t(457, SY + 20, "2 기록", 12, INFO, KR, "middle", 600)

SCAN_BOXES = [
    (28, 168, "이미지 속 파일", "productsearch"),
    (260, 168, "이미지 스캐너", "해시 지문 계산"),
    (488, 176, "지문 기준 목록", "sha256:a1b2..."),
]
for bx, bw, t1, t2 in SCAN_BOXES:
    fit(t1, 14, bw - 24)
    fit(t2, 12, bw - 24)
    d.tone(bx, SY, bw, SH, INFO, 6, "14", 1.2)
    d.t(bx + 16, SY + 26, t1, 14, INK, kr(t1), "start", 600)
    d.t(bx + 16, SY + 48, t2, 12, MUTED, kr(t2), "start")

# 런타임 — 컨테이너 안 입력 2개 → 호스트 커널·노드 대조 노드 → 결과 2개
RA, RB, RH = 280, 384, 80
CXN, CW = 488, 176
d.arrow([(576, SY + SH + 2), (576, RA - 4)], INFO, "info", 1.5)
d.t(588, 224, "기준 전달", 12, INFO, KR, "start", 600)

d.tone(CXN, RA, CW, RB + RH - RA, ACC, 6, "1F", 1.5)
d.t(CXN + CW // 2, 344, "호스트 강제 도구", 14, ACC, KR, "middle", 600)
d.t(CXN + CW // 2, 372, "커널 · 노드에서", 12, MUTED, KR, "middle")
d.t(CXN + CW // 2, 400, "지문 대조", 14, INK, KR, "middle", 600)

FILES = [
    (RA, "원본 실행 파일", "productsearch · sha256:a1b2...", "이미지 층(lowerdir) · 지문 일치", OK),
    (RB, "주입 실행 파일", "productsearch · sha256:9f0e...", "쓰기 층(upperdir) · /tmp 위장", WARN),
]
for y, name, fname, note, nc in FILES:
    cy = y + RH // 2
    d.arrow([(366, cy), (CXN - 4, cy)], MUTED, "ar", 1.4)
    d.t(424, cy - 10, "3 execve", 12, MUTED, MONO, "middle", 600)
    d.box(28, y, 336, RH, "#161B22", RULE, 1.0)
    fit(name, 14, 304)
    fit(fname, 12, 304)
    fit(note, 12, 304)
    d.t(44, y + 26, name, 14, INK, kr(name), "start", 600)
    d.t(44, y + 48, fname, 12, MUTED, MONO, "start")
    d.t(44, y + 68, note, 12, nc, kr(note), "start", 600)

OUTS = [
    (RA, OK, "ok", "4a 일치", "지문 일치", "실행 허용", KR),
    (RB, BAD, "bad", "4b 불일치", "지문 불일치", "permission denied", MONO),
]
for y, c, mk, elab, t1, t2, f2 in OUTS:
    cy = y + RH // 2
    d.arrow([(CXN + CW + 2, cy), (732, cy)], c, mk, 1.5)
    d.t(698, cy - 10, elab, 12, c, kr(elab), "middle", 600)
    fit(t1, 14, 132)
    fit(t2, 12, 132)
    d.tone(736, y, 156, RH, c, 6, "14", 1.2)
    d.t(752, y + 34, t1, 14, c, KR, "start", 600)
    d.t(752, y + 58, t2, 12, MUTED if c == OK else INK, f2, "start")

d.legend(504, [
    ("스캔 단계", INFO),
    ("호스트 대조 (핵심)", ACC),
    ("지문 일치 허용", OK),
    ("이름 위장 주입", WARN),
    ("지문 불일치 거부", BAD),
])
d.save(str(ASSETS / "13-01.drift-prevention.svg"))
print("ok 13-01 drift-prevention")

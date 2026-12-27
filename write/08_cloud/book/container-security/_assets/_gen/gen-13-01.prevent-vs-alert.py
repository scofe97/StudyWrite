# 타입 스펙: type-flowchart — 이상 동작 탐지 뒤 "1 차단 가능?" 분기에서 예(2a 예방, focal)와 아니오(2b 경보 수신 → 3 다섯 처리 선택·대가 → 4 재생성 악순환 고리)로 갈린다.
# 사실 출처: 노트 §3(이상 동작 탐지·차단 가능 시 예방과 경보·로그 병행 최선·막지 못할 때 5대 딜레마: 컨테이너 자동 삭제·프로세스 종료·오케스트레이터 재생성·이전 버전 롤백·사람 조사·기동→탐지→종료→재생성 악순환).
# Layout conventions: W=920 H=700, 다이아몬드 w=192 h=76, 5열 w=168 stride 176(x=24부터), 모든 직선 화살표 28~56px(균일 비율). 모든 좌표 4의 배수.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, KR, MONO

W, H = 920, 700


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
            x += int(44 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "FLOWCHART · 13-01 §3",
    "차단 불가 도구의 경보는 다섯 처리 선택 모두 대가가 따릅니다",
    "이상 동작 탐지 후 1 차단 가능 여부를 가른다. 2a 예방(핵심)은 악성 실행만 막고 로그를 남긴다. "
    "2b 경보 수신 시 3 다섯 처리(자동 삭제·프로세스 종료·재생성·롤백·사람 조사)마다 대가가 따르며 재생성은 4 악순환에 빠진다.",
    lead="시작: 프로파일 밖 이상 동작 탐지 — 막으면서 감사 로그를 남기는 예방이 최선입니다.",
)

# 1행 — 탐지(oval) → 분기(diamond) → 2a 예방(focal)
d.arrow([(196, 152), (228, 152)], INFO, "info", 1.4)
d.arrow([(424, 152), (476, 152)], ACC, "acc", 1.6)
d.arrow([(328, 192), (328, 232)], WARN, "warn", 1.4)

d.tone(24, 128, 172, 48, INFO, 24, "14", 1.2)
d.t(110, 157, "시작: 이상 탐지", 13, INK, KR, "middle", 600)

d.o.append(f'<polygon points="232,152 328,114 424,152 328,190" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(328, 157, "1 차단 가능?", 13, INK, KR, "middle", 600)
d.t(450, 142, "2a 예", 12, ACC, KR, "middle", 600)
d.t(340, 218, "2b 아니오", 12, WARN, KR, "start", 600)

# 2a 예방 박스 (focal)
d.tone(480, 104, 416, 100, ACC, 6, "1F", 1.5)
d.t(496, 130, "2a 예방 (인라인 차단 · 최선)", 14, ACC, KR, "start", 600)
for i, txt in enumerate((
    "프로파일 밖 실행 파일 → 실행 전 거부",
    "정상 프로세스는 중단 없이 계속 동작",
    "차단과 함께 경보 · 불변 감사 로그 기록",
)):
    fit(txt, 12, 416 - 32)
    d.t(496, 154 + 20 * i, txt, 12, INK if i == 0 else MUTED, KR, "start", 600 if i == 0 else 400)

# 2b 경보 수신 띠
d.tone(24, 236, 872, 40, WARN, 6, "12", 1.1)
d.t(460, 261, "2b 경보 수신 · 3 사후 대응 선택 (다섯 딜레마)", 14, WARN, KR, "middle", 600)

CX = [24 + 176 * i for i in range(5)]  # 24, 200, 376, 552, 728
CW = 168
OPTS = [
    ("컨테이너 자동 삭제", ("사용자 서비스 중단", "포렌식 증거 삭제")),
    ("문제 프로세스 종료", ("인젝션 조종당한", "정상 프로세스 종료")),
    ("오케스트레이터 재생성", ("같은 공격 재수신", "→ 악순환 진입")),
    ("이전 버전 롤백", ("신규 배포 · 스키마", "롤백 불가 위험")),
    ("사람이 직접 조사", ("반응까지 지연 발생", "유출 · 확산 시간")),
]
OY, OH = 312, 48
PY, PH = 392, 72
for i, (opt, (p1, p2)) in enumerate(OPTS):
    x = CX[i]
    cx = x + CW // 2
    fit(opt, 13, CW - 16)
    fit(p1, 12, CW - 16)
    fit(p2, 12, CW - 16)
    loop = i == 2
    d.arrow([(cx, 278), (cx, OY - 4)], WARN, "warn", 1.4)
    d.tone(x, OY, CW, OH, WARN, 6, "14", 1.2)
    d.t(cx, OY + 29, opt, 13, INK, KR, "middle", 600)
    d.arrow([(cx, OY + OH + 2), (cx, PY - 4)], BAD, "bad", 1.4)
    d.tone(x, PY, CW, PH, BAD, 6, "14" if not loop else "1F", 1.1 if not loop else 1.8)
    d.t(cx, PY + 30, p1, 12, INK, kr(p1), "middle", 600)
    d.t(cx, PY + 52, p2, 12, BAD if loop else MUTED, kr(p2), "middle", 600 if loop else 400)

# 4 악순환 고리 — 세 번째 열에서 내려온다
SY, SH = 500, 116
d.arrow([(CX[2] + CW // 2, PY + PH + 2), (CX[2] + CW // 2, SY - 4)], BAD, "bad", 1.4)
d.tone(24, SY, 872, SH, BAD, 6, "0C", 1.4)
d.t(40, SY + 24, "4 재생성 악순환", 12, BAD, KR, "start", 600)
LOOP = ["컨테이너 기동", "이상 동작 탐지", "보안 도구 종료", "오케스트레이터 재생성"]
NX = [44 + 216 * i for i in range(4)]  # 44, 260, 476, 692
NW, NY, NH = 180, 540, 40
for i, txt in enumerate(LOOP):
    fit(txt, 13, NW - 16)
    d.tone(NX[i], NY, NW, NH, BAD, 6, "14", 1.1)
    d.t(NX[i] + NW // 2, NY + 25, txt, 13, INK, KR, "middle", 600)
    if i < 3:
        d.arrow([(NX[i] + NW + 2, NY + 20), (NX[i + 1] - 4, NY + 20)], BAD, "bad", 1.4)
d.arrow(
    [(NX[3] + NW // 2, NY + NH + 2), (NX[3] + NW // 2, 602), (NX[0] + NW // 2, 602), (NX[0] + NW // 2, NY + NH + 4)],
    BAD, "bad", 1.4,
)

d.legend(640, [("탐지 · 분기", INFO), ("예방 (핵심)", ACC), ("경보 대응 선택", WARN), ("부작용 · 악순환", BAD)])
d.save(str(ASSETS / "13-01.prevent-vs-alert.svg"))
print("ok 13-01 prevent-vs-alert")

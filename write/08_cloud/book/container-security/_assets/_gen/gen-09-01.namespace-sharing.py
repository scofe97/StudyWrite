# 타입 스펙: type-swimlane — 가로 레인 둘(호스트 공유 --pid=host · Pod 사이드카) × 단계 셋(1 공유 대상 · 2 받는 주체 · 3 결과/능력). A1→A2 경로는 호스트 전체 경계 안에서 타 컨테이너 sleep 조회와 kill -9 까지 열고, B1→B2 경로는 같은 Pod 경계 안에서 netns 기본 공유와 선택 PID 공유로 서비스 메시·관측·보안 기능을 맡는다. focal 은 호스트 PID namespace 통째 공유 칸.
# 사실 출처: 노트 §5(--pid=host · hostPID: true · sleep 1000 · ps | grep sleep · kill -9 <pid> · 사이드카 network namespace 기본 공유 · shareProcessNamespace: true 선택 PID 공유 · 서비스 메시 상호 TLS · 관측 로깅·추적·메트릭 · 보안 실행/연결 단속)
# Layout conventions: W=920, 레인 라벨 x=24 w140, 단계 열 x=180·440·656 w220·168·240, 머리 y=96 h=32, 레인1 y=140 h=152, 레인2 y=308 h=216, 호스트·Pod 점선 경계 테두리, 셀 h=58 stride 68. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, PAPER2, KR, MONO

W, H = 920, 600


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px로 상향."""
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


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "SWIMLANE · 09-01 §5",
    "호스트 공유와 Pod 사이드카 경계 (PID 예시)",
    "두 레인 모두 커널 namespace를 공유한다. 호스트 공유 레인(A1→A2)은 호스트 전체 경계 안에서 PID namespace를 받아 다른 컨테이너의 sleep 1000을 보고 kill -9로 종료한다. "
    "Pod 사이드카 레인(B1→B2)은 같은 Pod 경계 안에서 network namespace를 기본 공유하고 PID는 shareProcessNamespace: true일 때만 공유해 서비스 메시·관측·보안 기능을 맡는다.",
    lead="호스트 PID 전체를 열면 타 컨테이너 종료까지 가능하고, 사이드카는 같은 Pod 안으로 공유를 한정합니다.",
)

CX = [180, 440, 656]
CWS = [220, 168, 240]
CH = 58
LX, LW = 24, 140

for j, (num, name) in enumerate((("1", "공유 대상"), ("2", "받는 주체"), ("3", "결과 · 능력"))):
    d.box(CX[j], 96, CWS[j], 32, PAPER2)
    d.t(CX[j] + 14, 117, num, 12, SOFT, MONO, "start", 600)
    d.t(CX[j] + CWS[j] / 2 + 6, 117, name, 13, INK, KR, "middle", 600)

L1_Y, L1_H = 140, 152
L2_Y, L2_H = 308, 216

# 호스트 전체 경계 / 같은 Pod 경계 점선 테두리 (x=172..904)
d.o.append(f'<rect x="172" y="{L1_Y}" width="732" height="{L1_H}" rx="8" fill="none" stroke="{BAD}" stroke-opacity="0.45" stroke-width="1.0" stroke-dasharray="6 4"/>')
d.t(184, L1_Y + 20, "호스트 노드 전체 경계", 12, BAD, KR, "start", 600)

d.o.append(f'<rect x="172" y="{L2_Y}" width="732" height="{L2_H}" rx="8" fill="none" stroke="{OK}" stroke-opacity="0.45" stroke-width="1.0" stroke-dasharray="6 4"/>')
d.t(184, L2_Y + 20, "같은 Pod 경계", 12, OK, KR, "start", 600)

for y, h, name, sub1, sub2 in (
    (L1_Y, L1_H, "호스트 공유", "--pid=host", "hostPID: true"),
    (L2_Y, L2_H, "Pod 사이드카", "netns 기본 공유", "PID 선택 공유"),
):
    fit(name, 14, LW - 16)
    fit(sub1, 12, LW - 16)
    fit(sub2, 12, LW - 16)
    d.box(LX, y, LW, h)
    d.t(LX + 14, y + h / 2 - 14, name, 14, INK, KR, "start", 600)
    d.t(LX + 14, y + h / 2 + 8, sub1, 12, MUTED, kr(sub1), "start")
    d.t(LX + 14, y + h / 2 + 28, sub2, 12, MUTED, kr(sub2), "start")


def cell(j, y, title, sub, c=None, tmono=False, smono=False, focal=False, h=CH):
    x, w = CX[j], CWS[j]
    ts = 13 if tmono else 14
    fit(title, ts, w - 16)
    fit(sub, 12, w - 16)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    elif c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
    else:
        d.box(x, y, w, h)
    col = ACC if focal else (c or INK)
    d.t(x + w / 2, y + h / 2 - 4, title, ts, col, MONO if tmono else kr(title), "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, sub, 12, MUTED, MONO if smono else kr(sub), "middle")


def fan(y_src, ys, c, mk, tag):
    """열 2 → 열 3 : 직각 버스. y_src 는 열 2 셀의 중심 y."""
    bus = 634
    d.line(CX[1] + CWS[1] + 2, y_src, bus, y_src, c, 1.3)
    d.t((CX[1] + CWS[1] + bus) / 2, y_src - 12, tag, 12, c, MONO, "middle", 600)
    d.line(bus, min(ys), bus, max(ys), c, 1.3)
    for y in ys:
        d.arrow([(bus, y), (CX[2] - 4, y)], c, mk, 1.3)


# 레인 1: 호스트 공유 (A1 → A2)
a1, a2 = 152, 222
mid1 = L1_Y + L1_H / 2
cell(0, mid1 - CH / 2, "호스트 PID ns", "전체 프로세스 포함", focal=True)
cell(1, mid1 - CH / 2, "alpine", "--pid=host", tmono=True, smono=True)
cell(2, a1, "타 컨테이너 sleep", "ps | grep sleep", BAD, smono=True)
cell(2, a2, "타 프로세스 종료", "kill -9 <pid>", BAD, smono=True)
d.arrow([(CX[0] + CWS[0] + 2, mid1), (CX[1] - 4, mid1)], ACC, "acc", 1.4)
d.t((CX[0] + CWS[0] + CX[1]) / 2, mid1 - 12, "A1", 12, ACC, MONO, "middle", 600)
fan(mid1, [a1 + CH / 2, a2 + CH / 2], BAD, "bad", "A2")

# 레인 2: Pod 사이드카 (B1 → B2)
b = [320, 388, 456]
mid2 = L2_Y + L2_H / 2
cell(0, mid2 - CH / 2, "Pod 내 앱 ns", "netns 기본 · PID 선택")
cell(1, mid2 - CH / 2, "사이드카", "같은 Pod 한정")
cell(2, b[0], "서비스 메시", "네트워킹 · 상호 TLS", OK)
cell(2, b[1], "관측 에이전트", "로깅 · 추적 · 메트릭", OK)
cell(2, b[2], "보안 사이드카", "실행 · 연결 단속", OK)
d.arrow([(CX[0] + CWS[0] + 2, mid2), (CX[1] - 4, mid2)], MUTED, "ar", 1.4)
d.t((CX[0] + CWS[0] + CX[1]) / 2, mid2 - 12, "B1", 12, MUTED, MONO, "middle", 600)
fan(mid2, [y + CH / 2 for y in b], OK, "ok", "B2")

d.legend(548, [("호스트 통째 공유 (핵심)", ACC), ("격리 침해", BAD), ("의도된 Pod 기능", OK)])
d.save(str(ASSETS / "09-01.namespace-sharing.svg"))
print("ok 09-01 namespace-sharing")

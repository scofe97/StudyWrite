# 타입 스펙: type-flowchart — 실제 비밀값 DB_PASS=s3cr3t 이 주입 시점(빌드·실행) 분기를 지나 다섯 전달 경로와 판정(탈락·드묾·비권장·선호)으로 갈라지는 흐름. 분기 라벨을 선 위에 띄워 text-line advice 0건. focal 은 선호되는 5번 tmpfs 볼륨 마운트.
# 사실 출처: 노트 §2(다섯 경로 표, 경로 1·2 하드코딩·하위 레이어·재빌드, 경로 3 네트워크·X.509, 경로 4 크래시 덤프·inspect·순환 불가, 경로 5 tmpfs 마운트·noswap 전제·재시작 없는 순환)
# Layout conventions: W=920 H=604, 5열 CX=[108,284,460,636,812](폭 160 stride 176), 시작 타원 y=96, 분기 마름모 cx=372 cy=204, 경로 상자 y=304 h=68, 판정 상자 y=428 h=84, 범례 y=544. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, PAPER2, KR, MONO

W, H = 920, 604


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """공용 dd.py 수정 없이 lead와 legend 한글 크기를 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


d = D12(
    W, H, "FLOWCHART · 12-01 §2",
    "빌드 시점 둘은 탈락하고 실행 시점 파일 마운트가 선호됩니다",
    "DB_PASS=s3cr3t 전달 흐름. 주입 시점 분기에서 빌드 시점 경로 1(이미지 루트 FS 파일)과 경로 2(Dockerfile ENV)는 하드코딩과 재빌드 강제로 탈락한다. "
    "실행 시점 경로 3(네트워크)은 드물고 경로 4(docker run -e)는 크래시 덤프·inspect·순환 불가로 비권장되며 경로 5(호스트 tmpfs 볼륨 마운트, noswap 또는 스왑 비활성 전제)가 선호된다.",
    lead="시작: 비밀값 DB_PASS=s3cr3t 을 컨테이너에 주입할 시점과 통로를 고릅니다.",
)

BW, BH = 160, 68
CX = [108, 284, 460, 636, 812]
RY, VY, VH = 304, 428, 84

# 시작 타원과 분기 마름모
d.tone(236, 96, 272, 36, SOFT, 18, "12", 1.2)
fit("시작: DB_PASS=s3cr3t 전달", 13, 256)
d.t(372, 119, "시작: DB_PASS=s3cr3t 전달", 13, INK, KR, "middle", 600)
d.arrow([(372, 134), (372, 158)], SOFT, "soft", 1.4)

pts = "372,160 460,204 372,248 284,204"
d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.3"/>')
d.t(372, 209, "1 주입 시점은?", 13, INK, KR, "middle", 600)

# 빌드 분기(왼쪽)와 버스 — 라벨을 y=192로 선(y=204) 위에 분리해 text-line 회피
d.line(282, 204, 196, 204, SOFT, 1.3)
d.line(196, 204, 196, 272, SOFT, 1.3)
d.line(CX[0], 272, CX[1], 272, SOFT, 1.3)
d.t(236, 192, "2a 빌드", 12, MUTED, KR, "middle", 600)

# 실행 분기(오른쪽)와 버스 — 라벨을 y=192로 선(y=204) 위에 분리
d.line(462, 204, 636, 204, SOFT, 1.3)
d.line(636, 204, 636, 272, SOFT, 1.3)
d.line(CX[2], 272, CX[4], 272, SOFT, 1.3)
d.t(548, 192, "2b 실행", 12, MUTED, KR, "middle", 600)

for cx in CX:
    d.arrow([(cx, 272), (cx, RY - 2)], SOFT, "soft", 1.4)

# 경로 상자 5개
ROUTES = [
    ("1 · 파일", "이미지 루트 FS", False),
    ("2 · 환경 변수", "Dockerfile ENV", False),
    ("3 · 네트워크", "앱 직접 수신", False),
    ("4 · 환경 변수", "docker run -e", False),
    ("5 · 볼륨 마운트", "호스트 tmpfs", True),
]
for cx, (title, sub, focal) in zip(CX, ROUTES):
    x = cx - BW // 2
    fit(title, 14, BW - 16)
    fit(sub, 12, BW - 16)
    if focal:
        d.tone(x, RY, BW, BH, ACC, 6, "1F", 1.6)
        tcol = ACC
    else:
        d.box(x, RY, BW, BH)
        tcol = INK
    d.t(cx, RY + 28, title, 14, tcol, kr(title), "middle", 600)
    d.t(cx, RY + 50, sub, 12, MUTED, kr(sub), "middle")

# 판정 화살표 (1·2 합류점 dot + 3·4·5 직선)
for cx in CX[:2]:
    d.line(cx, RY + BH + 2, cx, 396, BAD, 1.5)
d.line(CX[0], 396, CX[1], 396, BAD, 1.5)
d.o.append(f'<circle cx="196" cy="396" r="4" fill="{BAD}"/>')
d.arrow([(196, 396), (196, VY - 2)], BAD, "bad", 1.5)

for cx, c, m in ((CX[2], WARN, "warn"), (CX[3], WARN, "warn"), (CX[4], OK, "ok")):
    d.arrow([(cx, RY + BH + 2), (cx, VY - 2)], c, m, 1.5)


def verdict(cx, w, c, title, sub1, sub2):
    fit(title, 14, w - 16)
    fit(sub1, 12, w - 16)
    fit(sub2, 12, w - 16)
    d.tone(cx - w // 2, VY, w, VH, c, 6, "14", 1.2)
    d.t(cx, VY + 28, title, 14, c, kr(title), "middle", 600)
    d.t(cx, VY + 50, sub1, 12, MUTED, kr(sub1), "middle")
    d.t(cx, VY + 70, sub2, 12, MUTED, kr(sub2), "middle")


verdict(196, 252, BAD, "탈락 · 하드코딩", "소스·레이어 전원 열람", "재빌드 없이 변경 불가")
verdict(CX[2], BW, WARN, "드묾 · 코드 필요", "앱 호출 로직 필요", "X.509 인증서 필요")
verdict(CX[3], BW, WARN, "비권장 · 고정", "크래시 덤프·inspect", "실행 중 순환 불가")
verdict(CX[4], BW, OK, "선호 · 메모리", "메모리(noswap 전제)", "재시작 없는 순환")

d.legend(544, [("탈락", BAD), ("드묾 · 비권장", WARN), ("선호", OK), ("권장 경로 (초점)", ACC)])
d.save(str(ASSETS / "12-01.five-routes.svg"))
print("ok 12-01 five-routes")

# 타입 스펙: type-flowchart — 비root vagrant 가 친 docker run 이 비root UID 지정 여부와 user namespace 여부 두 판단을 지나 호스트 UID 로 끝나는 길. 기본 경로는 호스트 root 로 막다른 길이다. focal 은 호스트 root.
# 사실 출처: 노트 §1(whoami vagrant · docker run -it alpine sh · 안쪽 root · ps -fC sleep 의 root 30619 30557 · root 로 도는 Docker 데몬 대리 생성 · --user 5000 · USER · userns 호스트 비root 매핑)
# Layout conventions: W=920, 1행 cy=180(시작 타원 · 마름모 둘 · 상자 · 종료 타원), 2행 y=300 h=84(Yes/No 아래 출구), 마름모 w128 h88, 모든 좌표 4의 배수. 판단 출구 라벨과 순서 번호(1~4b) 표기.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, PAPER2, KR, MONO

W, H = 920, 468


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
    W, H, "FLOWCHART · 09-01 §1",
    "비root 실행이 호스트 root로 이어지는 두 분기",
    "비root 사용자 vagrant가 docker run -it alpine sh를 실행하면 root로 도는 Docker 데몬이 컨테이너를 대신 만든다. "
    "비root UID(--user·USER)를 지정하면 호스트 UID 5000으로, user namespace가 있으면 호스트 비root(userns)로 매핑된다. 둘 다 없으면 ps -fC sleep에 root가 찍힌다.",
    lead="비root UID 지정과 user namespace 두 분기를 모두 지나치면 호스트에서 root로 끝납니다.",
)

CY, SH, DW = 180, 88, 64  # 1행 중심 y, 마름모 높이, 반폭


def oval(x, w, y, h, title, sub, c=None, tmono=False, smono=False, focal=False, sub2=None):
    ts = 13 if tmono else 14
    fit(title, ts, w - 16)
    fit(sub, 12, w - 16)
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    elif c:
        d.tone(x, y, w, h, c, 20, "14", 1.1)
    else:
        d.box(x, y, w, h, PAPER2, MUTED, 1.2, 20)
    col = ACC if focal else (c or INK)
    ty = y + h / 2 - (16 if sub2 else 4)
    d.t(x + w / 2, ty, title, ts, col, MONO if tmono else kr(title), "middle", 600)
    d.t(x + w / 2, ty + 20, sub, 12, MUTED, MONO if smono else kr(sub), "middle")
    if sub2:
        fit(sub2, 12, w - 16)
        d.t(x + w / 2, ty + 40, sub2, 12, MUTED, MONO, "middle")


def diamond(cx, cy, l1, l2, mono=False):
    pts = f"{cx} {cy - SH // 2} {cx + DW} {cy} {cx} {cy + SH // 2} {cx - DW} {cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.2"/>')
    f = MONO if mono else KR
    sz = 12 if mono else 13
    fit(l1, sz, 84)
    fit(l2, sz, 84)
    d.t(cx, cy - 3, l1, sz, INK, f, "middle", 600)
    d.t(cx, cy + 13, l2, sz, INK, f, "middle", 600)


def step(x, w, y, h, title, sub, tmono=False, smono=False):
    fit(title, 14, w - 16)
    fit(sub, 12, w - 16)
    d.box(x, y, w, h, PAPER2, MUTED, 1.0, 6)
    d.t(x + w / 2, y + h / 2 - 4, title, 14, INK, MONO if tmono else kr(title), "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, sub, 12, MUTED, MONO if smono else kr(sub), "middle")


# 1행 x (W=920): 시작 타원 16..196, D1 308(244..372), 상자 424..556, D2 668(604..732), 종료 타원 780..904
S_X, S_W = 16, 180
D1, B_X, B_W, D2 = 308, 424, 132, 668
OK2_X, OK2_W = 780, 124

# 1행 연결선 + 번호·분기 라벨 (선에서 12px 이상 위로)
d.arrow([(S_X + S_W + 2, CY), (D1 - DW - 4, CY)], MUTED, "ar", 1.4)
d.arrow([(D1 + DW + 2, CY), (B_X - 4, CY)], MUTED, "ar", 1.4)
d.arrow([(B_X + B_W + 2, CY), (D2 - DW - 4, CY)], MUTED, "ar", 1.4)
d.arrow([(D2 + DW + 2, CY), (OK2_X - 4, CY)], OK, "ok", 1.4)

d.t((S_X + S_W + D1 - DW) / 2, CY - 12, "1", 12, MUTED, MONO, "middle", 600)
d.t((D1 + DW + B_X) / 2, CY - 12, "2a 없음", 12, MUTED, KR, "middle")
d.t((B_X + B_W + D2 - DW) / 2, CY - 12, "3", 12, MUTED, MONO, "middle", 600)
d.t((D2 + DW + OK2_X) / 2, CY - 12, "4a 있음", 12, OK, KR, "middle")

# 2행 연결선 (y=300, h=84)
R2_Y, R2_H = 300, 84
d.arrow([(D1, CY + SH // 2 + 2), (D1, R2_Y - 4)], OK, "ok", 1.4)
d.arrow([(D2, CY + SH // 2 + 2), (D2, R2_Y - 4)], ACC, "acc", 1.6)
d.t(D1 + 10, 266, "2b 지정", 12, OK, KR, "start")
d.t(D2 + 10, 266, "4b 없음", 12, ACC, KR, "start")

# 시작 타원 → Docker 데몬 점선 연결 (중복 1 제거)
d.line(S_X + S_W // 2, CY + 34, S_X + S_W // 2, R2_Y, SOFT, 1.2, "4 4")
d.t(S_X + S_W // 2 + 10, 266, "대리 실행", 12, MUTED, KR, "start")

# 도형 배치
oval(S_X, S_W, CY - 34, 68, "시작: docker run", "whoami: vagrant", smono=True)
diamond(D1, CY, "비root", "UID 지정?")
step(B_X, B_W, CY - 34, 68, "컨테이너 root", "whoami: root", smono=True)
diamond(D2, CY, "user", "namespace?", mono=True)
oval(OK2_X, OK2_W, CY - 34, 68, "호스트 비root", "userns 매핑", OK)

step(S_X, S_W, R2_Y, R2_H, "Docker 데몬", "호스트 root로 생성")
oval(220, 176, R2_Y, R2_H, "호스트 UID 5000", "--user 5000 · USER", OK, smono=True)
oval(556, 224, R2_Y, R2_H, "호스트 root", "ps -fC sleep", focal=True, smono=True, sub2="root 30619 30557")

d.legend(412, [("호스트 root (위험)", ACC), ("호스트 비root (안전)", OK)])
d.save(str(ASSETS / "09-01.root-by-default.svg"))
print("ok 09-01 root-by-default")

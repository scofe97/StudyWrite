# 타입 스펙: type-sequence — 공개키로 잠그면 개인키로 풀고, 개인키로 서명하면 공개키로 검증하는 비대칭 키 쌍의 반대 방향 흐름. 참여자 둘(개인키 소유자·통신 상대), 단계 1~4와 암호화·서명 프레임 둘, 중앙 방향 반전 표지(초점).
# 사실 출처: 노트 §2(개인키 선 생성 후 공개키 유도, 공개키 자유 배포·개인키 비공개, 암호화는 상대→소유자·서명은 소유자→상대로 반대 방향)
# Layout conventions: W=920 H=664, lane_w=220(cx=180·740), 프레임 FX0=32 FX1=888, 단계 1~4 y=204·260·348·524, 상태 y=392·568, 초점 배지 y=446, 범례 y=612. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, esc, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


class Seq12(Seq):
    """공용 dd.py 수정 없이 lead·legend·라벨을 12~14px 한글 스택으로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(s, names, y0=116, lane_w=220, margin=70):
        s.LX = {}
        n = len(names)
        span = (s.w - 2 * margin) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = margin + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, kr(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 13, c, kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, kr(sub))

    def selfmsg(s, a, label, y, c=MUTED, mk="ar", sub=None):
        x = s.LX[a]
        s.path(f"M {x + 10} {y - 10} L {x + 58} {y - 10} L {x + 58} {y + 10} L {x + 13} {y + 10}", c, 1.4, m=mk)
        s.t(x + 72, y - 4, label, 13, c, kr(label), "start", 600)
        if sub:
            s.t(x + 72, y + 16, sub, 12, MUTED, kr(sub), "start")

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(12 if "가" <= ch <= "힣" else 7.4 for ch in txt) + 24
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}"/>')
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 4, txt, 12, c, kr(txt), "middle", 600)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(42 + w_lab)


W, H = 920, 664
d = Seq12(
    W, H, "SEQUENCE · 11-01 §2",
    "암호화와 서명은 같은 키 쌍을 반대 방향으로 씁니다",
    "개인키 소유자가 server.key를 생성해 server.pub를 유도하고 상대에게 배포한다. "
    "암호화는 상대가 server.pub로 잠가 소유자에게 보내고 소유자만 server.key로 복호화한다. "
    "서명은 소유자가 server.key로 서명해 상대에게 보내고 누구나 server.pub로 검증한다.",
    lead="공개키(server.pub)는 자유롭게 배포하고, 개인키(server.key)는 소유자 밖으로 나가지 않습니다.",
)

d.t(32, 100, "시작: 소유자가 비대칭 키 쌍 생성 및 공개키 배포", 12, MUTED, KR, "start")
d.lanes([("개인키 소유자", "server.key (비공개)"), ("통신 상대", "server.pub (공개)")], y0=116, lane_w=220, margin=70)
d.rails(600)

# 1~2: 준비 단계
d.selfmsg("개인키 소유자", "1 개인키 생성 → 공개키 유도", 204, INFO, mk="info", sub="server.key → server.pub")
d.msg("개인키 소유자", "통신 상대", "2 server.pub 배포", 260, MUTED, mk="ar", sub="공개키는 누구와도 공유")

FX0, FX1 = 32, W - 32


def frame(y0, y1, tab, tw):
    d.box(FX0, y0, FX1 - FX0, y1 - y0, "rgba(245,245,245,0.04)", "rgba(245,245,245,0.22)", 1.0, 4)
    d.box(FX0, y0, tw, 22, PAPER, "rgba(245,245,245,0.22)", 1.0, 2)
    d.t(FX0 + tw / 2, y0 + 16, tab, 12, MUTED, KR, "middle", 600)


# 3: 암호화 (상대 → 소유자)
frame(300, 416, "암호화 · 기밀성", 124)
d.msg("통신 상대", "개인키 소유자", "3 암호문 전송", 348, INFO, mk="info", sub="server.pub 로 암호화")
d.state("개인키 소유자", "server.key 로만 복호화", 392, INFO)

# 초점: 두 흐름의 방향이 반대
PW = 224
d.o.append(f'<rect x="{W // 2 - PW // 2}" y="432" width="{PW}" height="28" rx="14" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.5"/>')
d.t(W // 2, 451, "암호화 ↔ 서명: 키 방향 반대", 13, ACC, KR, "middle", 600)

# 4: 서명 (소유자 → 상대)
frame(476, 592, "서명 · 신원 확인", 124)
d.msg("개인키 소유자", "통신 상대", "4 메시지 + 서명 전송", 524, OK, mk="ok", sub="server.key 로 서명")
d.state("통신 상대", "server.pub 로 누구나 검증", 568, OK)

d.legend(612, [("공개키 배포", MUTED), ("암호화 (기밀성)", INFO), ("서명 (신원 확인)", OK), ("핵심 (방향 반대)", ACC)])
d.save(str(ASSETS / "11-01.keypair-two-uses.svg"))
print("ok 11-01 keypair-two-uses")

# 02-02.chapter-overview — 세로 체인 + 이 편의 경계
# 2026-12-28 수정: sys.path 복구 + 커널 외곽 프레임("커널 공간")을 커널 4칸만 감싸도록 축소(유저공간·NIC 분리)
# 타입 스펙: type-layers — 위·아래가 의미를 갖는 축이므로 가로로 눕히지 않는다.
#           경계 링은 type-nested 관례. 링 밖 커널 두 칸이 02-01 의 범위다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 892
d = D(W, H, "02-02 · CHAPTER MAP",
      "커널이 패킷을 판정하는 층 개념 지도 — 이 편은 점선 안을 다룬다",
      "위는 유저 공간, 아래는 물리 네트워크이며 커널 공간 테두리는 가운데 네 칸만 감싼다. 커널 네 갈래 중 아래 두 칸이 이 편이고 위 두 칸은 02-01 이다. 시간순이 아니라 주제 배치이며, 시간순은 3절 끝의 관통 도식이 맡는다.",
      lead="주제 배치도 · 커널 네 칸과 유저공간·NIC 경계를 분리해 보인다")

BX, BW, BH = 160, 640, 64
APP_CY, NIC_CY = 148, 772
BAND_Y0, BAND_Y1 = 216, 696
RING = (132, 452, 696, 224)
STEPS = [(292, "소켓 · fd", "앱과 커널의 분업", "02-01 §1 · §2", False),
         (396, "네임스페이스 · veth · 브리지", "격리와 가상 배선", "02-01 §3 · §4", False),
         (524, "훅 · 연결 추적", "버릴지 고칠지", "§1 · §2", True),
         (628, "라우팅", "어디로 넘길지", "§3", True)]

def row(cy, label, sub, tag, c=None, h=BH, dash=False, muted=False):
    y = cy - h // 2
    d.o.append(f'<rect x="{BX}" y="{y}" width="{BW}" height="{h}" rx="6" fill="{PAPER2}" '
               f'stroke="{c or RULE}" stroke-width="1.1"{" stroke-dasharray=\"6 5\"" if dash else ""}/>')
    d.t(BX + 20, cy - 4, ddx.fit(label, 14, 340, label), 14, MUTED if muted else (c or INK), KR, "start", 600)
    d.t(BX + 20, cy + 18, ddx.fit(sub, 12, 360, sub), 12, MUTED, KR, "start")
    d.t(BX + BW - 20, cy + 5, tag, 12, SOFT, KR, "end")

# 커널 4칸만 감싸는 외곽 프레임 — 유저공간(위)과 NIC(아래)는 바깥에 둔다
ddx.band(d, BAND_Y0, BAND_Y1, "커널 공간 · 패킷을 다루는 네 갈래", x=40, w=880)

rx, ry, rw, rh = RING
d.o.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" '
           f'fill="{ACC}0A" stroke="{ACC}" stroke-width="1.4" stroke-dasharray="7 6"/>')
d.t(rx + 16, ry + 20, "이 편 — 훅 · 연결 추적 · 라우팅", 12, ACC, KR, "start", 600)

row(APP_CY, "애플리케이션", "socket() 호출", "유저 공간", INFO, 68, dash=True)
for cy, l, s, tag, mine in STEPS:
    row(cy, l, s, tag, muted=not mine)
row(NIC_CY, "NIC", "물리 네트워크 송수신", "커널 밖", INFO, 68, dash=True)

CX = W // 2
d.path(f"M {CX} {APP_CY+34+6} L {CX} {STEPS[0][0]-BH//2-6}", RULE, 1.2)
for (a, *_), (b, *_) in zip(STEPS, STEPS[1:]):
    d.path(f"M {CX} {a+BH//2+4} L {CX} {b-BH//2-6}", RULE, 1.2)
d.path(f"M {CX} {STEPS[-1][0]+BH//2+4} L {CX} {NIC_CY-34-6}", RULE, 1.2)

d.legend(836, [("커널 밖 (유저 공간 · NIC)", INFO), ("이 편의 범위", ACC), ("02-01 범위", MUTED)])
d.save(str(Path(__file__).resolve().parent.parent / "02-02.chapter-overview.svg"))
print("ok 02-02.chapter-overview")

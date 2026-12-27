# 타입 스펙: type-tree — Root CA(자체 서명·신뢰 앵커, 초점)에서 중간 CA 두 갈래를 거쳐 리프 X.509 인증서 4개로 내려가는 신뢰 사슬 계층 트리. 서명은 위에서 아래로, 검증은 리프의 Issuer를 따라 자체 서명 Root CA에 닿을 때 끝난다.
# 사실 출처: 노트 §3(CA 서명 보증, 끝없는 사슬 문제, 자체 서명 인증서 Subject=Issuer에서 사슬 종료, Ann·Bob·Carol 예시, 공개 루트 CA와 사설 루트 CA의 동일한 트리 구조, 리프 인증서의 SAN 필드)
# Layout conventions: W=920 H=516, 노드 폭 2종(NW1=304 루트·중간 CA, NW2=196 리프), Tier 0 y=112 h=84, Tier 1 y=236 h=72, Tier 2 y=356 h=84, 직각 버스 선(1.2px, 노드보다 먼저 그림), 범례 y=464. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 920, 516
NW1, NW2 = 304, 196


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(42 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(t))
    assert w <= limit, (t, w, limit)


def tree_bus(d, px, py_bot, children_cx, cy_top, c=SOFT):
    """부모 하단 → 수평 버스 → 각 자식 상단 (직각 계층 연결선)."""
    ym = (py_bot + cy_top) // 2
    d.line(px, py_bot, px, ym, c, 1.2)
    xs = [px] + list(children_cx)
    d.line(min(xs), ym, max(xs), ym, c, 1.2)
    for cx in children_cx:
        d.line(cx, ym, cx, cy_top, c, 1.2)


d = D12(
    W, H, "TREE · 11-01 §3",
    "인증서 신뢰 사슬은 자체 서명 루트 CA에서 끝납니다",
    "사설 Root CA(Carol, Subject=Issuer=Carol 자체 서명, 신뢰 저장소 사전 등록) 아래 "
    "중간 CA 두 갈래(앱 서비스용 Bob, 클러스터용 K8s-Int)가 내려오고, "
    "그 아래 리프 X.509 인증서 4개(Ann 웹 서버, 결제 API, kube-apiserver, etcd 서버)가 위치한다. "
    "공개 CA와 사설 CA 모두 같은 3단 트리 구조이며 검증은 자체 서명 루트 CA에서 종료한다.",
    lead="공개·사설 CA 모두 같은 트리 구조입니다. 발급은 위→아래, 검증은 리프 Issuer를 따라 자체 서명 루트 CA에서 끝납니다.",
)

# 좌표 정의 (모두 4의 배수, 대칭 배치)
Y0, H0 = 112, 84
Y1, H1 = 236, 72
Y2, H2 = 356, 84

CX_ROOT = 460
CX_INT = [240, 680]
CX_LEAF = [132, 348, 572, 788]

# 1) 직각 연결선 먼저 그리기 (z-order)
tree_bus(d, CX_ROOT, Y0 + H0, CX_INT, Y1)
tree_bus(d, CX_INT[0], Y1 + H1, CX_LEAF[:2], Y2)
tree_bus(d, CX_INT[1], Y1 + H1, CX_LEAF[2:], Y2)

# 2) Tier 0: Root CA (유일한 초점 ACC)
rx = CX_ROOT - NW1 // 2
d.tone(rx, Y0, NW1, H0, ACC, 6, "1F", 1.6)
r_t1 = "Root CA · Carol (자체 서명)"
r_t2 = "Subject: Carol · Issuer: Carol"
r_t3 = "신뢰 저장소 사전 등록 · 사슬 종료"
fit(r_t1, 14, NW1 - 16); fit(r_t2, 12, NW1 - 16); fit(r_t3, 12, NW1 - 16)
d.t(CX_ROOT, Y0 + 26, r_t1, 14, ACC, KR, "middle", 600)
d.t(CX_ROOT, Y0 + 50, r_t2, 12, INK, MONO, "middle")
d.t(CX_ROOT, Y0 + 70, r_t3, 12, MUTED, KR, "middle")

# 3) Tier 1: 중간 CA (INFO)
INTERS = [
    (CX_INT[0], "중간 CA · Bob (앱 서비스용)", "Subject: Bob · Issuer: Carol"),
    (CX_INT[1], "중간 CA · K8s-Int (클러스터용)", "Subject: K8s-Int · Issuer: Carol"),
]
for cx, title, sub in INTERS:
    ix = cx - NW1 // 2
    fit(title, 14, NW1 - 16); fit(sub, 12, NW1 - 16)
    d.tone(ix, Y1, NW1, H1, INFO, 6, "14", 1.2)
    d.t(cx, Y1 + 28, title, 14, INFO, kr(title), "middle", 600)
    d.t(cx, Y1 + 52, sub, 12, MUTED, MONO, "middle")

# 4) Tier 2: 리프 X.509 인증서 (OK, 얇은 테두리 0.9)
LEAVES = [
    (CX_LEAF[0], "Ann (웹 서버)",   "Issuer: Bob",     "SAN: app.internal"),
    (CX_LEAF[1], "결제 API",        "Issuer: Bob",     "SAN: pay.internal"),
    (CX_LEAF[2], "kube-apiserver", "Issuer: K8s-Int", "SAN: kubernetes.default"),
    (CX_LEAF[3], "etcd 서버",       "Issuer: K8s-Int", "SAN: etcd.local"),
]
for cx, title, iss, san in LEAVES:
    lx = cx - NW2 // 2
    tsize = 13 if kr(title) == MONO else 14
    fit(title, tsize, NW2 - 12); fit(iss, 12, NW2 - 12); fit(san, 12, NW2 - 12)
    d.tone(lx, Y2, NW2, H2, OK, 6, "12", 0.9)
    d.t(cx, Y2 + 26, title, tsize, OK, kr(title), "middle", 600)
    d.t(cx, Y2 + 48, iss, 12, INK, MONO, "middle")
    d.t(cx, Y2 + 68, san, 12, MUTED, MONO, "middle")

d.legend(464, [
    ("자체 서명 루트 CA (신뢰 앵커)", ACC),
    ("중간 CA (서명 위임)", INFO),
    ("리프 X.509 인증서 (SAN)", OK),
])
d.save(str(ASSETS / "11-01.cert-chain.svg"))
print("ok 11-01 cert-chain")

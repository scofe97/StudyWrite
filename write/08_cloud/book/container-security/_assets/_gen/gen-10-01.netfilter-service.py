# 타입 스펙: type-data-flow — 위쪽 kube-proxy 가 커널 netfilter 규칙을 쓰고 아래쪽 패킷 흐름이 5단계(클라이언트 파드·KUBE-SERVICES·KUBE-SVC·KUBE-SEP·nginx 파드)를 지난다. 확률 분배는 KUBE-SVC 분기선에, DNAT 변환은 KUBE-SEP 상자에 표시한다. focal 은 DNAT 변환 지점.
# 사실 출처: 노트 §4(kube-proxy 규칙 작성·갱신 · KUBE-SERVICES · KUBE-SVC · probability 0.5 · KUBE-SEP · DNAT · 예시 Service IP 10.96.132.10 · 예시 Pod IP 10.244.0.3, 10.244.0.4)
# Layout conventions: W=920 H=536, 5열 슬롯 x=20·200·380·568·752 w=132·132·116·128·148, 주 행 y=252 h=64, SEP 상하 y=212·300 h=56, kube-proxy y=96 h=48 · 버스 y=168, 값 띠 y=436, 범례 y=484. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 536


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """dd.py 공용 파일을 수정하지 않고 lead·범례 한글만 12px(폭 920의 1.3%)로 맞춘다."""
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
            x += 42 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))


d = D12(
    W, H, "DATA-FLOW · 10-01 §4",
    "Service IP로 향한 패킷은 세 체인을 지나 DNAT에서 파드 IP로 바뀝니다",
    "클라이언트 파드가 my-nginx(예시 Service IP 10.96.132.10)를 호출하면 커널의 KUBE-SERVICES와 "
    "KUBE-SVC 체인을 거쳐 분기선에서 50% 확률로 두 KUBE-SEP 체인으로 갈라지고, "
    "각 KUBE-SEP의 DNAT가 목적지를 예시 파드 IP 10.244.0.3 또는 10.244.0.4로 바꾼다.",
    lead="예시 주소(Service 10.96.132.10 · Pod 10.244.0.3, 10.244.0.4)로 목적지 변환 지점을 추적합니다.",
)

XS = [20, 200, 380, 568, 752]
WS = [132, 132, 116, 128, 148]
CX = [x + w // 2 for x, w in zip(XS, WS)]  # 86, 266, 438, 632, 826
MY, MH = 252, 64
MCY = MY + MH // 2  # 284

# ── 화살표 (노드보다 먼저 — z-order) ──
# kube-proxy -> 세 체인 규칙 버스
BUS = 168
d.line(CX[2], 144, CX[2], BUS, WARN, 1.4, "5 4")
d.line(CX[1], BUS, CX[3], BUS, WARN, 1.4, "5 4")
d.arrow([(CX[1], BUS), (CX[1], MY - 4)], WARN, "warn", 1.4, "5 4")   # 80px
d.arrow([(CX[2], BUS), (CX[2], MY - 4)], WARN, "warn", 1.4, "5 4")   # 80px
d.arrow([(CX[3], BUS), (CX[3], 208)], WARN, "warn", 1.4, "5 4")      # 40px

# 패킷 경로 1 -> 2 -> 3 -> 4
d.arrow([(152, MCY), (196, MCY)], MUTED, "ar", 1.6)                   # 44px
d.t(174, MCY - 12, "1 DNS", 12, MUTED, MONO, "middle", 600)
d.arrow([(332, MCY), (376, MCY)], MUTED, "ar", 1.6)                   # 44px
d.t(354, MCY - 12, "2 일치", 12, MUTED, KR, "middle", 600)

# 확률 분기 (KUBE-SVC -> KUBE-SEP #1/#2, 분기선에 확률 표기)
d.path(f"M 496 {MCY} L 516 {MCY} L 516 240 L 564 240", MUTED, 1.6, "ar")
d.path(f"M 516 {MCY} L 516 328 L 564 328", MUTED, 1.6, "ar")
d.t(516, 200, "3 분배", 12, MUTED, KR, "middle", 600)
d.t(540, 228, "50%", 12, INFO, MONO, "middle", 600)
d.t(540, 344, "나머지", 12, INFO, KR, "middle", 600)

# DNAT 변환 -> 파드
d.arrow([(696, 240), (748, 240)], ACC, "acc", 1.8)                    # 52px
d.arrow([(696, 328), (748, 328)], ACC, "acc", 1.8)                    # 52px
d.t(722, 224, "4 DNAT", 12, ACC, MONO, "middle", 600)


def node(i, y, h, t1, t2, c=None, mono1=True, c2=None):
    x, w = XS[i], WS[i]
    s1 = 12 if mono1 else 13
    fit(t1, s1, w - 12)
    fit(t2, 12, w - 12)
    if c:
        d.tone(x, y, w, h, c, 6, "14", 1.2)
    else:
        d.box(x, y, w, h)
    d.t(x + w / 2, y + h / 2 - 4, t1, s1, c or INK, MONO if mono1 else KR, "middle", 600)
    d.t(x + w / 2, y + h / 2 + 16, t2, 12, c2 or MUTED, kr(t2), "middle")


# ── 노드 ──
node(0, MY, MH, "클라이언트 파드", "시작: my-nginx", mono1=False)
node(1, MY, MH, "KUBE-SERVICES", "Service IP 일치", c=INFO, mono1=True)
node(2, MY, MH, "KUBE-SVC", "확률 0.5 분기", c=INFO, mono1=True)
node(3, 212, 56, "KUBE-SEP #1", "DNAT → .3", c=INFO, mono1=True, c2=ACC)
node(3, 300, 56, "KUBE-SEP #2", "DNAT → .4", c=INFO, mono1=True, c2=ACC)

# 파드 2개 상자
x4, w4 = XS[4], WS[4]
d.tone(x4, 212, w4, 144, OK, 6, "14", 1.2)
d.t(x4 + w4 / 2, 244, "nginx 파드 2개", 14, OK, KR, "middle", 600)
d.t(x4 + w4 / 2, 280, "10.244.0.3", 13, INK, MONO, "middle", 600)
d.t(x4 + w4 / 2, 312, "10.244.0.4", 13, INK, MONO, "middle", 600)

# kube-proxy (상단)
d.tone(358, 96, 160, 48, WARN, 6, "14", 1.2)
d.t(438, 116, "kube-proxy", 13, WARN, MONO, "middle", 600)
d.t(438, 134, "netfilter 규칙 작성", 12, MUTED, KR, "middle")
d.t(534, 124, "파드 변경 시 규칙 재작성", 12, MUTED, KR, "start")

# ── 바닥 패킷 목적지 주소 띠 ──
RY = 436
d.t(176, 388, "패킷 목적지 주소 변화", 12, MUTED, KR, "middle", 600)
for i, y1 in ((0, MY + MH), (1, MY + MH), (2, MY + MH), (3, 356), (4, 356)):
    d.line(CX[i], y1 + 4, CX[i], RY - 14, RULE, 0.8, "3 5")

SVC_IP = "10.96.132.10"
POD_IPS = "10.244.0.3 | .4"
d.chip(CX[0], RY, SVC_IP, INFO, 12, 7)
d.chip(CX[1], RY, SVC_IP, INFO, 12, 7)
d.chip(CX[2], RY, SVC_IP, INFO, 12, 7)
d.chip(CX[3], RY, "DNAT 변환", ACC, 12, 7)
d.chip(CX[4], RY, POD_IPS, OK, 12, 7)


def half_w(txt, sz=12, pad=7):
    w = len(txt) * (sz * 0.62 if not any("가" <= ch <= "힣" for ch in txt) else sz * 1.0) + pad * 2
    return w / 2


CHIP_LABELS = [SVC_IP, SVC_IP, SVC_IP, "DNAT 변환", POD_IPS]
for i, (c, mk) in enumerate(((MUTED, "ar"), (MUTED, "ar"), (MUTED, "ar"), (ACC, "acc"))):
    x1 = int((CX[i] + half_w(CHIP_LABELS[i]) + 6) // 4 * 4)
    x2 = int((CX[i + 1] - half_w(CHIP_LABELS[i + 1]) - 6) // 4 * 4)
    d.arrow([(x1, RY), (x2, RY)], c, mk, 1.5)

d.legend(484, [("커널 체인", INFO), ("규칙 작성 (kube-proxy)", WARN), ("목적지 변환 (초점)", ACC), ("백엔드 파드", OK)])
d.save(str(ASSETS / "10-01.netfilter-service.svg"))
print("ok 10-01 netfilter-service")

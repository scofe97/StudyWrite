# 타입 스펙: type-layers — 10-01 전체 방어 계층 지도. 아래에서 위로 §1·7 외곽 경계, §2~3 OSI·파드 IP, §4 netfilter 커널 규칙, §1·5 컨테이너 방화벽·네트워크 정책(focal), §6 서비스 메시(L4·L7) 다섯 층을 쌓아 보완 방어 구조를 보인다.
# 사실 출처: 노트 §1(컨테이너 방화벽·VPC·클러스터 방화벽·WAF), §2(OSI L1~L7·DNS→라우팅→ARP→브리지), §3(파드 고유 IP·직접 통신 NAT 없음·평면 망), §4(netfilter·iptables·IPVS 폐기 예정·nftables GA), §5(NetworkPolicy·CNI 강제·Calico·Cilium·ClusterNetworkPolicy), §6(서비스 메시·사이드카·Ambient ztunnel·waypoint·mTLS·L4/L7 인가), §7(외곽 경계·심층 방어)
# Layout conventions: W=920 H=592, 왼쪽 방향 화살표 x=20(y=508→124), 절 칩 cx=64, 층 상자 x=108 w=788 h=68 stride=80(y=120·200·280·360·440), 범례 y=536. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 592


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def width_of(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


def fit(t, size, limit):
    w = width_of(t, size)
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
    W, H, "LAYERS · 10-01 OVERVIEW",
    "외곽 경계부터 커널·정책·서비스 메시까지 다섯 층으로 방어를 겹칩니다",
    "10-01 전체 방어 계층 지도. 아래에서 위로 §1·7 외곽 경계(VPC·클러스터 방화벽·API WAF), "
    "§2~3 OSI 모델과 파드 IP(DNS·라우팅·ARP·평면 망), "
    "§4 netfilter 커널 규칙(iptables·IPVS 폐기 예정·nftables GA), "
    "§1·5 컨테이너 방화벽과 네트워크 정책(L3·L4 핵심 강제 층), "
    "§6 서비스 메시(L4·L7 사이드카·Ambient)로 쌓인다.",
    lead="아래(외곽·기반)에서 위(프록시·앱)로 쌓이는 방어 계층입니다. 한 층의 공백을 인접 층이 메웁니다.",
)

# 왼쪽 상향 적층 화살표 (읽는 방향 표시)
d.arrow([(20, 504), (20, 124)], MUTED, "ar", 1.5)
d.t(108, 108, "적층 방향: 아래(외곽·커널) → 위(L3·L4 정책 · L4·L7 메시)", 12, MUTED, KR, "start")

LX, LW, LH, STRIDE = 108, 788, 68, 80
LAYERS = [
    ("§6", "L4·L7", "서비스 메시", "사이드카 · Ambient (ztunnel · waypoint)", "mTLS · L4·L7 인가 · 미편입 공백", OK, False),
    ("§1·5", "L3·L4", "방화벽 · 정책", "NetworkPolicy · ClusterNetworkPolicy", "작은 단위 규칙 · CNI 강제", ACC, True),
    ("§4", "커널", "netfilter 규칙", "iptables · IPVS(폐기 예정) · nftables(GA)", "Service DNAT · 호스트 커널 실행", INFO, False),
    ("§2~3", "L1~L7", "OSI · 파드 IP", "DNS→라우팅→ARP→브리지 · 평면 망", "파드별 고유 IP · 직접 NAT 없음", INFO, False),
    ("§1·7", "외곽", "외곽 경계", "VPC · 클러스터 방화벽 · API WAF", "클러스터 외부 차단 · 심층 방어", WARN, False),
]

for i, (sec, tag, title, mech, note, c, focal) in enumerate(LAYERS):
    y = 120 + i * STRIDE
    cy = y + LH // 2
    d.chip(64, cy, sec, c if focal else MUTED, 12, 6)
    fit(title, 14, 140)
    fit(mech, 13, 336)
    fit(note, 13, 256)
    assert (LX + 180 + width_of(mech, 13) + 20) <= (LX + LW - 16 - width_of(note, 13)), (mech, note)
    if focal:
        d.o.append(f'<rect x="{LX}" y="{y}" width="{LW}" height="{LH}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.tone(LX, y, LW, LH, c, 6, "14", 1.1)
    d.t(LX + 16, y + 26, tag, 12, c, kr(tag), "start", 600)
    d.t(LX + 16, y + 50, title, 14, ACC if focal else INK, KR, "start", 600)
    d.line(LX + 164, y + 12, LX + 164, y + LH - 12, RULE, 0.8)
    d.t(LX + 180, y + 40, mech, 13, INK, kr(mech), "start", 600)
    d.t(LX + LW - 16, y + 40, note, 13, MUTED, kr(note), "end")

d.legend(536, [
    ("L4·L7 메시", OK),
    ("L3·L4 방화벽·정책 (초점)", ACC),
    ("커널 · 주소 기반", INFO),
    ("외곽 경계", WARN),
])
d.save(str(ASSETS / "10-01.chapter-overview.svg"))
print("ok 10-01 chapter-overview")

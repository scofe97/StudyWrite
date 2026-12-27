# 타입 스펙: type-layers — 위에서 아래로 L7·L4·L3·L2·L1 다섯 층과 오른쪽 보안 수단 막대를 나란히 배치해 서비스 메시(L4·L7 프록시)와 네트워크 정책(L3·L4 커널)이 L4에서 겹치는 구조를 보인다. focal 은 두 수단이 겹치는 L4 전송 층.
# 사실 출처: 노트 §2(OSI 계층 표 · L7 URL/DNS · L4 포트 · L3 IP · L2 MAC/ARP · L1 가상 인터페이스 · L4·L7 서비스 메시 · L3·L4 네트워크 정책 · L7 API 방화벽/WAF · 커널 netfilter/eBPF)
# Layout conventions: W=920 H=536, 왼쪽 층 x=24 w=456 h=60 stride=72(y=104·176·248·320·392), 오른쪽 열 A x=504 w=188, 열 B x=708 w=188, 범례 y=484. 모든 좌표 4의 배수.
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
    W, H, "LAYERS · 10-01 §2",
    "NetworkPolicy는 L3·L4를, 서비스 메시는 L4·L7을 맡아 L4가 겹칩니다",
    "위에서 아래로 L7 애플리케이션, L4 전송(겹침 초점), L3 네트워크, L2 데이터 링크, L1 물리. "
    "서비스 메시는 L7과 L4에서 프록시 mTLS·신원·HTTP 인가를, API 방화벽과 WAF는 L7 요청 검사를, "
    "네트워크 정책은 L4와 L3에서 커널 netfilter·eBPF 필터링을 강제한다.",
    lead="L4에서는 커널 포트 정책과 프록시 신원 인가가 함께 작동합니다(IP 모델 기준 L5·L6 생략).",
)

LX, LW, LH = 24, 456, 60
ROWS = [
    (104, "L7", "애플리케이션", "웹 요청 · REST API", "URL · DNS", False),
    (176, "L4 · 겹침", "전송", "TCP · UDP 패킷", "포트 · mTLS 신원", True),
    (248, "L3", "네트워크", "IP 패킷", "IP 주소", False),
    (320, "L2", "데이터 링크", "이더넷 프레임", "MAC 주소 · ARP", False),
    (392, "L1", "물리", "네트워크 인터페이스", "가상 장치", False),
]
for y, tag, name, flow, addr, focal in ROWS:
    fit(flow, 13, 212)
    fit(addr, 13, 212)
    if focal:
        d.o.append(f'<rect x="{LX}" y="{y}" width="{LW}" height="{LH}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.box(LX, y, LW, LH)
    d.t(LX + 16, y + 22, tag, 12, ACC if focal else MUTED, kr(tag), "start", 600)
    d.t(LX + 16, y + 46, name, 14, ACC if focal else INK, KR, "start", 600)
    d.t(LX + LW - 16, y + 24, flow, 13, INK, kr(flow), "end", 600)
    d.t(LX + LW - 16, y + 46, addr, 13, ACC if focal else MUTED, kr(addr), "end")


def bar(x, y0, y1, w, t1, t2, t3=None, c=None):
    fit(t1, 14, w - 16)
    fit(t2, 12, w - 16)
    if t3:
        fit(t3, 12, w - 16)
    if c:
        d.tone(x, y0, w, y1 - y0, c, 6, "18", 1.2)
    else:
        d.box(x, y0, w, y1 - y0)
    mid = (y0 + y1) / 2
    if t3:
        d.t(x + w / 2, mid - 14, t1, 14, c or INK, kr(t1), "middle", 600)
        d.t(x + w / 2, mid + 6, t2, 12, INK, kr(t2), "middle")
        d.t(x + w / 2, mid + 24, t3, 12, MUTED, kr(t3), "middle")
    else:
        d.t(x + w / 2, mid - 2, t1, 14, c or INK, kr(t1), "middle", 600)
        d.t(x + w / 2, mid + 18, t2, 12, MUTED, kr(t2), "middle")


# Col A (x=504, w=188): 서비스 메시가 L7~L4에 걸침
bar(504, 104, 236, 188, "서비스 메시", "L4·L7 · 프록시", "mTLS · 신원 · HTTP", OK)

# Col B (x=708, w=188): WAF(L7) + 네트워크 정책(L4~L3)
bar(708, 104, 164, 188, "API 방화벽 · WAF", "L7 웹 요청 검사", c=WARN)
bar(708, 176, 308, 188, "네트워크 정책", "L3·L4 · 커널", "netfilter · eBPF", INFO)

# 하단 가상 계층 (L2~L1)
bar(504, 320, 452, 392, "컨테이너 가상 계층", "소프트웨어 브리지 · 가상 이더넷")

d.legend(484, [
    ("L4 겹침 층 (초점)", ACC),
    ("서비스 메시 (프록시)", OK),
    ("네트워크 정책 (커널)", INFO),
    ("API 방화벽 · WAF", WARN),
])
d.save(str(ASSETS / "10-01.osi-layers.svg"))
print("ok 10-01 osi-layers")

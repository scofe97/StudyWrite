# 타입 스펙: type-dp-security-matrix — NetworkPolicy(L3·L4), 사이드카 메시(파드별 프록시), Istio Ambient 모드(ztunnel·waypoint) 세 방식의 7개 보안 통제 항목별 보호 범위와 병행 조건·운영 할 일을 격자 행렬로 비교한다. focal 은 사이드카 모드의 직접 파드 IP·메시 밖 대상 경계 셀.
# 사실 출처: 노트 §5(NetworkPolicy L3·L4 CNI 강제·직접 IP/메타데이터 차단·호스트 방화벽 별도), §6(사이드카 L4/L7·미주입 파드 제외·목적지 편입 시 L4 통과·메시 밖/UDP 불가·CAP_NET_ADMIN·UID 1337 · Istio Ambient 1.24 GA·ztunnel HBONE 15008·프로브 SNAT·선택적 waypoint L7·미편입 제외)
# Layout conventions: §2 격자 공식 적용. W=920 H=600, left_pad=12 comp_col_w=264 gap=12 role_col_w=192 role_gap=16 right_pad=24(12+264+12+576+32+24=920), header_y=96 h=52, row_y=164 stride=52 h=44(7행), legend_y=544. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 600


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
    W, H, "SECURITY-MATRIX · 10-01 §6",
    "NetworkPolicy·사이드카·Ambient는 L4가 겹치고 공백이 달라 함께 씁니다",
    "보안 항목 7종(L3·L4 IP·포트 격리, mTLS 암호화·신원, L7 HTTP 경로·메서드, 미편입·예외 파드, "
    "직접 파드 IP·메시 밖 대상, 정책 병행 시 필수 허용, 운영 시 할 일)에 대해 NetworkPolicy, 사이드카 메시, "
    "Istio Ambient 모드의 보호 범위와 한계를 대조한다.",
    lead="편입된 파드는 프록시가 L4·L7을 지키지만, 미편입 파드와 메시 밖 대상은 NetworkPolicy가 막습니다.",
)

# §2 Layout formulas
LEFT_PAD = 12
COMP_W = 264
GAP_CR = 12
ROLE_W = 192
ROLE_GAP = 16
HEADER_Y, HEADER_H = 96, 52
ROW_Y0, ROW_H, ROW_STRIDE = 164, 44, 52

ROLES = [
    ("NetworkPolicy", "L3·L4 · 커널 CNI"),
    ("사이드카 메시", "파드별 프록시 · L4·L7"),
    ("Istio Ambient 모드", "ztunnel(L4) · waypoint"),
]
ROLE_XS = [LEFT_PAD + COMP_W + GAP_CR + j * (ROLE_W + ROLE_GAP) for j in range(len(ROLES))]  # 288, 496, 704

# 헤더 행
d.box(LEFT_PAD, HEADER_Y, COMP_W, HEADER_H, PAPER2, RULE, 1.0, 6)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 22, "보안 통제 항목", 13, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_W / 2, HEADER_Y + 40, "계층 · 경계 · 병행 조건", 12, MUTED, KR, "middle")

for j, (name, sub) in enumerate(ROLES):
    rx = ROLE_XS[j]
    fit(name, 14, ROLE_W - 16)
    fit(sub, 12, ROLE_W - 16)
    d.box(rx, HEADER_Y, ROLE_W, HEADER_H, PAPER2, INFO, 1.1, 6)
    d.t(rx + ROLE_W / 2, HEADER_Y + 22, name, 14, INK, kr(name), "middle", 600)
    d.t(rx + ROLE_W / 2, HEADER_Y + 40, sub, 12, MUTED, kr(sub), "middle")

# 데이터 행: (항목명, [(값, 색, focal 여부), ...])
ROWS = [
    ("L3·L4 IP·포트 격리", [
        ("직접 · 커널 CNI 강제", OK, False),
        ("L4 인가 · 목적지 프록시", INFO, False),
        ("L4 인가 · ztunnel", INFO, False),
    ]),
    ("mTLS 암호화 · 신원", [
        ("미지원", BAD, False),
        ("지원 · 파드 프록시", OK, False),
        ("지원 · HBONE 터널", OK, False),
    ]),
    ("L7 HTTP 경로·메서드", [
        ("미지원", BAD, False),
        ("지원 · 사이드카", OK, False),
        ("선택 · waypoint", INFO, False),
    ]),
    ("미편입 · 예외 파드", [
        ("라벨로 일괄 적용", OK, False),
        ("보호 범위 밖", BAD, False),
        ("미편입 시 제외", WARN, False),
    ]),
    ("직접 파드 IP · 메시 밖", [
        ("IP · 메타데이터 차단", OK, False),
        ("편입 L4만 · 외부 불가", ACC, True),
        ("L4만 · waypoint 우회", WARN, False),
    ]),
    ("정책 병행 시 필수 허용", [
        ("CoreDNS 53 (Egress)", INFO, False),
        ("앱 포트 · 15008(혼용)", INFO, False),
        ("TCP 15008 · 프로브 SNAT", WARN, False),
    ]),
    ("운영 시 할 일", [
        ("CNI 검증 · 호스트 방화벽", INFO, False),
        ("NET_ADMIN · UID 제한", WARN, False),
        ("NET_ADMIN · 노드 보호", WARN, False),
    ]),
]

for k, (comp, cells) in enumerate(ROWS):
    ry = ROW_Y0 + k * ROW_STRIDE
    fit(comp, 13, COMP_W - 24)
    d.box(LEFT_PAD, ry, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LEFT_PAD + 14, ry + 27, comp, 13, INK, kr(comp), "start", 600)
    for j, (val, c, focal) in enumerate(cells):
        rx = ROLE_XS[j]
        fit(val, 12, ROLE_W - 16)
        if focal:
            d.o.append(f'<rect x="{rx}" y="{ry}" width="{ROLE_W}" height="{ROW_H}" rx="4" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
            d.t(rx + ROLE_W / 2, ry + 27, val, 12, ACC, kr(val), "middle", 600)
        else:
            d.tone(rx, ry, ROLE_W, ROW_H, c, 4, "14", 1.0)
            d.t(rx + ROLE_W / 2, ry + 27, val, 12, c, kr(val), "middle", 600)

d.legend(544, [
    ("직접 지원", OK),
    ("조건 · 일부 지원", INFO),
    ("주의 · 필수 조치", WARN),
    ("미지원 · 제외", BAD),
    ("핵심 경계 (초점)", ACC),
])
d.save(str(ASSETS / "10-01.service-mesh-limits.svg"))
print("ok 10-01 service-mesh-limits")

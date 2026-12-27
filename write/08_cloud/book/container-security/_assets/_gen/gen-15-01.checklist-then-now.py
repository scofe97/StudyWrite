# 타입 스펙: type-timeline — 같은 보안 질문 앞에서 2020년 기본 수단과 2026년 현행 표준을 6개 영역(9·11·12·14·15·16·19번, 1번 UserNS 보강)으로 나란히 비교하고, 하단에 답이 유지된 커널·운영 경계 12항목(대표 5 + 그 외 7)을 빠짐없이 구분한다. focal 은 어드미션·파드 보안 전환.
# 사실 출처: 노트 §3(PSP v1.21 폐기·v1.25 제거→PSA·VAP v1.30 GA·MAP v1.36 GA·Kyverno, seccomp v1.19 GA·AppArmor v1.31 GA·UserNS v1.36 GA, Notary v1·DCT 종료→Cosign·Notation·SBOM·VEX, kube-proxy iptables·사이드카 NET_ADMIN init→Cilium·Calico·nftables v1.33 GA(기본 iptables)·istio-cni·Istio Ambient v1.24 GA, 관찰 전용 eBPF→BPF LSM 5.7 -EPERM, tmpfs·기본 Secret→CSI Driver(Secret 동기화 끔)·ESO, 유지 12항목)
# Layout conventions: W=920 H=804, 질문 열 x=16 w=160, 과거 상자 x=184 w=224, 화살표 44px(동일 길이), 현행 상자 x=460 w=304, 주체 배지 x=780 w=124, 행 h=68 stride=78(y=148+78i), 유지 블록 y=636 h=84, 범례 y=744. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 804


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def tw(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


def fit(t, size, limit):
    w = tw(t, size)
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
            x += 34 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


QX, QW = 16, 160
TX, TW = 184, 224
NX, NW = 460, 304
GX, GW = 780, 124
Y0, RH, STRIDE = 148, 68, 78

d = D12(
    W, H, "TIMELINE · 15-01 §3",
    "질문은 남고 6개 영역의 현행 표준이 교체됐습니다",
    "2020년 기본 수단과 2026년 현행 표준 비교. 어드미션(11)은 PSP에서 PSA·VAP·MAP·Kyverno로, 커널 프로파일·UID(1·12)는 "
    "securityContext 정식 필드와 User Namespaces로, 서명·취약점(9·11)은 Cosign·Notation·SBOM·VEX로, "
    "네트워크·메시(14·15)는 kube-proxy iptables·사이드카 NET_ADMIN init에서 Cilium·Calico·kube-proxy nftables(v1.33 GA, 기본값 iptables)·"
    "istio-cni·Istio Ambient(ztunnel·waypoint)로, 런타임(19)은 BPF LSM으로, 시크릿(16)은 Secret 동기화를 끄면 etcd를 우회하는 "
    "CSI Driver와 ESO로 전환됐다. 나머지 12개 항목(대표 1·2·3·17·18과 4·5·6·7·8·10·13)은 답이 유지된다.",
    lead="6개 영역(9·11·12·14·15·16·19번) 표준은 교체됐고, 나머지 12개 커널·운영 경계는 답이 유지됐습니다.",
)

# 시간축: 눈금선(비화살표) + 두 시점 원형 틱
AXY = 124
TC, NC = TX + TW // 2, NX + NW // 2
d.t(QX, 112, "영역", 12, MUTED, KR, "start", 600)
d.t(TC, 112, "과거 2020", 13, INK, KR, "middle", 600)
d.t(NC, 112, "현행 2026", 13, INK, KR, "middle", 600)
d.t(GX, 112, "주체", 12, MUTED, KR, "start", 600)
d.line(TC + 6, AXY, NC - 6, AXY, SOFT, 1.2)
d.o.append(f'<circle cx="{TC}" cy="{AXY}" r="4" fill="{SOFT}"/><circle cx="{NC}" cy="{AXY}" r="4" fill="{ACC}"/>')
d.t((TC + NC) // 2, AXY - 8, "전환", 12, MUTED, KR, "middle")

ROWS = [
    ("어드미션(11)", "PodSecurityPolicy", "v1.25 제거",
     "PSA·VAP·MAP·Kyverno", "3등급·CEL·서명", "K8s", True),
    ("프로파일·UID(1·12)", "애노테이션·UID 0", "seccomp·AppArmor",
     "securityContext·UserNS", "정식·hostUsers:false", "K8s", False),
    ("서명·취약점(9·11)", "Notary v1·정적 스캔", "DCT 종료·CVE",
     "Cosign·Notation", "키리스·SBOM·VEX", "공급망", False),
    ("네트워크·메시(14·15)", "kube-proxy iptables", "사이드카 NET_ADMIN init",
     "Cilium·Calico·Ambient", "nftables(기본 iptables)·CNI", "CNI·메시", False),
    ("런타임 보호(19)", "관찰 전용 eBPF", "탐지·경보만",
     "BPF LSM", "-EPERM 거부", "커널 5.7+", False),
    ("시크릿 전달(16)", "tmpfs·기본 Secret", "수동·etcd 저장",
     "CSI Driver·ESO", "tmpfs(동기화 끔)·GitOps", "K8s", False),
]


def draw_two_lines(cx, y, top_t, sub_t, top_col=INK):
    d.t(cx, y + 26, top_t, 13, top_col, kr(top_t), "middle", 600)
    d.t(cx, y + 48, sub_t, 12, MUTED, kr(sub_t), "middle")


for i, (q, t1, t2, n1, n2, tag, focal) in enumerate(ROWS):
    y = Y0 + i * STRIDE
    fit(q, 13, QW)
    d.t(QX, y + RH // 2 + 4, q, 13, INK, kr(q), "start", 600)

    d.box(TX, y, TW, RH)
    fit(t1, 13, TW - 16)
    fit(t2, 12, TW - 16)
    draw_two_lines(TC, y, t1, t2)

    ac = ACC if focal else SOFT
    # 모든 행 화살표 길이 44px로 균일 유지
    d.arrow([(TX + TW + 4, y + RH // 2), (NX - 4, y + RH // 2)], ac, "acc" if focal else "soft", 1.5 if focal else 1.3)

    if focal:
        d.tone(NX, y, NW, RH, ACC, 6, "1F", 1.5)
    else:
        d.tone(NX, y, NW, RH, INFO, 6, "14", 1.1)
    fit(n1, 13, NW - 16)
    fit(n2, 12, NW - 16)
    draw_two_lines(NC, y, n1, n2, ACC if focal else INK)

    is_kernel = tag.startswith("커널")
    tc = WARN if is_kernel else INFO
    w = tw(tag, 12) + 16
    assert w <= GW, (tag, w)
    d.o.append(f'<rect x="{GX}" y="{y + RH // 2 - 12}" width="{w:.1f}" height="24" rx="4" fill="{PAPER}" stroke="{tc}" stroke-width="0.9"/>')
    d.t(GX + w / 2, y + RH // 2 + 4, tag, 12, WARN if is_kernel else INK, kr(tag))

# 유지된 경계 행 (12개 전체: 대표 5 + 나머지 7)
SEP = Y0 + len(ROWS) * STRIDE + 4  # 620
d.line(16, SEP, W - 16, SEP, RULE, 1.0, "4 6")
GY, GH = SEP + 16, 84
d.t(QX, GY + GH // 2 - 4, "유지 경계(12)", 13, INK, KR, "start", 600)
d.t(QX, GY + GH // 2 + 16, "대표 5·외 7", 12, MUTED, KR, "start")
d.tone(TX, GY, NX + NW - TX, GH, OK, 6, "12", 1.1)

KEEP_ROWS = (
    ["비root(1)", "--privileged(2)", "capability(3)", "전용 호스트(17)", "CIS·CSPM(18)"],
    ["RO루트·마운트·cgroup(4~6)", "최소베이스·빌드·불변(7·8·10)", "SELinux(13)"],
)
for r, chips in enumerate(KEEP_ROWS):
    pad = 12 if r == 0 else 16
    gap = 8 if r == 0 else 10
    ws = [tw(c, 12) + pad for c in chips]
    total = sum(ws) + gap * (len(chips) - 1)
    assert total <= NX + NW - TX - 12, (r, total, NX + NW - TX)
    x = TX + (NX + NW - TX - total) / 2
    for c, w in zip(chips, ws):
        yy = GY + 12 + r * 36
        d.o.append(f'<rect x="{x:.1f}" y="{yy}" width="{w:.1f}" height="24" rx="4" fill="{PAPER}" stroke="{OK}" stroke-width="0.9"/>')
        d.t(x + w / 2, yy + 16, c, 12, INK, kr(c))
        x += w + gap

keep_tag = "커널·운영"
kw = tw(keep_tag, 12) + 16
assert kw <= GW, (keep_tag, kw)
d.o.append(f'<rect x="{GX}" y="{GY + GH // 2 - 12}" width="{kw:.1f}" height="24" rx="4" fill="{PAPER}" stroke="{OK}" stroke-width="0.9"/>')
d.t(GX + kw / 2, GY + GH // 2 + 4, keep_tag, 12, OK, KR)

d.legend(GY + GH + 24, [
    ("과거 기준", SOFT),
    ("현행 표준", INFO),
    ("핵심 전환 (초점)", ACC),
    ("커널 변화", WARN),
    ("유지 경계", OK),
])
d.save(str(ASSETS / "15-01.checklist-then-now.svg"))
print("ok 15-01 checklist-then-now")

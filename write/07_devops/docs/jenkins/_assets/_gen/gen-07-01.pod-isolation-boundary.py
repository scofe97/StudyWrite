# 타입 스펙: type-architecture
# 시맨틱 패턴: Secure paved road (허용 경로 vs 차단 경계, networkPolicy.enabled: true 범위 vs 별도 추가 범위 대조)
# 값 출처: jenkinsci/helm-charts 태그 jenkins-5.14.10 (templates/jenkins-controller-networkpolicy.yaml, templates/service-account-agent.yaml, templates/rbac.yaml)
"""07-01 §4 Agent Pod 네트워크·권한 격리 경계 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.pod-isolation-boundary.py
"""
import pathlib
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 592
d = D(
    W,
    H,
    "JENKINS · 07-01 §4 · POD ISOLATION BOUNDARY",
    "Agent Pod 네트워크·권한 격리 경계",
    "같은 네임스페이스 안 Controller Pod 와 Agent Pod, K8s API 서버, 외부 레지스트리 사이에서 허용 경로와 차단 경계, networkPolicy.enabled: true 범위와 별도 Egress·DNS 추가 범위를 대조하는 아키텍처 도식",
    lead="차트 기본은 꺼짐(networkPolicy.enabled: false) · 켜면 수신(Ingress)만 제어하며 Egress·DNS(53)·비특권 설정은 별도 추가",
)


def est_w(txt, size=11):
    return sum(size * (1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.62) for ch in str(txt))


def zone(x, y, w, h, label, c=MUTED, stroke=None):
    st = stroke or f"{INK}33"
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{st}" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    size = 13 if kr else 12
    tw = est_w(label, size) + 16
    d.o.append(f'<rect x="{x + 12}" y="{y - 10}" width="{tw:.0f}" height="20" fill="{PAPER}"/>')
    d.t(x + 20, y + 4, label, size, c, KR if kr else MONO, "start", 600)


def stop_x(cx, cy, vertical=True, c=BAD):
    if vertical:
        d.line(cx, cy - 10, cx, cy + 10, c, 2.0)
    else:
        d.line(cx - 10, cy, cx + 10, cy, c, 2.0)
    d.line(cx - 6, cy - 6, cx + 6, cy + 6, c, 1.8)
    d.line(cx + 6, cy - 6, cx - 6, cy + 6, c, 1.8)


# ── 1. 2 Trust Zones (같은 네임스페이스 JENKINS NS + 외부/API) ───────────────
# 좌·중 통합(JENKINS NS): 20..604 (w=584), 우(API·외부): 724..940 (w=216)
# 좌 열: 36..252 (w=216), 간격 100px (252..352), 중 열: 352..588 (w=236)
zone(20, 156, 584, 340, "JENKINS NS (같은 네임스페이스)", ACC, stroke=ACC)
zone(708, 156, 232, 340, "CLUSTER API · EXTERNAL")

# ── 2. Orthogonal Paths (all straight / right-angle, 0 crossings) ────────────
# (1) 허용 · 제어면: Controller Pod 상단 오른쪽(216) → 상단 통로 y=118 → K8s API 상단 오른쪽(912)
#     존 라벨(JENKINS NS x=32..270, CLUSTER API x=720..900)을 피해 수직선을 세우고 라벨은 선 위(y=106)에 배치
d.arrow([(216, 188), (216, 118), (912, 118), (912, 186)], INFO, "info", 1.6)
d.t(564, 106, "Pod 생성 · pods/exec (SA: jenkins)", 13, INFO, KR, "middle", 600)

# (2) 허용 · NP 수신(TCP 50000 제한 / WS UI 포트 개방): Agent Pod → Controller Pod (수평 역연결)
d.arrow([(360, 240), (242, 240)], OK, "ok", 1.7)
d.t(300, 226, "역연결", 13, OK, KR, "middle", 600)
d.t(300, 258, "50000 / WS", 11, MUTED, MONO, "middle")
d.t(300, 275, "networkPolicy.", 11, OK, MONO, "middle")
d.t(300, 290, "enabled: true", 11, OK, MONO, "middle")

# (3) 차단 · SA 토큰 미마운트·권한 0: Agent Pod → K8s API (경계에서 정지)
d.path("M 588 240 L 652 240", BAD, 1.6, dash="4 3")
stop_x(660, 240, vertical=True, c=BAD)
d.t(660, 218, "차단", 13, BAD, KR, "middle", 600)
d.t(660, 264, "토큰 false", 11, BAD, MONO, "middle")
d.t(660, 282, "권한 0", 13, BAD, KR, "middle")

# (4) 허용 · 별도 Egress 추가 필요: Agent Pod → 외부 레지스트리 · SCM
#     세로선은 x=620, 라벨은 세로선 오른쪽 x=630(start 정렬)로 띄워 선 관통 0!
d.arrow([(588, 308), (618, 308), (618, 418), (722, 418)], WARN, "warn", 1.6, dash="5 4")
d.t(628, 348, "별도 Egress", 12, WARN, KR, "start", 600)
d.t(628, 366, "HTTPS 443", 11, MUTED, MONO, "start")
d.t(628, 384, "+ DNS 53", 11, MUTED, MONO, "start")

# (5) 차단 · NP 50000 수신: 비허용 Pod → Controller Pod (경계에서 정지)
d.path("M 138 392 L 138 352", BAD, 1.6, dash="4 3")
stop_x(138, 344, vertical=False, c=BAD)
d.t(154, 360, "수신 차단", 12, BAD, KR, "start", 600)
d.t(154, 378, "라벨 불일치", 12, MUTED, KR, "start")

# ── 3. Left Column: Controller Pod & Untrusted Pod ───────────────────────────
d.box(36, 188, 204, 132, PAPER2, INFO, 1.1, 6)
d.t(48, 206, "STS · SA: jenkins", 8, INFO, MONO, "start", 600)
d.t(138, 230, "Controller Pod", 14, INK, KR, weight=600)
d.t(138, 252, "schedule-agents Role", 11, INFO, MONO)
d.t(138, 276, "50000: 라벨 일치만", 12, OK, KR)
d.t(138, 298, "UI·WS: 전체 출발지 허용", 12, WARN, KR)

d.box(36, 392, 204, 88, PAPER, BAD, 1.0, 6)
d.t(48, 410, "UNTRUSTED POD", 8, BAD, MONO, "start", 600)
d.t(138, 434, "비허용 워크로드", 13, INK, KR, weight=600)
d.t(138, 454, "50000 수신 차단", 12, BAD, KR)
d.t(138, 472, "(networkPolicy.enabled: true)", 11, BAD, MONO)

# ── 4. Middle Column: Agent Pod & NP Scope (Focal) ───────────────────────────
d.tone(360, 188, 228, 148, ACC, r=6, op="14", sw=1.4)
d.t(372, 206, "DYNAMIC AGENT POD", 8, ACC, MONO, "start", 600)
d.t(474, 228, "Agent Pod (jnlp + 도구)", 14, INK, KR, weight=600)
d.t(474, 250, "추가 설정: SA create: true", 12, OK, KR)
d.t(474, 270, "jenkins-agent · 권한 0", 11, INK, MONO)
d.t(474, 290, "automountToken: false", 11, OK, MONO)
d.t(474, 310, "비-root · PSS Restricted", 12, MUTED, KR)
d.t(474, 328, "Jib (또는 별도 빌드 Pod kpack)", 11, MUTED, KR)

d.box(360, 364, 228, 116, PAPER2, RULE, 1.0, 6)
d.t(372, 382, "NETWORK POLICY SCOPE", 8, MUTED, MONO, "start", 600)
d.t(474, 404, "수신: DefaultDeny", 13, OK, KR, weight=600)
d.t(474, 424, "(networkPolicy.enabled: true)", 11, OK, MONO)
d.t(474, 446, "송신: 별도 Egress · DNS 53", 12, WARN, KR, weight=600)
d.t(474, 466, "CNI 플러그인 지원 필수", 12, MUTED, KR)

# 분리 Agent NS 안내 (외부 주석)
d.t(20, 516, "※ 분리 Agent NS: Agent 차단 미적용 · 50000 허용엔 namespaceLabels 필요", 12, MUTED, KR, "start")

# ── 5. Right Zone: Cluster API & External Boxes ──────────────────────────────
d.box(724, 188, 200, 120, PAPER2, INFO, 1.1, 6)
d.t(736, 206, "CONTROL PLANE", 8, INFO, MONO, "start", 600)
d.t(824, 230, "K8s API Server", 14, INK, MONO, weight=600)
d.t(824, 254, "Pod · PVC · pods/exec", 11, MUTED, MONO)
d.t(824, 276, "Controller SA 만 허용", 12, INFO, KR)

d.box(724, 364, 200, 116, PAPER2, WARN, 1.0, 6)
d.t(736, 382, "EXTERNAL TARGET", 8, WARN, MONO, "start", 600)
d.t(824, 406, "Git · OCI Registry", 13, INK, MONO, weight=600)
d.t(824, 430, "HTTPS 443 · 소스·이미지", 12, MUTED, KR)
d.t(824, 452, "별도 Egress 허용 대상", 12, WARN, KR)

# ── 6. Legend (폭 960 안으로 실제 폭 계산 배치) ───────────────────────────────
LY = 536
d.line(12, LY, W - 12, LY, RULE, 0.8)
d.t(12, LY + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 76
for lab, c in (
    ("허용 (기본 꺼짐 · false)", OK),
    ("제어면 RBAC", INFO),
    ("별도 추가 (Egress·DNS)", WARN),
    ("차단 (토큰·수신)", BAD),
    ("격리 핵심 (Agent)", ACC),
):
    d.o.append(f'<rect x="{lx}" y="{LY + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(lx + 20, LY + 22, lab, 11, MUTED, KR, "start")
    lx += int(36 + est_w(lab, 11))
assert lx < W - 12, lx

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.pod-isolation-boundary.svg"
d.save(str(out_path))
print("saved", out_path)

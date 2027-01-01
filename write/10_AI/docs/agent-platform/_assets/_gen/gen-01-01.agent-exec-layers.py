"""K8s 에이전트 실행 환경 5층 구조와 2가지 격리 경로 아키텍처 도식 생성기."""
# 사실 출처:
# - kubernetes-sigs/agent-sandbox docs/scope-and-layering.md (agents.x-k8s.io/v1beta1)
# - agent-substrate/substrate docs/concepts/architecture.md & docs/reference/api-guide.md (ate.dev/v1, ateworker)
# - opensandbox-group/OpenSandbox docs/architecture/index.md (execd, agent-sandbox provider)
# - ai-openshell/openshell docs/about/architecture.mdx & docs/kubernetes/setup.mdx (Supervisor, Agent Sandbox)
# 타입 스펙: type-architecture
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
except ModuleNotFoundError:
    PAPER = "#0D1117"
    PAPER2 = "#161B22"
    INK = "#F5F5F3"
    MUTED = "#8B98A9"
    SOFT = "#5E6B7E"
    RULE = "rgba(191,192,192,0.22)"
    ACC = "#F08A59"
    OK = "#3FB98C"
    WARN = "#E3B341"
    INFO = "#6A95D8"
    KR = "'Geist','Apple SD Gothic Neo','Noto Sans KR','Malgun Gothic',sans-serif"
    MONO = "'Geist Mono','Noto Sans Mono CJK KR',monospace"

    def esc(t):
        return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    class D:
        def __init__(s, w, h, eyebrow, title, desc, lead=None):
            s.w, s.h = w, h
            s.o = []
            s.o.append(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-labelledby="dt dd">'
            )
            s.o.append("<defs>")
            for n, c in (("ar", MUTED), ("ok", OK), ("warn", WARN), ("info", INFO), ("acc", ACC), ("soft", SOFT)):
                s.o.append(
                    f'<marker id="{n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
                    f'<path d="M0 0 L8 4 L0 8 z" fill="{c}"/></marker>'
                )
            s.o.append("</defs>")
            s.o.append(f'<title id="dt">{esc(title)}</title><desc id="dd">{esc(desc)}</desc>')
            s.o.append(f'<rect width="{w}" height="{h}" fill="{PAPER}"/>')
            s.o.append(
                f'<text x="12" y="26" font-family="{MONO}" font-size="8" letter-spacing="0.18em" fill="{SOFT}">{esc(eyebrow)}</text>'
            )
            s.o.append(
                f'<text x="12" y="52" font-family="{KR}" font-size="20" font-weight="600" fill="{INK}">{esc(title)}</text>'
            )
            if lead:
                s.o.append(
                    f'<text x="12" y="74" font-family="{KR}" font-size="11" fill="{MUTED}">{esc(lead)}</text>'
                )

        def box(s, x, y, w, h, fill=PAPER2, stroke=RULE, sw=0.9, r=6):
            s.o.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            )

        def tone(s, x, y, w, h, c, r=6, op="14", sw=1.2):
            s.o.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
            )

        def t(s, x, y, txt, size=12, fill=INK, fam=None, anchor="middle", weight=400, op=None):
            fam = fam or KR
            a = f' opacity="{op}"' if op else ""
            s.o.append(
                f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}"{a}>{esc(txt)}</text>'
            )

        def line(s, x1, y1, x2, y2, c=RULE, sw=0.8, dash=None):
            d_attr = f' stroke-dasharray="{dash}"' if dash else ""
            s.o.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d_attr}/>'
            )

        def path(s, d_str, c=MUTED, sw=1.4, m=None, dash=None):
            mk = f' marker-end="url(#{m})"' if m else ""
            ds = f' stroke-dasharray="{dash}"' if dash else ""
            s.o.append(f'<path d="{d_str}" fill="none" stroke="{c}" stroke-width="{sw}"{mk}{ds}/>')

        def zone(s, x, y, w, h, label, size=12, c=MUTED):
            s.o.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
            )
            kr = any("가" <= ch <= "힣" for ch in str(label))
            tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
            s.o.append(f'<rect x="{x+12}" y="{y-size*0.75}" width="{tw}" height="{size*1.5}" fill="{PAPER}"/>')
            s.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)

        def legend(s, y, items):
            s.line(12, y, s.w - 48, y, RULE, 0.8)
            s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
            x = 100
            for lab, c in items:
                s.o.append(
                    f'<rect x="{x}" y="{y+12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
                )
                s.t(x + 22, y + 22, lab, 11, MUTED, KR, "start")
                x += 44 + len(lab) * 13

        def save(s, p):
            s.o.append("</svg>")
            Path(p).write_text("\n".join(s.o), encoding="utf-8")
            return p


W, H = 960, 720
d = D(
    W,
    H,
    "K8S AGENT EXECUTION · 5 LAYERS & 2 ISOLATION PATHS",
    "K8s 에이전트 실행 5층과 2가지 격리 경로",
    "상위 에이전트 요청이 왼쪽 경로 A(OpenSandbox·OpenShell -> Agent Sandbox CRD -> Sandbox Pod RuntimeClass -> 노드 gVisor·Kata)와 오른쪽 경로 B(Agent Substrate -> atelet -> 일반 ateworker Pod 내부 runsc·Kata 직접 실행)로 분기하는 5층 구조",
    lead="경로 A는 Agent Sandbox와 RuntimeClass를 거치고, 경로 B는 일반 워커 파드 안에서 런타임을 직접 실행합니다",
)


def step_badge(cx, cy, label, c):
    # 원형 배지로 번호가 완전히 감싸지게 반지름 13 확보
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="13" fill="{PAPER}" stroke="{c}" stroke-width="1.3"/>')
    d.t(cx, cy + 4, label, 11, c, MONO, "middle", 600)


# 좌표 상수 (모두 4의 배수)
LX, RW = 48, 416
RX = 496
CX_A = LX + RW // 2  # 256
CX_B = RX + RW // 2  # 704

# 1. 실제 실행·권한 경계 3단 구획 (z-order: 최하단, flat 3 zones)
d.zone(20, 152, 920, 200, "제어 · 정책 계층", 13, MUTED)
d.zone(20, 404, 920, 96, "파드 실행 경계", 13, MUTED)
d.zone(20, 552, 920, 96, "5층 격리 런타임", 13, MUTED)

# 2. 직교 화살표 (z-order: 존 다음, 노드 이전)
# 시작 트리거 -> 경로 A / 경로 B 분기 (출구 포트 16px 분리, 직교 꺾임 r=8)
d.path(f"M 472 120 V 124 Q 472 132 464 132 H {CX_A+8} Q {CX_A} 132 {CX_A} 140 V 180", INFO, 1.4, m="info")
d.path(f"M 488 120 V 124 Q 488 132 496 132 H {CX_B-8} Q {CX_B} 132 {CX_B} 140 V 180", WARN, 1.4, m="warn")

# 경로 A 수직 화살표 (A1, A2, A3)
d.path(f"M {CX_A} 236 V 280", OK, 1.5, m="ok")
d.path(f"M {CX_A} 336 V 428", OK, 1.5, m="ok")
d.path(f"M {CX_A} 484 V 576", OK, 1.5, m="ok")

# 경로 B 수직 화살표 (B1, B2, B3)
d.path(f"M {CX_B} 236 V 280", WARN, 1.5, m="warn")
d.path(f"M {CX_B} 336 V 428", ACC, 1.6, m="acc")
d.path(f"M {CX_B} 484 V 576", ACC, 1.6, m="acc")

# 3. 노드 배치 (z-order: 최상단)
# 시작 요청 트리거
d.tone(332, 92, 296, 28, INFO, r=14, op="18", sw=1.2)
d.t(480, 111, "시작: 에이전트 코드 실행 요청", 13, INFO, KR, "middle", 600)

# Zone 1 - 경로 A (왼쪽)
d.tone(LX, 184, RW, 52, INFO, r=6, op="12", sw=1.1)
d.t(CX_A, 206, "1·2층  OpenSandbox · OpenShell", 13, INK, KR, "middle", 600)
d.t(CX_A, 224, "execd API · Supervisor 정책", 13, MUTED, KR, "middle")

d.tone(LX, 284, RW, 52, OK, r=6, op="12", sw=1.1)
d.t(CX_A, 306, "3층  Agent Sandbox (v1beta1)", 13, INK, KR, "middle", 600)
d.t(CX_A, 324, "Sandbox · SandboxWarmPool CRD", 11, MUTED, MONO, "middle")

# Zone 1 - 경로 B (오른쪽)
d.tone(RX, 184, RW, 52, WARN, r=6, op="12", sw=1.1)
d.t(CX_B, 206, "4층  Agent Substrate (v1.1)", 13, INK, KR, "middle", 600)
d.t(CX_B, 224, "ate-api-server · PG · WorkerPool", 11, MUTED, MONO, "middle")

d.tone(RX, 284, RW, 52, WARN, r=6, op="12", sw=1.1)
d.t(CX_B, 306, "노드 감독자  atelet", 13, INK, KR, "middle", 600)
d.t(CX_B, 324, "DaemonSet · 로컬 스냅샷 캐시", 13, MUTED, KR, "middle")

# Zone 2 - 파드 실행 경계
d.tone(LX, 432, RW, 52, OK, r=6, op="12", sw=1.1)
d.t(CX_A, 454, "Sandbox Pod (세션 1:1)", 13, INK, KR, "middle", 600)
d.t(CX_A, 472, "runtimeClassName: gvisor | kata", 11, OK, MONO, "middle")

# Focal 1곳: ateworker Pod (RuntimeClass 미경유 직접 실행 전환점)
d.tone(RX, 432, RW, 52, ACC, r=6, op="18", sw=1.6)
d.t(CX_B, 454, "ateworker Pod (RuntimeClass 미경유)", 13, ACC, KR, "middle", 600)
d.t(CX_B, 472, "일반 파드 · SYS_ADMIN · 다중 Actor", 13, INK, KR, "middle")

# Zone 3 - 5층 격리 런타임
d.box(LX, 580, RW, 52, PAPER2, INFO, 1.1, 6)
d.t(CX_A, 602, "containerd -> runsc / Kata VM", 12, INK, MONO, "middle", 600)
d.t(CX_A, 620, "노드 RuntimeClass 격리", 13, MUTED, KR, "middle")

d.box(RX, 580, RW, 52, PAPER2, WARN, 1.1, 6)
d.t(CX_B, 602, "파드 내 runsc / Kata + CHV", 13, INK, KR, "middle", 600)
d.t(CX_B, 620, "호스트 커널 · /dev/kvm", 13, MUTED, KR, "middle")

# 4. 화살표 번호 배지 + 우측 라벨 (선에서 16px+ 이격, 선과 겹침 0)
step_badge(CX_A - 28, 258, "A1", OK)
d.t(CX_A + 16, 262, "SandboxClaim 생성", 13, OK, KR, "start")

step_badge(CX_A - 28, 376, "A2", OK)
d.t(CX_A + 16, 380, "격리 파드 생성", 13, OK, KR, "start")

step_badge(CX_A - 28, 524, "A3", OK)
d.t(CX_A + 16, 528, "CRI 핸들러 분기", 13, OK, KR, "start")

step_badge(CX_B - 28, 258, "B1", WARN)
d.t(CX_B + 16, 262, "Actor 복원 지시", 13, WARN, KR, "start")

step_badge(CX_B - 28, 376, "B2", ACC)
d.t(CX_B + 16, 380, "RestoreWorkload", 11, ACC, MONO, "start")

step_badge(CX_B - 28, 524, "B3", ACC)
d.t(CX_B + 16, 528, "파드 내 직접 구동", 13, ACC, KR, "start")

# 5. 범례 (바닥 여유 24px >= 16px)
d.legend(
    676,
    [
        ("진입 · 공통", INFO),
        ("경로 A (RuntimeClass)", OK),
        ("경로 B (Substrate)", WARN),
        ("직접 실행 전환", ACC),
    ],
)

d.save(str(_HERE.parent / "01-01.agent-exec-layers.svg"))

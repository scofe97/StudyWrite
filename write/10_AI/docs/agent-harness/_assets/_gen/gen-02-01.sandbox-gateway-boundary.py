"""Agent Sandbox와 agentgateway 이중 격리 경계 아키텍처 생성기."""
# 사실 출처: kubernetes-sigs/agent-sandbox (v1.0.15, api/v1beta1 & extensions/api/v1beta1, threat_model.md),
#           agentgateway (v1.9.0, traffic_plugin.go, agentgateway.dev/docs/kubernetes/latest/)
# 타입 스펙: type-architecture
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

PAPER = "#0D1117"
PAPER2 = "#161B22"
INK = "#F5F5F3"
MUTED = "#8B98A9"
SOFT = "#5E6B7E"
RULE = "rgba(191,192,192,0.22)"
ACC = "#F08A59"
OK = "#3FB98C"
WARN = "#E3B341"
BAD = "#F0616D"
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
        for n, c in (
            ("ar", MUTED),
            ("ok", OK),
            ("warn", WARN),
            ("bad", BAD),
            ("info", INFO),
            ("acc", ACC),
            ("soft", SOFT),
        ):
            s.o.append(
                f'<marker id="{n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{c}"/></marker>'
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
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def box(s, x, y, w, h, fill=PAPER2, stroke=RULE, sw=0.9, r=6):
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    def tone(s, x, y, w, h, c, r=6, op="14", sw=1.2):
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )

    def t(s, x, y, txt, size=13, fill=INK, fam=None, anchor="middle", weight=400, op=None):
        fam = fam or KR
        a = f' opacity="{op}"' if op else ""
        s.o.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}"{a}>{esc(txt)}</text>'
        )

    def line(s, x1, y1, x2, y2, c=RULE, sw=0.8, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d_attr}/>')

    def arrow(s, pts, c=MUTED, m="ar", sw=1.4, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(pts))
        s.o.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}" marker-end="url(#{m})"{d_attr}/>')

    def path(s, pts, c=MUTED, sw=1.4, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(pts))
        s.o.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}"{d_attr}/>')

    def zone(s, x, y, w, h, label, size=13, c=MUTED):
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = any("가" <= ch <= "힣" for ch in str(label))
        tw = sum(size * 1.0 if "가" <= ch <= "힣" else size * 0.62 for ch in str(label)) + 16
        s.o.append(f'<rect x="{x + 12}" y="{y - size * 0.75}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>')
        s.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)

    def legend(s, y, items):
        s.line(12, y, s.w - 24, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            w_est = sum(13.0 if "가" <= ch <= "힣" else 8.0 for ch in lab)
            x += 44 + int(w_est)

    def save(s, p):
        s.o.append("</svg>")
        open(p, "w", encoding="utf-8").write("\n".join(s.o))
        return p


W, H = 960, 720

d = D(
    W,
    H,
    "AGENT HARNESS · SECURE PAVED ROAD ARCHITECTURE",
    "Agent Sandbox와 agentgateway 이중 격리 경계",
    "제어 평면에서 SandboxClaim으로 예열 파드를 채택하고 게이트웨이 컨트롤러가 JWKS와 Secret을 xDS로 사전 동기화한다. Sandbox Pod는 원시 키 없이 단명 projected JWT만 들고 agentgateway로 요청하며 내부 CoreDNS 53만 예외 허용된다. agentgateway는 MCP 3단 통제와 LLM 통제를 분리 평가한 뒤 허용 요청에만 IdP 토큰 교환 또는 Secret으로 키를 치환해 외부 MCP와 LLM으로 보내고 직접 외부 유출은 NetworkPolicy가 차단한다.",
    lead="실행 격리 존에서 원시 키를 제거하고, MCP·LLM 외부 호출을 agentgateway 경계에서 분리 통제·치환합니다",
)

# ── 1. ZONES (z-order: zones FIRST, before arrows and nodes) ────────────────
d.zone(20, 108, 920, 100, "제어 평면 · 내부 DNS", 13, MUTED)
d.zone(20, 260, 240, 316, "격리 샌드박스 존", 13, WARN)
d.zone(356, 260, 252, 316, "agentgateway 브로커 존", 13, ACC)
d.zone(696, 260, 244, 316, "외부 네트워크 존", 13, OK)

# ── 2. ARROWS ───────────────────────────────────────────────────────────────
# Arrow 1: C1 (SandboxClaim) -> Sandbox Pod (x=184, right of Zone 2 title)
d.arrow([(184, 196), (184, 288)], INFO, "info", 1.5)
d.t(174, 236, "1 파드 채택", 13, INFO, KR, "end", 600)

# Allowed DNS path: Sandbox Pod -> CoreDNS (53) (y=312 -> x=292 -> up to y=196)
d.arrow([(232, 312), (292, 312), (292, 196)], OK, "ok", 1.4)
d.t(300, 236, "DNS 53", 11, OK, MONO, "start", 600)

# Control pre-sync: C2 (controller) -> agentgateway (x=548, right of Zone 3 title)
d.arrow([(548, 196), (548, 288)], INFO, "info", 1.3, dash="5 4")
d.t(538, 236, "xDS: JWKS·Secret", 11, INFO, MONO, "end", 400)

# Runtime Token Exchange: agentgateway -> IdP (gutter y=232 -> up to C3 at x=818)
d.arrow([(580, 288), (580, 232), (818, 232), (818, 196)], INFO, "info", 1.3, dash="5 4")
d.t(704, 222, "토큰 교환 (RFC 8693)", 13, MUTED, KR, "middle", 400)

# Arrow 2: Sandbox Pod -> agentgateway (y=356, strictly below DNS y=312)
d.arrow([(232, 356), (372, 356)], ACC, "acc", 1.6)
d.t(302, 344, "2 단명 JWT", 13, ACC, KR, "middle", 600)

# Arrow 3: agentgateway -> Credential Broker (y=464 -> y=496)
d.arrow([(482, 464), (482, 496)], OK, "ok", 1.5)
d.t(494, 484, "3 인가 통과", 13, OK, KR, "start", 600)

# Arrow 4a & 4b: Credential Broker -> External MCP / LLM (spine x=632)
d.arrow([(592, 528), (632, 528), (632, 320), (712, 320)], OK, "ok", 1.6)
d.t(640, 308, "4a MCP", 11, OK, MONO, "start", 600)

d.arrow([(632, 412), (712, 412)], OK, "ok", 1.6)
d.t(640, 400, "4b LLM", 11, OK, MONO, "start", 600)

# Arrow 5a (blocked egress attempt inside Zone 2): Sandbox Pod -> NetworkPolicy
d.arrow([(232, 376), (248, 376), (248, 524), (232, 524)], BAD, "bad", 1.5, dash="5 4")

# Blocked Path 5b: Drop X sits directly at Sandbox Zone exit (x=276)
d.path([(132, 560), (132, 620), (264, 620)], BAD, 1.5, dash="5 4")
d.path([(288, 620), (818, 620), (818, 560)], SOFT, 1.2, dash="3 5")
d.line(268, 612, 284, 628, BAD, 2.2)
d.line(284, 612, 268, 628, BAD, 2.2)
d.t(488, 604, "5 직접 외부 유출 차단 (NetworkPolicy Drop)", 13, BAD, KR, "middle", 600)

# ── 3. NODES ────────────────────────────────────────────────────────────────
# Zone 1 Nodes (y=132, h=64)
d.tone(32, 132, 188, 64, INFO, r=6, op="14", sw=1.3)
d.t(126, 156, "시작: SandboxClaim", 13, INFO, KR, "middle", 600)
d.t(126, 178, "WarmPool · Template", 11, MUTED, MONO, "middle", 400)

d.box(236, 132, 116, 64, PAPER2, OK, 1.1, 6)
d.t(294, 156, "CoreDNS", 13, OK, MONO, "middle", 600)
d.t(294, 178, "내부 53 허용", 13, MUTED, KR, "middle", 400)

d.box(372, 132, 220, 64, PAPER2, INFO, 1.1, 6)
d.t(482, 156, "게이트웨이 컨트롤러", 13, INK, KR, "middle", 600)
d.t(482, 178, "JWKS · Secret 사전 동기화", 13, MUTED, KR, "middle", 400)

d.box(712, 132, 212, 64, PAPER2, INFO, 1.1, 6)
d.t(818, 156, "IdP · 연합 STS", 13, INK, KR, "middle", 600)
d.t(818, 178, "요청 시점 토큰 교환", 13, MUTED, KR, "middle", 400)

# Zone 2 Nodes (x=36, w=196)
d.tone(36, 288, 196, 96, WARN, r=6, op="14", sw=1.3)
d.t(134, 314, "Sandbox Pod", 13, WARN, MONO, "middle", 600)
d.t(134, 340, "gVisor · Kata (키 없음)", 13, INK, KR, "middle", 400)
d.t(134, 366, "단명 projected JWT", 13, MUTED, KR, "middle", 400)

# PVC in neutral style (RULE border, NOT INFO blue)
d.box(36, 404, 196, 56, PAPER2, RULE, 1.1, 6)
d.t(134, 428, "PVC 워크스페이스", 13, INK, KR, "middle", 600)
d.t(134, 448, "Suspended 시 유지", 13, MUTED, KR, "middle", 400)

d.tone(36, 496, 196, 64, BAD, r=6, op="14", sw=1.3)
d.t(134, 520, "NetworkPolicy", 13, BAD, MONO, "middle", 600)
d.t(134, 542, "게이트웨이·DNS 외 차단", 13, MUTED, KR, "middle", 400)

# Zone 3 Nodes (x=372, w=220) — separated MCP vs LLM sub-cards
d.tone(372, 288, 220, 176, ACC, r=6, op="1A", sw=1.6)
d.t(482, 312, "agentgateway (Rust)", 13, ACC, MONO, "middle", 600)
d.t(482, 334, "jwtAuthentication 검증", 13, INK, KR, "middle", 400)

d.box(380, 348, 204, 48, PAPER2, RULE, 0.9, 4)
d.t(482, 368, "MCP: 3단 도구 통제", 13, INK, KR, "middle", 600)
d.t(482, 386, "condition·Guardrails·authz", 11, MUTED, MONO, "middle", 400)

d.box(380, 404, 204, 48, PAPER2, RULE, 0.9, 4)
d.t(482, 424, "LLM: 예산 · 가드", 13, INK, KR, "middle", 600)
d.t(482, 442, "Tokens 예산 · promptGuard", 13, MUTED, KR, "middle", 400)

d.tone(372, 496, 220, 64, OK, r=6, op="14", sw=1.3)
d.t(482, 520, "자격증명 브로커링", 13, OK, KR, "middle", 600)
d.t(482, 542, "secretRef · TokenExchange", 11, MUTED, MONO, "middle", 400)

# Zone 4 Nodes (x=712, w=212)
d.box(712, 288, 212, 68, PAPER2, OK, 1.2, 6)
d.t(818, 314, "외부 MCP 서버", 13, INK, KR, "middle", 600)
d.t(818, 338, "Streamable HTTP 통합", 13, MUTED, KR, "middle", 400)

d.box(712, 380, 212, 68, PAPER2, OK, 1.2, 6)
d.t(818, 406, "LLM 공급자", 13, INK, KR, "middle", 600)
d.t(818, 430, "ai.groups 우선 폴백", 13, MUTED, KR, "middle", 400)

d.tone(712, 496, 212, 64, BAD, r=6, op="14", sw=1.2)
d.t(818, 520, "임의 외부 호스트", 13, BAD, KR, "middle", 600)
d.t(818, 542, "직접 연결 불가", 13, MUTED, KR, "middle", 400)

# ── 4. LEGEND ───────────────────────────────────────────────────────────────
LEG_Y = 660
d.legend(
    LEG_Y,
    [
        ("제어 · 동기화", INFO),
        ("비신뢰 실행 격리", WARN),
        ("정책 경계 (핵심)", ACC),
        ("허용 · 치환 경로", OK),
        ("차단 경로", BAD),
    ],
)

out_path = _HERE.parent / "02-01.sandbox-gateway-boundary.svg"
d.save(str(out_path))

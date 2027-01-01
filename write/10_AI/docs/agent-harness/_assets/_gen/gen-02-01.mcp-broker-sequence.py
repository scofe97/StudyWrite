"""agentgateway MCP 정책 평가와 자격증명 브로커링 시퀀스 생성기."""
# 사실 출처: agentgateway v1.9.0 (traffic_plugin.go, mcp/guardrails/about.md, mcp/tool-access.md,
#           security/authorization/mcp-authz.md, security/extauth/jwt/setup.md,
#           security/backend-authn/token-exchange/standard.md)
# 타입 스펙: type-sequence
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


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


class SeqDoc:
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
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def t(s, x, y, txt, size=12, fill=INK, fam=None, anchor="middle", weight=400):
        fam = fam or fam_of(txt)
        s.o.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(txt)}</text>'
        )

    def line(s, x1, y1, x2, y2, c=RULE, sw=0.8, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d_attr}/>')

    def arrow(s, pts, c=MUTED, m="ar", sw=1.5, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(pts))
        s.o.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}" marker-end="url(#{m})"{d_attr}/>')

    def actor(s, cx, y0, w, h, title, sub, stroke=RULE, fill=PAPER2, title_c=INK, sw=1.2):
        s.o.append(
            f'<rect x="{cx - w // 2}" y="{y0}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        s.t(cx, y0 + 21, title, 13, title_c, fam_of(title), "middle", 600)
        s.t(cx, y0 + 40, sub, 12, MUTED, fam_of(sub), "middle", 400)

    def lifeline(s, cx, y1, y2):
        s.line(cx, y1, cx, y2, RULE, 1.0, "3 5")

    def activation(s, cx, y, h, stroke=MUTED):
        s.o.append(
            f'<rect x="{cx - 4}" y="{y}" width="8" height="{h}" rx="2" fill="{INK}12" stroke="{stroke}" stroke-width="0.9"/>'
        )

    def msg(s, x1, x2, y, label, c=INFO, m="info", dash=None, sub=None, lx=None):
        d_dir = 1 if x2 > x1 else -1
        s.arrow([(x1 + 8 * d_dir, y), (x2 - 10 * d_dir, y)], c, m, 1.5, dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        s.t(mx, y - 10, label, 12, c, fam_of(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, fam_of(sub), "middle", 400)

    def selfmsg(s, cx, y, label, sub=None, c=ACC, m="acc"):
        s.arrow([(cx + 6, y - 10), (cx + 44, y - 10), (cx + 44, y + 10), (cx + 10, y + 10)], c, m, 1.4)
        s.t(cx + 54, y - 2, label, 12, c, fam_of(label), "start", 600)
        if sub:
            sub_sz = 12 if fam_of(sub) == KR else 11
            s.t(cx + 54, y + 16, sub, sub_sz, MUTED, fam_of(sub), "start", 400)

    def alt_frame(s, x, y, w, h, div_y, guard1, guard2, gx):
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{INK}08" stroke="{INK}38" stroke-width="1"/>'
        )
        s.o.append(
            f'<rect x="{x}" y="{y}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
        )
        s.t(x + 22, y + 13, "ALT", 10, MUTED, MONO, "middle", 600)
        s.t(gx, y + 15, guard1, 12, OK, fam_of(guard1), "start", 600)
        s.line(x + 8, div_y, x + w - 8, div_y, f"{INK}33", 1.0, "4 3")
        s.t(gx, div_y + 20, guard2, 12, BAD, fam_of(guard2), "start", 600)

    def legend(s, y, items):
        s.line(12, y, s.w - 24, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 44 + int(w_est)

    def save(s, p):
        s.o.append("</svg>")
        open(p, "w", encoding="utf-8").write("\n".join(s.o))
        return p


W, H = 920, 884
X1, X2, X3, X4 = 104, 376, 628, 824
Y0, AH = 104, 52
BOT = 808

d = SeqDoc(
    W,
    H,
    "AGENTGATEWAY · MCP AUTHZ & CREDENTIAL BROKERING SEQUENCE",
    "MCP 도구 인가와 경계 자격증명 치환 흐름",
    "컨트롤러가 JWKS와 Secret을 xDS로 사전 동기화한 뒤, Sandbox Pod가 단명 JWT로 tools/call을 보내면 agentgateway가 로컬 JWKS로 토큰을 검증하고 preserveToken: true로 교환용 원 토큰을 유지한 채 3단 필터를 평가한다. 허용 시에만 IdP와 RFC 8693 토큰을 교환해 원 토큰을 치환하고 외부 MCP를 호출하며, 거부 시 업스트림 호출 없이 authz -32602, Guardrails 200 isError, 유상태 condition 변경 404를 반환한다.",
    lead="컨트롤러가 JWKS·Secret을 미리 동기화하고, 프록시는 preserveToken 유지·3단 평가 뒤 허용 요청만 토큰 교환합니다",
)

# 1. Lifelines
for cx in (X1, X2, X3, X4):
    d.lifeline(cx, Y0 + AH + 4, BOT)

# 2. ALT combined fragment frame (spans 허용 4a~8a and 차단 4b)
d.alt_frame(
    44,
    432,
    828,
    360,
    664,
    "[인가 허용 · Guardrails 통과]",
    "[조건 불일치 · 거부 · 차단]",
    124,
)

# 3. Activation bars
d.activation(X3, 184, 36, INFO)
d.activation(X1, 256, 528, WARN)
d.activation(X2, 260, 520, ACC)
d.activation(X3, 476, 56, INFO)
d.activation(X4, 560, 52, OK)

# 4. Actors (top row)
d.actor(X1, Y0, 176, AH, "Sandbox Pod", "단명 JWT 보유", WARN, f"{WARN}14", WARN, 1.3)
d.actor(X2, Y0, 192, AH, "agentgateway", "정책 · 브로커", ACC, f"{ACC}1A", ACC, 1.6)
d.actor(X3, Y0, 196, AH, "컨트롤러 · IdP", "xDS · 토큰 교환", INFO, PAPER2, INK, 1.2)
d.actor(X4, Y0, 164, AH, "외부 MCP 서버", "Streamable HTTP", OK, PAPER2, INK, 1.2)

# 5. Pre-sync (Step 0) vs Runtime Request divider
d.msg(X3, X2, 196, "0 사전 동기화: JWKS · Secret", INFO, "info", dash="5 4", sub="xDS (요청 전 완료)")
d.line(44, 236, 872, 236, RULE, 1.0, "6 4")

# 6. Runtime Messages (strict top -> down time flow)
d.msg(X1, X2, 268, "1 시작: tools/call", WARN, "warn", sub="Bearer projected JWT")

# 2 & 3: Self — JWT verify + preserveToken, then 3-stage filter
d.selfmsg(X2, 328, "2 JWT 검증 · preserveToken", "jwt.* 추출 · 교환용 유지", ACC, "acc")
d.selfmsg(X2, 384, "3 3단 필터 평가", "condition · Guardrails · authz", ACC, "acc")

# ALT Region 1: Allowed — runtime token exchange -> upstream call -> masked return
d.msg(X2, X3, 484, "4a 토큰 교환 (RFC 8693)", INFO, "info", sub="원 토큰 제거 · 대상 토큰 요청")
d.msg(X3, X2, 532, "5a 업스트림 토큰 반환", INFO, "info", dash="5 4")
d.msg(X2, X4, 572, "6a 치환 토큰 주입 · 호출", OK, "ok", lx=(X2 + X3) // 2)
d.msg(X4, X2, 608, "7a JSON-RPC 결과 반환", OK, "ok", dash="5 4", lx=(X3 + X4) // 2)
d.msg(X2, X1, 644, "8a 응답 마스킹 후 반환", ACC, "acc")

# ALT Region 2: Denied (3-way error code split, fits cleanly inside X1..X2 gap)
d.msg(X2, X1, 712, "4b 업스트림 미호출 · 차단", BAD, "bad", dash="5 4")
d.t((X1 + X2) // 2, 736, "authz: -32602 · 조건변경: 404", 12, MUTED, KR, "middle", 400)
d.t((X1 + X2) // 2, 756, "Guardrails: 200 (isError: true)", 11, MUTED, MONO, "middle", 400)

# 7. Legend
LEG_Y = 828
d.legend(
    LEG_Y,
    [
        ("비신뢰 호출", WARN),
        ("사전 동기화 · 교환", INFO),
        ("검증 · 핵심 반환", ACC),
        ("허용 · 업스트림", OK),
        ("차단 응답", BAD),
    ],
)

out_path = _HERE.parent / "02-01.mcp-broker-sequence.svg"
d.save(str(out_path))

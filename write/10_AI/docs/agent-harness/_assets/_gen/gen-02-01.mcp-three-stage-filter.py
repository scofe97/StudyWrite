"""agentgateway MCP 3단 필터 평가 순서와 차단 분기 흐름도 생성기."""
# 사실 출처: agentgateway v1.9.0 (mcp/guardrails/about.md, mcp/guardrails/processors.md,
#           mcp/virtual.md, security/authorization/mcp-authz.md)
# 타입 스펙: type-flowchart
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
BAD = "#F0616D"
INFO = "#6A95D8"
KR = "'Geist','Apple SD Gothic Neo','Noto Sans KR','Malgun Gothic',sans-serif"
MONO = "'Geist Mono','Noto Sans Mono CJK KR',monospace"


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


class FlowDoc:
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

    def oval(s, x, y, w, h, c, label, op="14", sw=1.3):
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )
        s.t(x + w // 2, y + h // 2 + 5, label, 13, c, fam_of(label), "middle", 600)

    def diamond(s, cx, cy, rx, ry, c, line1, line2=None, op="14", sw=1.3):
        pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
        s.o.append(
            f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )
        if line2:
            s.t(cx, cy - 3, line1, 12, c, fam_of(line1), "middle", 600)
            s.t(cx, cy + 15, line2, 12, MUTED, fam_of(line2), "middle", 400)
        else:
            s.t(cx, cy + 4, line1, 12, c, fam_of(line1), "middle", 600)

    def step(s, x, y, w, h, c, title, sub=None, op="14", sw=1.2, fill=None):
        f_col = fill if fill else f"{c}{op}"
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f_col}" stroke="{c}" stroke-width="{sw}"/>'
        )
        if sub:
            s.t(x + w // 2, y + 22, title, 13, c, fam_of(title), "middle", 600)
            s.t(x + w // 2, y + 42, sub, 12, MUTED, fam_of(sub), "middle", 400)
        else:
            s.t(x + w // 2, y + h // 2 + 4, title, 13, c, fam_of(title), "middle", 600)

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


W, H = 920, 764
CX = 256

d = FlowDoc(
    W,
    H,
    "AGENTGATEWAY · MCP THREE-STAGE FILTER FLOWCHART",
    "MCP 3단 필터 평가 순서와 차단 분기",
    "JWT 인증을 통과한 MCP 요청은 타깃 condition, 요청 mcpGuardrails, tools/call mcpAuthorization 세 관문을 차례로 통과한다. 어느 관문에서든 거부되면 업스트림을 부르지 않고 각각 404, 200 isError 또는 -32001, JSON-RPC -32602를 반환한다. 통과한 요청만 업스트림 MCP 서버에 도달하며, tools/list는 업스트림 응답 뒤 비인가 항목 제거와 응답 mcpGuardrails를 거쳐 클라이언트로 돌아간다.",
    lead="세 관문 중 어디서 업스트림 접촉 없이 멈추고, 어느 단계가 응답 후처리로 실행되는지 구분합니다",
)

# ── 1. ARROWS (drawn BEFORE shapes) ─────────────────────────────────────────
# Start -> Diamond 1
d.arrow([(CX, 144), (CX, 168)], INFO, "info", 1.5)

# Diamond 1 (condition) -> Down (예) & Right (아니오)
d.arrow([(CX, 256), (CX, 288)], OK, "ok", 1.5)
d.t(CX + 12, 276, "예", 12, OK, KR, "start", 600)
d.arrow([(396, 212), (556, 212)], BAD, "bad", 1.5, dash="5 4")
d.t(476, 200, "아니오", 12, BAD, KR, "middle", 600)

# Diamond 2 (request guardrails) -> Down (예) & Right (아니오)
d.arrow([(CX, 376), (CX, 408)], OK, "ok", 1.5)
d.t(CX + 12, 396, "예", 12, OK, KR, "start", 600)
d.arrow([(396, 332), (556, 332)], BAD, "bad", 1.5, dash="5 4")
d.t(476, 320, "아니오", 12, BAD, KR, "middle", 600)

# Diamond 3 (mcpAuthorization focal) -> Down (예 · tools/list) & Right (아니오)
d.arrow([(CX, 496), (CX, 532)], OK, "ok", 1.5)
d.t(CX + 12, 518, "예 · tools/list", 12, OK, KR, "start", 600)
d.arrow([(396, 452), (556, 452)], BAD, "bad", 1.5, dash="5 4")
d.t(476, 440, "아니오", 12, BAD, KR, "middle", 600)

# Bottom post-upstream horizontal flow: Step 4 -> Step 5 -> Step 6 -> End
d.arrow([(384, 560), (432, 560)], OK, "ok", 1.5)
d.arrow([(632, 560), (676, 560)], INFO, "info", 1.5)
d.arrow([(784, 588), (784, 632)], OK, "ok", 1.5)

# ── 2. NODES ────────────────────────────────────────────────────────────────
# Start Oval
d.oval(116, 104, 280, 40, INFO, "시작: JWT 인증 통과 (jwt.*)", op="14", sw=1.3)

# Decision Diamonds (CX=256, rx=140, ry=44)
d.diamond(CX, 212, 140, 44, INFO, "1 타깃 condition 일치?", "2개 이상 타깃 · selector")
d.diamond(CX, 332, 140, 44, INFO, "2 요청 mcpGuardrails?", "methods 일치 요청 검사")
d.diamond(CX, 452, 140, 44, ACC, "3 tools/call authz?", "CEL 허용 목록 대조", op="1A", sw=1.6)

# Pre-upstream Deny Boxes (right column, x=556, w=336, h=56)
d.step(556, 184, 336, 56, BAD, "업스트림 미호출 · 타깃 배제", "유상태 세션 중 변경 시 404")
d.step(556, 304, 336, 56, BAD, "업스트림 미호출 · 요청 차단", "tools/call: 200 isError / 기타: -32001")
d.step(556, 424, 336, 56, BAD, "업스트림 미호출 · 도구 거부", "JSON-RPC -32602 (목록 외 항목)")

# Post-upstream Action Steps (y=532, h=56)
d.step(128, 532, 256, 56, OK, "4 업스트림 MCP 호출", "단일 실행 · tools/list 팬아웃")
d.step(432, 532, 200, 56, INFO, "5 tools/list authz", "비인가 도구 목록 제거", fill=PAPER2)
d.step(676, 532, 216, 56, INFO, "6 응답 mcpGuardrails", "설명·결과 검사 및 마스킹", fill=PAPER2)

# End Oval
d.oval(676, 632, 216, 40, OK, "클라이언트 응답 반환", op="14", sw=1.3)

# ── 3. LEGEND ───────────────────────────────────────────────────────────────
LEG_Y = 708
d.legend(
    LEG_Y,
    [
        ("필터 · 후처리", INFO),
        ("핵심 인가 분기", ACC),
        ("허용 · 업스트림 도달", OK),
        ("사전 차단 (미호출)", BAD),
    ],
)

out_path = _HERE.parent / "02-01.mcp-three-stage-filter.svg"
d.save(str(out_path))

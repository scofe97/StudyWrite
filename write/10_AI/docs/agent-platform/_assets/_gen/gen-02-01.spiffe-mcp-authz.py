"""SPIFFE/SPIRE JWT-SVID와 Keycloak OAuth 2.1 기반 AI 게이트웨이 MCP 도구 인가 시퀀스."""
# 타입 스펙: type-sequence
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO
except ModuleNotFoundError:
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

    class D:
        def __init__(s, w, h, eyebrow, title, desc, lead=None):
            s.w, s.h = w, h
            s.o = []
            s.o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-labelledby="dt dd">')
            s.o.append('<defs>')
            for n, c in (("ar", MUTED), ("ok", OK), ("bad", BAD), ("info", INFO), ("acc", ACC), ("soft", SOFT)):
                s.o.append(f'<marker id="{n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{c}"/></marker>')
            s.o.append('</defs>')
            s.o.append(f'<title id="dt">{esc(title)}</title><desc id="dd">{esc(desc)}</desc>')
            s.o.append(f'<rect width="{w}" height="{h}" fill="{PAPER}"/>')
            s.o.append(f'<text x="12" y="26" font-family="{MONO}" font-size="8" letter-spacing="0.18em" fill="{SOFT}">{esc(eyebrow)}</text>')
            s.o.append(f'<text x="12" y="52" font-family="{KR}" font-size="20" font-weight="600" fill="{INK}">{esc(title)}</text>')
            if lead:
                s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="11" fill="{MUTED}">{esc(lead)}</text>')

        def box(s, x, y, w, h, fill=PAPER2, stroke=RULE, sw=0.9, r=6):
            s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

        def t(s, x, y, txt, size=13, fill=INK, fam=None, anchor="middle", weight=400, op=None):
            fam = fam or KR
            a = f' opacity="{op}"' if op else ""
            s.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}"{a}>{esc(txt)}</text>')

        def line(s, x1, y1, x2, y2, c=RULE, sw=0.8, dash=None):
            d = f' stroke-dasharray="{dash}"' if dash else ""
            s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d}/>')

        def path(s, d, c=MUTED, sw=1.4, m=None, dash=None):
            mk = f' marker-end="url(#{m})"' if m else ""
            ds = f' stroke-dasharray="{dash}"' if dash else ""
            s.o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}"{mk}{ds}/>')

        def legend(s, y, items):
            s.line(12, y, s.w - 48, y, RULE, 0.8)
            s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
            x = 100
            for lab, c in items:
                s.o.append(f'<rect x="{x}" y="{y+12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
                s.t(x + 22, y + 22, lab, 11, MUTED, KR, "start")
                x += 44 + len(lab) * 13

        def save(s, p):
            s.o.append('</svg>')
            open(p, "w", encoding="utf-8").write("\n".join(s.o))
            return p

    class Seq(D):
        pass


def is_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


class KrSeq(Seq):
    """한글 라벨은 KR 13px, 영문 프로토콜 식별자는 MONO 11px로 분리한다."""

    def lanes(self, names, y0=100, lane_w=156):
        self.LX = {}
        n = len(names)
        margin = 40
        span = (self.w - margin * 2) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = margin + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 21, nm, 13, INK, KR if is_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 40, sub, 11, MUTED, MONO, "middle")
        self.lane_top = y0 + 48
        return self.LX

    def rails(self, ybot):
        for x in self.LX.values():
            self.line(x, self.lane_top + 6, x, ybot, RULE, 1.0, "3 5")

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(f'<rect x="{x-4}" y="{y1}" width="8" height="{y2-y1}" fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>')

    def msg_kr(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sw=1.5, mx_override=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1+6*d} {y} L {x2-7*d} {y}", c, sw, m=mk, dash=dash)
        mx = mx_override if mx_override is not None else (x1 + x2) / 2
        sz = 13 if is_kr(label) else 11
        fam = KR if is_kr(label) else MONO
        tw = sum(13.0 if is_kr(ch) else 7.2 for ch in label) + 12
        self.o.append(f'<rect x="{mx-tw/2}" y="{y-22}" width="{tw}" height="17" rx="2" fill="{PAPER}"/>')
        self.t(mx, y - 9, label, sz, c, fam, "middle", 600)
        if sub:
            ssz = 13 if is_kr(sub) else 11
            sfam = KR if is_kr(sub) else MONO
            stw = sum(13.0 if is_kr(ch) else 6.8 for ch in sub) + 12
            self.o.append(f'<rect x="{mx-stw/2}" y="{y+5}" width="{stw}" height="17" rx="2" fill="{PAPER}"/>')
            self.t(mx, y + 18, sub, ssz, MUTED, sfam, "middle")

    def self_kr(self, a, label, y, c=MUTED, mk="ar", sub=None):
        x = self.LX[a]
        self.path(f"M {x+6} {y-10} L {x+44} {y-10} L {x+44} {y+10} L {x+7} {y+10}", c, 1.4, m=mk)
        sz = 13 if is_kr(label) else 11
        fam = KR if is_kr(label) else MONO
        tw = sum(13.0 if is_kr(ch) else 7.2 for ch in label) + 10
        self.o.append(f'<rect x="{x+50}" y="{y-15}" width="{tw}" height="18" rx="2" fill="{PAPER}"/>')
        self.t(x + 54, y - 1, label, sz, c, fam, "start", 600)
        if sub:
            ssz = 13 if is_kr(sub) else 11
            sfam = KR if is_kr(sub) else MONO
            stw = sum(13.0 if is_kr(ch) else 6.8 for ch in sub) + 10
            self.o.append(f'<rect x="{x+50}" y="{y+4}" width="{stw}" height="17" rx="2" fill="{PAPER}"/>')
            self.t(x + 54, y + 17, sub, ssz, MUTED, sfam, "start")


W, H = 960, 784
s = KrSeq(
    W, H,
    "SPIFFE/SPIRE · KEYCLOAK OAUTH 2.1 · MCP AUTHZ",
    "SPIFFE JWT-SVID와 Keycloak MCP 인가 시퀀스",
    "에이전트 파드가 SPIRE Agent에서 단기 JWT-SVID를 받아 Keycloak OAuth 2.1 액세스 토큰으로 교환하고, AI 게이트웨이의 스코프와 CEL 가드레일 검사를 거쳐 MCP 서버 도구를 실행하거나 403으로 차단되는 순서",
    lead="워크로드 신원(JWT-SVID)을 OAuth 2.1 리소스 한정 토큰으로 교환해 게이트웨이와 MCP 서버가 이중 검증합니다",
)

# 5개 레인 (margin=40, lane_w=156 -> 중심: 118, 299, 480, 661, 842)
s.lanes([
    ("에이전트 파드", "spiffe://.../agent"),
    ("SPIRE Agent", "Workload API · UDS"),
    ("Keycloak", "OAuth 2.1 · RFC 7523"),
    ("AI 게이트웨이", "CEL · OAuth2 Scope"),
    ("MCP 서버", "OAuth 2.1 Resource"),
], y0=100, lane_w=156)

s.rails(708)

# ALT 프레임 (x=52..908 -> 탭 52..92 는 레인1 활성화 막대 x=114..122 왼쪽으로 22px 이격!)
ALT_X, ALT_Y, ALT_W, ALT_H = 52, 492, 856, 204
DIV_Y = 604
s.o.append(f'<rect x="{ALT_X}" y="{ALT_Y}" width="{ALT_W}" height="{ALT_H}" rx="4" fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>')
s.o.append(f'<rect x="{ALT_X}" y="{ALT_Y}" width="40" height="18" rx="2" fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>')
s.t(ALT_X + 20, ALT_Y + 12, "ALT", 8, MUTED, MONO, "middle", 600)
s.line(ALT_X + 8, DIV_Y, ALT_X + ALT_W - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# 가드 라벨 (레인1 활성화 막대 x=122 오른쪽으로 16px 이격, x=138 시작)
s.o.append(f'<rect x="134" y="{ALT_Y+3}" width="184" height="19" rx="2" fill="{PAPER}"/>')
s.t(140, ALT_Y + 17, "[scope · CEL 가드레일 통과]", 13, OK, KR, "start", 600)

s.o.append(f'<rect x="134" y="{DIV_Y+6}" width="176" height="19" rx="2" fill="{PAPER}"/>')
s.t(140, DIV_Y + 20, "[스코프 부족 · 정책 위반]", 13, BAD, KR, "start", 600)

# Activation bars (레인 중심 118, 299, 480, 661, 842 -> +-4px)
s.act("에이전트 파드", 196, 680)
s.act("SPIRE Agent", 204, 260)
s.act("Keycloak", 300, 404)
s.act("AI 게이트웨이", 440, 680)
s.act("MCP 서버", 532, 588)

# 시작 표지
s.t(s.LX["에이전트 파드"], 180, "시작: 도구 호출", 13, INFO, KR, "middle", 600)

# 1: 에이전트 -> SPIRE Agent (Workload API)
s.msg_kr("에이전트 파드", "SPIRE Agent", "1 FetchJWTSVID", 208, INFO, mk="info", sub="UDS · aud=keycloak")

# 2: SPIRE Agent -> 에이전트 (JWT-SVID)
s.msg_kr("SPIRE Agent", "에이전트 파드", "2 JWT-SVID 반환", 256, INFO, mk="info", dash="4 3", sub="단기 서명 신원")

# 3: 에이전트 -> Keycloak (mx=299 는 레인1(118)과 레인3(480) 정중앙, 활성화 막대와 80px+ 이격)
s.msg_kr("에이전트 파드", "Keycloak", "3 POST /token (jwt-bearer)", 304, INFO, mk="info", sub="assertion=SVID · resource=/mcp", mx_override=299)

# Keycloak 자체 서명 검증 (레인3=480 오른쪽 -> x=534..645, 레인4=661 과 16px+ 이격)
s.self_kr("Keycloak", "JWKS 검증", 348, OK, mk="ok", sub="OIDC /keys")

# 4: Keycloak -> 에이전트 (OAuth 2.1 Access Token)
s.msg_kr("Keycloak", "에이전트 파드", "4 Access Token 발급", 396, OK, mk="ok", dash="4 3", sub="aud=mcp · scope=mcp:tools", mx_override=299)

# 5: 에이전트 -> AI 게이트웨이 (mx=390 은 레인1(118)..레인4(661) 정중앙)
s.msg_kr("에이전트 파드", "AI 게이트웨이", "5 POST /mcp (tools/call)", 452, INFO, mk="info", sub="Bearer + Mcp-Method", mx_override=390)

# ALT 상단: 통과 경로
# 6: AI 게이트웨이 -> MCP 서버 (mx=751.5)
s.msg_kr("AI 게이트웨이", "MCP 서버", "6 검증 통과 · 도구 전달", 536, OK, mk="ok", sub="aud · scope 재검증")

# 7: MCP 서버 -> 에이전트 파드 (단일 coral 헤드라인 성공 응답, mx=390)
s.msg_kr("MCP 서버", "에이전트 파드", "7 200 도구 실행 결과", 580, ACC, mk="acc", dash="4 3", sw=1.7, sub="JSON-RPC 응답", mx_override=390)

# ALT 하단: 차단 경로
# 8: AI 게이트웨이 -> 에이전트 파드 (403 거부, mx=390)
s.msg_kr("AI 게이트웨이", "에이전트 파드", "8 403 요청 차단", 652, BAD, mk="bad", dash="4 3", sub="insufficient_scope · CEL 거부", mx_override=390)

# 범례 (바닥 여유 >= 24px)
s.legend(732, [
    ("신원·토큰 요청", INFO),
    ("토큰 검증·전달", OK),
    ("최종 도구 성공", ACC),
    ("정책·스코프 차단", BAD),
])

s.save(str(_HERE.parent / "02-01.spiffe-mcp-authz.svg"))

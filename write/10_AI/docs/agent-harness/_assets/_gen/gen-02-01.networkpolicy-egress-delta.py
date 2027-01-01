"""SandboxTemplate 기본 관리형 NetworkPolicy와 게이트웨이 봉쇄 정책 변화 도식 생성기."""
# 사실 출처: kubernetes-sigs/agent-sandbox v1.0.15
#           (extensions/controllers/sandboxtemplate_controller.go, utils.go, sandboxwarmpool_controller.go)
# 타입 스펙: type-architecture-delta — Before(기본 관리형 정책: 공용 인터넷 0.0.0.0/0 및 공용 DNS 8.8.8.8/1.1.1.1 열림,
#           agentgateway·CoreDNS 차단) · Changes(변화 원장) · After(봉쇄 정책: agentgateway:8080·CoreDNS:53만 허용,
#           공용 인터넷·사설 대역 차단, projected JWT 적용) 3패널을 전역 좌표로 동기화 대조한다(SVG transform 미사용).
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


class DeltaDoc:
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

    def box(s, x, y, w, h, fill=PAPER2, stroke=RULE, sw=1.0, r=6, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d_attr}/>'
        )

    def tone(s, x, y, w, h, c, r=6, op="14", sw=1.2, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        s.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"{d_attr}/>'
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

    def path(s, pts, c=MUTED, sw=1.4, dash=None):
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        p = " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(pts))
        s.o.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}"{d_attr}/>')

    def xmark(s, cx, cy, c=BAD):
        s.line(cx - 5, cy - 5, cx + 5, cy + 5, c, 2.0)
        s.line(cx + 5, cy - 5, cx - 5, cy + 5, c, 2.0)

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


W, H = 920, 660

# 3-panel geometry (left 304 · center 248 · right 304 · gap 16 · margin 16)
LX, PW = 16, 304
MX, MW = 336, 248
RX = 600

HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 444

# Synchronized vertical tiers across Before & After
Y1, H1 = 156, 80   # Sandbox Pod
Y2, H2 = 268, 80   # 공용 인터넷
Y3, H3 = 376, 80   # agentgateway:8080
Y4, H4 = 484, 80   # CoreDNS:53 · 사설 대역

d = DeltaDoc(
    W,
    H,
    "ARCHITECTURE DELTA · AGENT SANDBOX NETWORKPOLICY",
    "SandboxTemplate 기본 정책과 게이트웨이 봉쇄 정책 변화",
    "기본 관리형 NetworkPolicy는 공용 인터넷 0.0.0.0/0과 공용 DNS 8.8.8.8/1.1.1.1을 열고 내부 agentgateway와 CoreDNS를 막아 게이트웨이 우회가 일어난다. spec.networkPolicy를 덮어쓰면 공용 인터넷과 사설 대역을 막고 agentgateway:8080과 CoreDNS:53만 허용하며 projected JWT와 Recreate 템플릿 교체로 봉쇄를 완성한다.",
    lead="기본 정책은 공용 인터넷을 열고 내부 게이트웨이를 막으므로, spec.networkPolicy 덮어쓰기로 출구를 뒤집어야 합니다",
)

# ── 1. PANEL HEADERS & FRAMES ───────────────────────────────────────────────
for px, pw, title, col in (
    (LX, PW, "BEFORE · 기본 관리형 정책", BAD),
    (MX, MW, "CHANGES · 변화 원장", INK),
    (RX, PW, "AFTER · 봉쇄 정책", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2, RULE, 1.0, 6)
    d.t(px + pw // 2, HDR_Y + 23, title, 13, col, fam_of(title), "middle", 600)
    d.box(px, BODY_Y, pw, BODY_H, f"{INK}04", RULE, 1.0, 8)

# ── 2. ARROWS / SPINES (drawn BEFORE boxes) ─────────────────────────────────
# BEFORE bus spine at x = LX + 24 (40) -> targets start at x = LX + 64 (80), w=228
B_SP = LX + 24
B_TX = LX + 64
B_TW = 228

# Before: open path to Public Internet (BAD dashed = dangerous open egress!)
d.arrow([(B_SP, Y1 + H1), (B_SP, Y2 + H2 // 2), (B_TX, Y2 + H2 // 2)], BAD, "bad", 1.6, dash="5 4")
# Before: blocked stubs to agentgateway & CoreDNS
d.path([(B_SP, Y2 + H2 // 2), (B_SP, Y4 + H4 // 2)], SOFT, 1.2, dash="3 4")
d.path([(B_SP, Y3 + H3 // 2), (B_TX - 16, Y3 + H3 // 2)], SOFT, 1.2, dash="3 4")
d.xmark(B_TX - 10, Y3 + H3 // 2, BAD)
d.path([(B_SP, Y4 + H4 // 2), (B_TX - 16, Y4 + H4 // 2)], SOFT, 1.2, dash="3 4")
d.xmark(B_TX - 10, Y4 + H4 // 2, BAD)

# AFTER bus spine at x = RX + 24 (624) -> targets start at x = RX + 64 (664), w=228
A_SP = RX + 24
A_TX = RX + 64
A_TW = 228

# After: blocked stub to Public Internet
d.path([(A_SP, Y1 + H1), (A_SP, Y2 + H2 // 2)], OK, 1.5)
d.path([(A_SP, Y2 + H2 // 2), (A_TX - 16, Y2 + H2 // 2)], BAD, 1.3, dash="4 3")
d.xmark(A_TX - 10, Y2 + H2 // 2, BAD)
# After: open path to agentgateway:8080 (ACC focal!)
d.arrow([(A_SP, Y2 + H2 // 2), (A_SP, Y3 + H3 // 2), (A_TX, Y3 + H3 // 2)], ACC, "acc", 1.8)
# After: open path to CoreDNS:53 (OK)
d.arrow([(A_SP, Y3 + H3 // 2), (A_SP, Y4 + H4 // 2), (A_TX, Y4 + H4 // 2)], OK, "ok", 1.5)

# ── 3. BEFORE PANEL NODES ───────────────────────────────────────────────────
d.box(LX + 12, Y1, PW - 24, H1, PAPER2, RULE, 1.1, 6)
d.t(LX + PW // 2, Y1 + 26, "Sandbox Pod (기본값)", 13, INK, KR, "middle", 600)
d.t(LX + PW // 2, Y1 + 48, "dnsPolicy: None · 8.8.8.8", 11, BAD, MONO, "middle", 400)
d.t(LX + PW // 2, Y1 + 66, "API 토큰 미마운트 · 키 노출 주의", 12, MUTED, KR, "middle", 400)

d.tone(B_TX, Y2, B_TW, H2, BAD, r=6, op="14", sw=1.3, dash="5 4")
d.t(B_TX + B_TW // 2, Y2 + 26, "− 공용 인터넷 (허용됨)", 13, BAD, KR, "middle", 600)
d.t(B_TX + B_TW // 2, Y2 + 48, "0.0.0.0/0 · ::/0 전체 열림", 12, INK, KR, "middle", 400)
d.t(B_TX + B_TW // 2, Y2 + 66, "게이트웨이 우회 유출 위험", 12, BAD, KR, "middle", 400)

d.box(B_TX, Y3, B_TW, H3, PAPER2, RULE, 1.0, 6)
d.t(B_TX + B_TW // 2, Y3 + 28, "agentgateway:8080", 13, MUTED, MONO, "middle", 600)
d.t(B_TX + B_TW // 2, Y3 + 52, "차단 (RFC1918 제외 규칙)", 12, MUTED, KR, "middle", 400)

d.box(B_TX, Y4, B_TW, H4, PAPER2, RULE, 1.0, 6)
d.t(B_TX + B_TW // 2, Y4 + 28, "CoreDNS:53 · 사설 대역", 13, MUTED, KR, "middle", 600)
d.t(B_TX + B_TW // 2, Y4 + 52, "차단 (내부 DNS 불가)", 12, MUTED, KR, "middle", 400)

# ── 4. AFTER PANEL NODES ────────────────────────────────────────────────────
d.tone(RX + 12, Y1, PW - 24, H1, INFO, r=6, op="12", sw=1.1)
d.t(RX + PW // 2, Y1 + 26, "Sandbox Pod (봉쇄 적용)", 13, INK, KR, "middle", 600)
d.t(RX + PW // 2, Y1 + 48, "ClusterFirst · projected JWT", 11, INFO, MONO, "middle", 400)
d.t(RX + PW // 2, Y1 + 66, "gVisor · aud=agentgateway", 11, MUTED, MONO, "middle", 400)

d.box(A_TX, Y2, A_TW, H2, PAPER2, RULE, 1.0, 6)
d.t(A_TX + A_TW // 2, Y2 + 28, "공용 인터넷 (차단)", 13, MUTED, KR, "middle", 600)
d.t(A_TX + A_TW // 2, Y2 + 52, "직접 외부 연결 드롭", 12, MUTED, KR, "middle", 400)

# Focal: agentgateway:8080 (only external exit)
d.tone(A_TX, Y3, A_TW, H3, ACC, r=6, op="1A", sw=1.6)
d.t(A_TX + A_TW // 2, Y3 + 26, "+ agentgateway:8080", 13, ACC, MONO, "middle", 600)
d.t(A_TX + A_TW // 2, Y3 + 48, "허용 (유일 외부 출구)", 12, INK, KR, "middle", 600)
d.t(A_TX + A_TW // 2, Y3 + 66, "MCP · LLM 인가·키 치환", 12, MUTED, KR, "middle", 400)

d.tone(A_TX, Y4, A_TW, H4, OK, r=6, op="14", sw=1.2)
d.t(A_TX + A_TW // 2, Y4 + 26, "Δ CoreDNS:53 허용", 13, OK, KR, "middle", 600)
d.t(A_TX + A_TW // 2, Y4 + 48, "내부 서비스 이름만 해석", 12, INK, KR, "middle", 400)
d.t(A_TX + A_TW // 2, Y4 + 66, "기타 사설 대역 차단 유지", 12, MUTED, KR, "middle", 400)

# ── 5. CENTER PANEL: CHANGE LEDGER ──────────────────────────────────────────
CX = MX + 12
CW = MW - 24
CM = CX + CW // 2

ENTRIES = [
    ("REMOVED", "공용 인터넷", "0.0.0.0/0 · ::/0 차단", BAD, 156, 72),
    ("CHANGED", "DNS 리졸버", "8.8.8.8 → CoreDNS 53", INFO, 240, 72),
    ("ADDED", "게이트웨이 출구", "agentgateway:8080 허용", ACC, 324, 72),
    ("ADDED", "단명 JWT 마운트", "aud=agentgateway 10분", OK, 408, 72),
    ("REWIRED", "풀 템플릿 교체", "locked-agent-tpl·Recreate", OK, 492, 72),
]

for tag, head, sub, col, ey, eh in ENTRIES:
    d.tone(CX, ey, CW, eh, col, r=6, op="12", sw=1.1)
    d.t(CM, ey + 26, f"{tag} · {head}", 12, col, fam_of(head), "middle", 600)
    d.t(CM, ey + 50, sub, 12, MUTED, fam_of(sub), "middle", 400)

# ── 6. LEGEND ───────────────────────────────────────────────────────────────
LEG_Y = 604
d.legend(
    LEG_Y,
    [
        ("위험 허용 · 제거", BAD),
        ("DNS · 신원 변경", INFO),
        ("유일 출구 (핵심)", ACC),
        ("봉쇄 후 허용 경로", OK),
    ],
)

out_path = _HERE.parent / "02-01.networkpolicy-egress-delta.svg"
d.save(str(out_path))

"""AI 에이전트 게이트웨이 4갈래 트래픽 경계와 GAIE 추론 풀 연결 구조."""
# 타입 스펙: type-architecture
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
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
            s.o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-labelledby="dt dd">')
            s.o.append('<defs>')
            for n, c in (("ar", MUTED), ("ok", OK), ("warn", WARN), ("info", INFO), ("acc", ACC), ("soft", SOFT)):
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

        def tone(s, x, y, w, h, c, r=6, op="14", sw=1.2):
            s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>')

        def t(s, x, y, txt, size=13, fill=INK, fam=None, anchor="middle", weight=400, op=None):
            fam = fam or KR
            a = f' opacity="{op}"' if op else ""
            s.o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}"{a}>{esc(txt)}</text>')

        def line(s, x1, y1, x2, y2, c=RULE, sw=0.8, dash=None):
            d = f' stroke-dasharray="{dash}"' if dash else ""
            s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d}/>')

        def arrow(s, pts, c=MUTED, m="ar", sw=1.4, dash=None):
            d = f' stroke-dasharray="{dash}"' if dash else ""
            p = " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(pts))
            s.o.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}" marker-end="url(#{m})"{d}/>')

        def path(s, d, c=MUTED, sw=1.4, m=None, dash=None):
            mk = f' marker-end="url(#{m})"' if m else ""
            ds = f' stroke-dasharray="{dash}"' if dash else ""
            s.o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}"{mk}{ds}/>')

        def zone(s, x, y, w, h, label, size=12, c=MUTED):
            s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
            kr = any('가' <= ch <= '힣' for ch in str(label))
            tw = len(str(label)) * (size * 1.0 if kr else size * 0.62) + 16
            s.o.append(f'<rect x="{x+12}" y="{y-size*0.75}" width="{tw}" height="{size*1.5}" fill="{PAPER}"/>')
            s.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)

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


W, H = 960, 568
d = D(
    W, H,
    "AGENT PLATFORM · AI GATEWAY & GAIE BOUNDARY",
    "AI 에이전트 게이트웨이 4갈래 경계와 GAIE 분리",
    "에이전트 파드가 원시 API 키 없이 AI 에이전트 게이트웨이를 거쳐 외부 LLM API, 내부 GAIE InferencePool, ToolHive 격리 MCP 서버, 타 A2A 에이전트 4갈래로 트래픽을 분기하는 권한 경계 구조",
    lead="게이트웨이가 가상 키·예산·가드레일을 통제하고, 자체 GPU 파드 선택은 내부 GAIE InferencePool에 넘깁니다",
)


def badge(cx, cy, num, c):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 4, str(num), 11, c, MONO, "middle", 600)


# 1. 존 구획 (flat 3 zones, 4px grid)
d.zone(20, 104, 184, 384, "AGENT WORKLOAD", 12, MUTED)
d.zone(272, 104, 212, 384, "AI GATEWAY ZONE", 12, MUTED)
d.zone(568, 104, 372, 384, "UPSTREAM TARGETS", 12, MUTED)

# 2. 직교 화살표 (존 다음, 노드 이전 — 교차 0건, 대각선 0건)
d.arrow([(188, 296), (288, 296)], INFO, "info", 1.5)

# 4갈래 분기 (x=468 우측 변 4포트 -> 중앙 84px 통로 -> 타깃 좌측 변 x=584)
d.path("M 468 220 H 508 Q 516 220 516 212 V 176 Q 516 168 524 168 H 584", INFO, 1.5, m="info")
d.arrow([(468, 256), (584, 256)], OK, "ok", 1.5)
d.path("M 468 320 H 516 Q 524 320 524 328 V 336 Q 524 344 532 344 H 584", WARN, 1.5, m="warn")
d.path("M 468 356 H 496 Q 504 356 504 364 V 424 Q 504 432 512 432 H 584", INFO, 1.5, m="info")

# 3. 노드 박스 (최상단 z-order)
d.tone(36, 248, 152, 96, INFO, r=6, op="14", sw=1.2)
d.t(112, 276, "에이전트 파드", 13, INFO, KR, "middle", 600)
d.t(112, 300, "가상 키 · JWT-SVID", 13, INK, KR, "middle")
d.t(112, 324, "원시 키 미보유", 13, MUTED, KR, "middle")

# 단일 focal 1곳: AI 에이전트 게이트웨이
d.tone(288, 196, 180, 196, ACC, r=6, op="1A", sw=1.5)
d.t(378, 224, "AI 에이전트 게이트웨이", 13, ACC, KR, "middle", 600)
d.t(378, 246, "agentgateway · Agent Router", 10.5, MUTED, MONO, "middle")

d.box(300, 260, 156, 32, PAPER2, RULE, 0.9, r=4)
d.t(378, 281, "가상 키 · 원시 키 주입", 13, INK, KR, "middle")

d.box(300, 300, 156, 32, PAPER2, RULE, 0.9, r=4)
d.t(378, 321, "토큰 예산 · RPM/TPM", 13, INK, KR, "middle")

d.box(300, 340, 156, 32, PAPER2, RULE, 0.9, r=4)
d.t(378, 361, "입출력·도구 가드레일", 13, INK, KR, "middle")

# 4갈래 업스트림 타깃 (균일 높이 h=72, stride=88)
d.tone(584, 132, 340, 72, INFO, r=6, op="14", sw=1.2)
d.t(754, 160, "외부 상용 LLM API", 13, INFO, KR, "middle", 600)
d.t(754, 184, "HTTPS · Provider Key 주입 · 폴백", 13, MUTED, KR, "middle")

d.tone(584, 220, 340, 72, OK, r=6, op="14", sw=1.2)
d.t(754, 248, "내부 GAIE InferencePool", 13, OK, KR, "middle", 600)
d.t(754, 272, "EPP · KV 캐시·대기 큐 파드 선택", 13, MUTED, KR, "middle")

d.tone(584, 308, 340, 72, WARN, r=6, op="14", sw=1.2)
d.t(754, 336, "MCP 서버 (ToolHive · 오퍼레이터)", 13, WARN, KR, "middle", 600)
d.t(754, 360, "Streamable HTTP · OAuth 2.1 · 격리", 13, MUTED, KR, "middle")

d.tone(584, 396, 340, 72, INFO, r=6, op="14", sw=1.2)
d.t(754, 424, "타 에이전트 (A2A 1.0)", 13, INFO, KR, "middle", 600)
d.t(754, 448, "/.well-known/agent-card.json · Task", 11, MUTED, MONO, "middle")

# 4. 시작 요청 표지, 진입 라벨, 4갈래 번호 배지
d.t(112, 232, "시작: 에이전트 요청", 13, INFO, KR, "middle", 600)
d.t(238, 280, "가상 키", 13, INFO, KR, "middle", 600)

badge(548, 148, 1, INFO)
badge(548, 236, 2, OK)
badge(548, 324, 3, WARN)
badge(548, 412, 4, INFO)

# 5. 범례 (바닥 여유 24px 이상)
d.legend(516, [
    ("LLM · A2A 호출", INFO),
    ("게이트웨이 통제", ACC),
    ("내부 GAIE 추론", OK),
    ("MCP 도구 경계", WARN),
])

d.save(str(_HERE.parent / "02-01.agent-gateway-boundary.svg"))

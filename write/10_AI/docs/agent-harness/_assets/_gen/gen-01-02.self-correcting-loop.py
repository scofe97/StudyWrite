"""고정 목표 계약 기반 자기 교정 루프와 루브릭 분기 플로우차트 생성기."""
# 사실 출처: Anthropic Building Effective Agents (anthropic.com/research/building-effective-agents),
#           Anthropic Effective Harnesses for Long-Running Agents (anthropic.com/research/effective-harnesses-for-long-running-agents),
#           Claude Code Hooks/Goal (code.claude.com/docs/en/hooks, code.claude.com/docs/en/goal),
#           Imweb Tech AI Native Stage Case (tech.imweb.me/posts/build-stage-ai-native/)
# 타입 스펙: type-flowchart
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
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
                    f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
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
            s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d_attr}/>')

        def arrow(s, pts, c=MUTED, m="ar", sw=1.4, dash=None):
            d_attr = f' stroke-dasharray="{dash}"' if dash else ""
            p = " ".join(("M" if i == 0 else "L") + f" {x} {y}" for i, (x, y) in enumerate(pts))
            s.o.append(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}" marker-end="url(#{m})"{d_attr}/>')

        def legend(s, y, items):
            s.line(12, y, s.w - 24, y, RULE, 0.8)
            s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
            x = 84
            for lab, c in items:
                s.o.append(
                    f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
                )
                s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
                w_est = sum(12.0 if "가" <= ch <= "힣" else 7.2 for ch in lab)
                x += 44 + int(w_est)

        def save(s, p):
            s.o.append("</svg>")
            open(p, "w", encoding="utf-8").write("\n".join(s.o))
            return p


def diamond(d, cx, cy, dw, dh, fill=PAPER2, stroke=RULE, sw=1.2):
    pts = f"{cx},{cy - dh} {cx + dw},{cy} {cx},{cy + dh} {cx - dw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


W, H = 900, 740
CX = 408
RX = 648
RW = 228

d = D(
    W,
    H,
    "AGENT HARNESS · SELF-CORRECTING LOOP FLOWCHART",
    "목표 고정 자기 교정 루프와 루브릭 분기",
    "고정 목표 계약과 불변 제약을 입력해 실측 탐색과 최소 단위 실행을 거친 뒤 결정적 루브릭 종료 코드로 완료 승인, 목표 재정렬 재시도, 불변 경계 위반 시 STATUS blocked 사람 에스컬레이션으로 갈리는 플로우차트",
    lead="탐색과 실행 뒤 외부 루브릭 종료 코드로 완료·재정렬·사람 에스컬레이션을 가릅니다",
)

# 0. Start Oval (rx=24)
START_X, START_Y, START_W, START_H = CX - 124, 96, 248, 48
d.box(START_X, START_Y, START_W, START_H, fill=f"{INFO}14", stroke=INFO, sw=1.3, r=24)
d.t(CX, START_Y + 21, "시작: 고정 목표 계약", 13, INK, KR, "middle", 600)
d.t(CX, START_Y + 39, "불변 제약 · 종료 조건", 12, MUTED, KR, "middle", 400)

# Arrow 1: Start -> Step 1
S1_X, S1_Y, S1_W, S1_H = CX - 124, 180, 248, 52
d.arrow([(CX, START_Y + START_H), (CX, S1_Y)], INFO, "info", 1.4)
d.t(CX + 12, 166, "1 목표 고정", 12, INFO, KR, "start", 600)

# 1. Action Box: Explore / Measure
d.box(S1_X, S1_Y, S1_W, S1_H, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(CX, S1_Y + 22, "탐색 · 실측 조회", 13, INK, KR, "middle", 600)
d.t(CX, S1_Y + 42, "로그 · 설정 · 실제 응답", 12, MUTED, KR, "middle", 400)

# Arrow 2: Step 1 -> Step 2
S2_X, S2_Y, S2_W, S2_H = CX - 124, 272, 248, 52
d.arrow([(CX, S1_Y + S1_H), (CX, S2_Y)], INFO, "info", 1.4)
d.t(CX + 12, 256, "2 실측 근거", 12, INFO, KR, "start", 600)

# 2. Action Box: Minimal Change
d.box(S2_X, S2_Y, S2_W, S2_H, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(CX, S2_Y + 22, "실행 · 최소 변경", 13, INK, KR, "middle", 600)
d.t(CX, S2_Y + 42, "가설 기반 1단위 수정", 12, MUTED, KR, "middle", 400)

# Arrow 3: Step 2 -> Rubric Diamond
RUB_CY, RUB_DW, RUB_DH = 424, 128, 48
d.arrow([(CX, S2_Y + S2_H), (CX, RUB_CY - RUB_DH)], MUTED, "ar", 1.4)
d.t(CX + 12, 354, "3 루브릭 실행", 12, INK, KR, "start", 600)

# 3. Decision Diamond (FOCAL): Deterministic Rubric
diamond(d, CX, RUB_CY, RUB_DW, RUB_DH, fill=f"{ACC}1A", stroke=ACC, sw=1.6)
d.t(CX, RUB_CY - 4, "결정적 루브릭 검증", 13, ACC, KR, "middle", 600)
d.t(CX, RUB_CY + 16, "exit 0 · diff=0?", 12, INK, MONO, "middle", 400)

# Branch 4a: Exit 0 -> Complete Oval (right)
d.arrow([(CX + RUB_DW, RUB_CY), (RX, RUB_CY)], OK, "ok", 1.5)
d.t((CX + RUB_DW + RX) // 2, RUB_CY - 12, "4a exit 0", 11, OK, MONO, "middle", 600)
d.box(RX, RUB_CY - 26, RW, 52, fill=f"{OK}1A", stroke=OK, sw=1.3, r=24)
d.t(RX + RW // 2, RUB_CY - 4, "작업 완료 승인", 13, OK, KR, "middle", 600)
d.t(RX + RW // 2, RUB_CY + 16, "종료 코드 · 증빙 첨부", 12, MUTED, KR, "middle", 400)

# Branch 4b: Exit != 0 -> Boundary Diamond (down)
BND_CY, BND_DW, BND_DH = 584, 124, 48
d.arrow([(CX, RUB_CY + RUB_DH), (CX, BND_CY - BND_DH)], BAD, "bad", 1.5)
d.t(CX + 12, 508, "4b exit != 0", 11, BAD, MONO, "start", 600)

# 4. Decision Diamond: Boundary / Cap Check
diamond(d, CX, BND_CY, BND_DW, BND_DH, fill=PAPER2, stroke=WARN, sw=1.2)
d.t(CX, BND_CY - 4, "경계 · 한도 점검", 13, WARN, KR, "middle", 600)
d.t(CX, BND_CY + 16, "비가역 · 상한 초과?", 12, INK, KR, "middle", 400)

# Branch 5a: Violation / Cap -> Blocked Escalation Oval (right)
d.arrow([(CX + BND_DW, BND_CY), (RX, BND_CY)], WARN, "warn", 1.5)
d.t((CX + BND_DW + RX) // 2, BND_CY - 12, "5a 경계 위반", 12, WARN, KR, "middle", 600)
d.box(RX, BND_CY - 26, RW, 52, fill=f"{WARN}1A", stroke=WARN, sw=1.3, r=24)
d.t(RX + RW // 2, BND_CY - 4, "STATUS: blocked", 13, WARN, MONO, "middle", 600)
d.t(RX + RW // 2, BND_CY + 16, "사람 승인 에스컬레이션", 12, MUTED, KR, "middle", 400)

# Branch 5b: Within Bounds -> Goal Realignment Box (left) -> Loop back to Step 1
REA_X, REA_Y, REA_W, REA_H = 20, 400, 176, 56
REA_CX = REA_X + REA_W // 2
d.arrow([(CX - BND_DW, BND_CY), (REA_CX, BND_CY), (REA_CX, REA_Y + REA_H)], BAD, "bad", 1.5)
d.t((CX - BND_DW + REA_CX) // 2, BND_CY - 12, "5b 허용 범위", 12, BAD, KR, "middle", 600)

d.tone(REA_X, REA_Y, REA_W, REA_H, BAD, r=6, op="14", sw=1.2)
d.t(REA_CX, REA_Y + 23, "목표 재정렬", 13, BAD, KR, "middle", 600)
d.t(REA_CX, REA_Y + 43, "실패 로그 · 원목표 대조", 12, MUTED, KR, "middle", 400)

# Loop arrow 6: Realign -> Step 1
d.arrow([(REA_CX, REA_Y), (REA_CX, S1_Y + 26), (S1_X, S1_Y + 26)], BAD, "bad", 1.4, dash="5 4")
d.t(REA_CX + 12, 304, "6 재탐색", 12, BAD, KR, "start", 600)

# Legend
LEG_Y = 676
d.legend(
    LEG_Y,
    [
        ("탐색 · 실행", INFO),
        ("루브릭 (핵심)", ACC),
        ("완료 승인", OK),
        ("사람 에스컬레이션", WARN),
        ("실패 · 재정렬", BAD),
    ],
)

out_path = _HERE.parent / "01-02.self-correcting-loop.svg"
d.save(str(out_path))

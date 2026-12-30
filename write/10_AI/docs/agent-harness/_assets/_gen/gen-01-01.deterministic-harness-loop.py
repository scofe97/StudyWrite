"""결정적 훅 루프와 차단·탈출 분기 플로우차트 생성기."""
# 사실 출처: Anthropic Claude Code Hooks (code.claude.com/docs/en/hooks), OpenAI Codex Hooks (developers.openai.com/codex/hooks)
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
                    f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
                )
                s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
                x += 48 + len(lab) * 14

        def save(s, p):
            s.o.append("</svg>")
            open(p, "w", encoding="utf-8").write("\n".join(s.o))
            return p


def diamond(d, cx, cy, dw, dh, fill=PAPER2, stroke=RULE, sw=1.2):
    pts = f"{cx},{cy - dh} {cx + dw},{cy} {cx},{cy + dh} {cx - dw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


W, H = 900, 800
CX = 400
RX = 648
RW = 228

d = D(
    W,
    H,
    "AGENT HARNESS · DETERMINISTIC HOOK FLOWCHART",
    "결정적 훅 루프와 차단·탈출 분기",
    "에이전트 계획·도구 호출부터 PreToolUse 검사, 도구 실행, PostToolUse 피드백 반복, Stop 전체 게이트 재검증과 stop_hook_active 1회 재진입 탈출까지의 의사결정 흐름",
    lead="도구 전후와 종료 시점에 훅 스크립트를 두어 위험 명령·회귀·거짓 완료를 단계별로 거릅니다",
)

# 0. Start / Re-plan Node: Agent Plan & Tool Call (rx=24)
START_X, START_Y, START_W, START_H = CX - 124, 96, 248, 48
d.box(START_X, START_Y, START_W, START_H, fill=f"{INFO}14", stroke=INFO, sw=1.3, r=24)
d.t(CX, START_Y + 21, "시작: 에이전트 계획", 13, INK, KR, "middle", 600)
d.t(CX, START_Y + 39, "도구 호출 · 재계획", 12, MUTED, KR, "middle", 400)

# Arrow 1: Start -> PreToolUse
PRE_CY, PRE_DW, PRE_DH = 228, 120, 40
d.arrow([(CX, START_Y + START_H), (CX, PRE_CY - PRE_DH)], INFO, "info", 1.4)
d.t(CX + 12, 172, "1 stdin JSON", 12, MUTED, MONO, "start")

# 1. Decision Diamond: PreToolUse
diamond(d, CX, PRE_CY, PRE_DW, PRE_DH, fill=PAPER2, stroke=INFO, sw=1.2)
d.t(CX, PRE_CY - 4, "PreToolUse", 13, INFO, MONO, "middle", 600)
d.t(CX, PRE_CY + 16, "경로·명령 허용?", 12, INK, KR, "middle", 400)

# Branch 2a: PreToolUse No -> Block (right) -> Return to Agent Plan
d.arrow([(CX + PRE_DW, PRE_CY), (RX, PRE_CY)], BAD, "bad", 1.4)
d.t((CX + PRE_DW + RX) // 2, PRE_CY - 12, "2a No · exit 2", 11, BAD, MONO, "middle", 600)
d.tone(RX, PRE_CY - 28, RW, 56, BAD, r=6, op="14", sw=1.2)
d.t(RX + RW // 2, PRE_CY - 4, "도구 실행 차단", 13, BAD, KR, "middle", 600)
d.t(RX + RW // 2, PRE_CY + 16, "stderr → 재계획", 12, MUTED, KR, "middle", 400)
d.arrow([(RX + RW // 2, PRE_CY - 28), (RX + RW // 2, START_Y + 24), (START_X + START_W, START_Y + 24)], BAD, "bad", 1.4, dash="5 4")

# Branch 2b: PreToolUse Yes -> Tool Exec (down)
EXEC_X, EXEC_Y, EXEC_W, EXEC_H = CX - 124, 308, 248, 48
d.arrow([(CX, PRE_CY + PRE_DH), (CX, EXEC_Y)], OK, "ok", 1.4)
d.t(CX + 12, 294, "2b Yes · exit 0", 11, OK, MONO, "start", 600)

# 2. Action Box: Tool Execution
d.box(EXEC_X, EXEC_Y, EXEC_W, EXEC_H, fill=PAPER2, stroke=INFO, sw=1.1, r=6)
d.t(CX, EXEC_Y + 20, "3 도구 실행", 13, INK, KR, "middle", 600)
d.t(CX, EXEC_Y + 38, "Edit·Write·Bash·apply_patch", 11, MUTED, MONO, "middle", 400)

# Arrow 3 -> 4
POST_X, POST_Y, POST_W, POST_H = CX - 124, 392, 248, 52
d.arrow([(CX, EXEC_Y + EXEC_H), (CX, POST_Y)], INFO, "info", 1.4)

# 3. Action Box: PostToolUse (INFO = 실행·피드백)
d.tone(POST_X, POST_Y, POST_W, POST_H, INFO, r=6, op="12", sw=1.2)
d.t(CX, POST_Y + 21, "4 PostToolUse", 13, INFO, MONO, "middle", 600)
d.t(CX, POST_Y + 41, "컴파일·린트 피드백", 12, MUTED, KR, "middle", 400)

# Branch 4a: PostToolUse feedback / next tool call loop -> Agent Plan (inner left lane x=212)
FB_X = 212
d.arrow([(POST_X, POST_Y + 26), (FB_X, POST_Y + 26), (FB_X, START_Y + 34), (START_X, START_Y + 34)], INFO, "info", 1.4, dash="5 4")
d.t(FB_X - 10, 272, "4a 피드백", 12, INFO, KR, "end", 600)
d.t(FB_X - 10, 290, "다음 호출", 12, MUTED, KR, "end", 400)

# Arrow 4 -> Stop Full Gate (5)
GATE_CY, GATE_DW, GATE_DH = 536, 128, 44
d.arrow([(CX, POST_Y + POST_H), (CX, GATE_CY - GATE_DH)], MUTED, "ar", 1.4)
d.t(CX + 12, 474, "5 종료 시도 (Stop)", 12, INK, KR, "start")

# 4. Decision Diamond (FOCAL): Stop Full Gate runs FIRST
diamond(d, CX, GATE_CY, GATE_DW, GATE_DH, fill=f"{ACC}1A", stroke=ACC, sw=1.6)
d.t(CX, GATE_CY - 4, "Stop 전체 게이트", 13, ACC, KR, "middle", 600)
d.t(CX, GATE_CY + 16, "테스트 통과?", 12, INK, KR, "middle", 400)

# Branch 6a: Gate Yes -> Complete Oval (right)
d.arrow([(CX + GATE_DW, GATE_CY), (RX, GATE_CY)], OK, "ok", 1.4)
d.t((CX + GATE_DW + RX) // 2, GATE_CY - 12, "6a Yes · exit 0", 11, OK, MONO, "middle", 600)
d.box(RX, GATE_CY - 22, RW, 44, fill=f"{OK}1A", stroke=OK, sw=1.3, r=22)
d.t(RX + RW // 2, GATE_CY + 5, "작업 완료 승인", 13, OK, KR, "middle", 600)

# Branch 6b: Gate No -> stop_hook_active Guard (down)
GUARD_CY, GUARD_DW, GUARD_DH = 664, 124, 40
d.arrow([(CX, GATE_CY + GATE_DH), (CX, GUARD_CY - GUARD_DH)], BAD, "bad", 1.4)
d.t(CX + 12, 608, "6b No · 실패", 12, BAD, KR, "start", 600)

# 5. Decision Diamond: stop_hook_active guard (checked ONLY after test failure)
diamond(d, CX, GUARD_CY, GUARD_DW, GUARD_DH, fill=PAPER2, stroke=WARN, sw=1.2)
d.t(CX, GUARD_CY - 4, "stop_hook_active", 12, WARN, MONO, "middle", 600)
d.t(CX, GUARD_CY + 16, "재진입 상태?", 12, INK, KR, "middle", 400)

# Branch 7a: Guard Yes -> 1-retry Escape with warning (right)
d.arrow([(CX + GUARD_DW, GUARD_CY), (RX, GUARD_CY)], WARN, "warn", 1.4)
d.t((CX + GUARD_DW + RX) // 2, GUARD_CY - 12, "7a Yes · exit 0", 11, WARN, MONO, "middle", 600)
d.tone(RX, GUARD_CY - 28, RW, 56, WARN, r=6, op="14", sw=1.2)
d.t(RX + RW // 2, GUARD_CY - 4, "1회 재진입 탈출", 13, WARN, KR, "middle", 600)
d.t(RX + RW // 2, GUARD_CY + 16, "stderr 경고 후 종료", 12, MUTED, KR, "middle", 400)

# Branch 7b: Guard No -> Retry Loop (outer left lane x=94) -> Agent Plan
RET_X, RET_Y, RET_W, RET_H = 16, 508, 156, 56
RET_CX = RET_X + RET_W // 2
d.arrow([(CX - GUARD_DW, GUARD_CY), (RET_CX, GUARD_CY), (RET_CX, RET_Y + RET_H)], BAD, "bad", 1.4)
d.t((CX - GUARD_DW + RET_CX) // 2, GUARD_CY - 12, "7b No · exit 2", 11, BAD, MONO, "middle", 600)

d.tone(RET_X, RET_Y, RET_W, RET_H, BAD, r=6, op="14", sw=1.2)
d.t(RET_CX, RET_Y + 23, "종료 차단 · 재작업", 13, BAD, KR, "middle", 600)
d.t(RET_CX, RET_Y + 43, "다음: active=true", 12, MUTED, MONO, "middle", 400)

d.arrow([(RET_CX, RET_Y), (RET_CX, START_Y + 14), (START_X, START_Y + 14)], BAD, "bad", 1.4, dash="5 4")

# Legend
LEG_Y = 744
d.legend(
    LEG_Y,
    [
        ("통과 · 승인", OK),
        ("실행 · 피드백", INFO),
        ("재진입 탈출", WARN),
        ("차단 · 재작업", BAD),
        ("최종 게이트", ACC),
    ],
)

out_name = "01-01.deterministic-harness-loop.svg"
out_path = _HERE.parent / out_name
d.save(str(out_path))

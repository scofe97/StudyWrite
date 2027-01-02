"""도메인 분할 병렬 워커와 사람 개입 경계 아키텍처 생성기."""
# 사실 출처: Anthropic Building Effective Agents (Orchestrator-workers),
#           Claude Code Worktrees & Headless (code.claude.com/docs/en/worktrees, code.claude.com/docs/en/headless),
#           OpenAI Codex Non-interactive Mode (learn.chatgpt.com/docs/non-interactive-mode),
#           Imweb Tech AI Native Stage Case (tech.imweb.me/posts/build-stage-ai-native/)
# 타입 스펙: type-architecture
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
            s.o.append(
                f'<rect x="{x + 12}" y="{y - size * 0.75}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
            )
            s.t(x + 20, y + size * 0.35, label, size, c, KR if kr else MONO, "start", 600)

        def legend(s, y, items):
            s.line(12, y, s.w - 24, y, RULE, 0.8)
            s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
            x = 84
            for lab, c in items:
                s.o.append(
                    f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
                )
                s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
                w_est = sum(13.0 if "가" <= ch <= "힣" else 7.8 for ch in lab)
                x += 40 + int(w_est)

        def save(s, p):
            s.o.append("</svg>")
            open(p, "w", encoding="utf-8").write("\n".join(s.o))
            return p


W, H = 960, 656

d = D(
    W,
    H,
    "AGENT HARNESS · PARALLEL WORKER ARCHITECTURE",
    "도메인 분할 병렬 워커와 사람 개입 경계",
    "사람 결정 경계에서 고정 목표와 불변 계약을 확정하면 오케스트레이터가 배타 소유권 핸드오프를 탐색·구현·검증 격리 워커에 분배하고, 판정 줄을 회수해 비가역 변경과 blocked 경계만 사람 승인 관문으로 올리며 하단 공유 결정적 가드레일이 전 워커 실행을 통제하는 아키텍처",
    lead="오케스트레이터가 배타 소유권 워커에 작업을 분배하고, 비가역 경계와 최종 승인만 사람 관문으로 올립니다",
)

# ── 1. ZONES (max 3 flat zones, drawn BEFORE arrows and nodes) ─────────────
d.zone(20, 112, 232, 328, "사람 결정 경계", 13, WARN)
d.zone(336, 112, 212, 328, "오케스트레이터", 13, ACC)
d.zone(664, 112, 276, 328, "격리 병렬 워커", 13, OK)

# ── 2. ARROWS (100% orthogonal, zero crossings) ─────────────────────────────
# Arrow 1: Human Start -> Orchestrator
d.arrow([(236, 180), (352, 180)], INFO, "info", 1.5)
d.t(294, 168, "1 목표·계약", 13, INFO, KR, "middle", 600)

# Arrow 2: Orchestrator -> Workers fan-out (spine x=612, label centered in clear gap 548..612)
d.path([(532, 272), (612, 272)], INFO, 1.5)
d.t(580, 260, "2 분배", 13, INFO, KR, "middle", 600)

d.arrow([(612, 272), (612, 180), (680, 180)], INFO, "info", 1.5)
d.t(624, 168, "2a", 11, INFO, MONO, "start", 600)

d.arrow([(612, 272), (680, 272)], INFO, "info", 1.5)
d.t(624, 260, "2b", 11, INFO, MONO, "start", 600)

d.arrow([(612, 272), (612, 364), (680, 364)], INFO, "info", 1.5)
d.t(624, 352, "2c", 11, INFO, MONO, "start", 600)

# Arrow 3: Workers -> right collector bus x=928 -> bottom return gutter y=476 -> Orchestrator bottom
d.path([(908, 180), (928, 180), (928, 476)], OK, 1.5)
d.path([(908, 272), (928, 272)], OK, 1.5)
d.path([(908, 364), (928, 364)], OK, 1.5)
d.arrow([(928, 476), (442, 476), (442, 404)], OK, "ok", 1.5)
d.t(692, 464, "3 VERDICT 회수", 13, OK, KR, "middle", 600)

# Arrow 4: Orchestrator -> Human Approval Gate (blocked / irreversible)
d.arrow([(352, 340), (236, 340)], WARN, "warn", 1.5, dash="5 4")
d.t(294, 328, "4 blocked", 11, WARN, MONO, "middle", 600)

# Arrow 5: Human Approval Gate -> Orchestrator (approve / reject)
d.arrow([(236, 384), (352, 384)], OK, "ok", 1.5)
d.t(294, 372, "5 승인·반려", 13, OK, KR, "middle", 600)

# ── 3. NODES ────────────────────────────────────────────────────────────────
# Zone 1 Nodes (x=36, w=200)
d.tone(36, 148, 200, 64, INFO, r=6, op="14", sw=1.3)
d.t(136, 174, "시작: 목표·계약", 13, INFO, KR, "middle", 600)
d.t(136, 196, "불변 제약 확정", 13, MUTED, KR, "middle", 400)

d.tone(36, 316, 200, 88, WARN, r=6, op="14", sw=1.3)
d.t(136, 342, "사람 승인 관문", 13, WARN, KR, "middle", 600)
d.t(136, 366, "비가역·보안·비용", 13, INK, KR, "middle", 400)
d.t(136, 388, "최종 병합 승인", 13, MUTED, KR, "middle", 400)

# Zone 2 Focal Node (x=352, w=180, h=256)
d.tone(352, 148, 180, 256, ACC, r=6, op="1A", sw=1.6)
d.t(442, 188, "작업 분해 · 조율", 14, ACC, KR, "middle", 600)
d.t(442, 228, "핸드오프 발행", 13, INK, KR, "middle", 400)
d.t(442, 260, "1파일=1세션", 13, INK, KR, "middle", 400)
d.t(442, 292, "판정 줄 수집", 13, MUTED, KR, "middle", 400)
d.t(442, 324, "직접 수정 금지", 13, MUTED, KR, "middle", 400)

# Zone 3 Nodes (x=680, w=228)
d.box(680, 148, 228, 64, PAPER2, INFO, 1.2, 6)
d.t(794, 174, "워커 A · 탐색", 13, INFO, KR, "middle", 600)
d.t(794, 196, "read-only 실측", 13, MUTED, KR, "middle", 400)

d.box(680, 240, 228, 64, PAPER2, OK, 1.2, 6)
d.t(794, 266, "워커 B · 구현", 13, OK, KR, "middle", 600)
d.t(794, 288, "worktree 격리", 13, MUTED, KR, "middle", 400)

d.box(680, 332, 228, 64, PAPER2, OK, 1.2, 6)
d.t(794, 358, "워커 C · 검증", 13, OK, KR, "middle", 600)
d.t(794, 380, "headless (-p) 대조", 13, MUTED, KR, "middle", 400)

# ── 4. BOTTOM SHARED GUARDRAIL BAND (full-span under orchestrator + workers) ─
d.tone(336, 504, 604, 64, BAD, r=6, op="12", sw=1.3)
d.t(638, 530, "공유 결정적 가드레일 (01-01)", 13, BAD, KR, "middle", 600)
d.t(638, 552, "PreToolUse · Stop 게이트 · --max-turns", 13, MUTED, KR, "middle", 400)

# ── 5. LEGEND ───────────────────────────────────────────────────────────────
LEG_Y = 596
d.legend(
    LEG_Y,
    [
        ("목표 · 탐색", INFO),
        ("오케스트레이터 (핵심)", ACC),
        ("격리 실행 · 승인", OK),
        ("사람 개입 경계", WARN),
        ("결정적 차단 경계", BAD),
    ],
)

out_path = _HERE.parent / "01-02.parallel-human-boundary.svg"
d.save(str(out_path))

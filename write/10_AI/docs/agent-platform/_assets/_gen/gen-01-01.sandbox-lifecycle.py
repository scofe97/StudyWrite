"""Agent Sandbox Warm Pool 즉시 배정과 Agent Substrate 스냅샷 멀티플렉싱 시퀀스 비교 생성기."""
# 사실 출처:
# - kubernetes-sigs/agent-sandbox api/v1beta1/sandbox_types.go & extensions/api/v1beta1/sandboxclaim_types.go
# - agent-substrate/substrate docs/concepts/architecture.md (Actor Lifecycle, SuspendActor, ResumeActor)
# 타입 스펙: type-sequence
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO, esc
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

    class Seq:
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

        def rails(s, ybot):
            for x in s.LX.values():
                s.line(x, s.lane_top + 6, x, ybot, RULE, 1.0, "3 6")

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


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """Seq 서브클래스: 한글 라벨은 KR 스택 12~13px, 영문 식별자는 MONO 스택으로 분기."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        idx = next(i for i, line in enumerate(self.o) if line == "</defs>")
        self.o.insert(
            idx,
            f'<marker id="arrow-open" viewBox="0 0 8 6" refX="7" refY="3" markerWidth="7.5" markerHeight="6" orient="auto">'
            f'<polyline points="0 0, 7 3, 0 6" fill="none" stroke="{MUTED}" stroke-width="1.2"/></marker>',
        )

    def lanes(self, names, y0=96, lane_w=156):
        self.LX = {}
        n = len(names)
        span = (self.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 21, nm, 13, INK, KR if is_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 39, sub, 11, MUTED, MONO, "middle")
        self.lane_top = y0 + 48
        return self.LX

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x-4}" y="{y1}" width="8" height="{y2-y1}" fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg_kr(
        s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sw=1.5, sz=None, label_x=None
    ):
        x1, x2 = s.LX[a], s.LX[b]
        d_dir = 1 if x2 > x1 else -1
        s.path(f"M {x1+6*d_dir} {y} L {x2-7*d_dir} {y}", c, sw, m=mk, dash=dash)
        mx = label_x if label_x is not None else (x1 + x2) / 2
        kr_l = is_kr(label)
        lsz = sz if sz is not None else (13 if kr_l else 11)
        fam = KR if kr_l else MONO
        scale = lsz / 13.0 if kr_l else 1.0
        tw = sum((12.4 * scale) if ("가" <= ch <= "힣") else (6.9 * scale if kr_l else 7.4) for ch in label) + 10
        s.o.append(f'<rect x="{mx-tw/2:.1f}" y="{y-22}" width="{tw:.1f}" height="17" rx="2" fill="{PAPER}"/>')
        s.t(mx, y - 9, label, lsz, c, fam, "middle", 600)
        if sub:
            kr_s = is_kr(sub)
            ssz = 13 if kr_s else 11
            sfam = KR if kr_s else MONO
            stw = sum(12.4 if ("가" <= ch <= "힣") else 6.9 for ch in sub) + 10
            s.o.append(f'<rect x="{mx-stw/2:.1f}" y="{y+5}" width="{stw:.1f}" height="18" rx="2" fill="{PAPER}"/>')
            s.t(mx, y + 19, sub, ssz, MUTED, sfam, "middle")


W, H = 960, 1004
s = KrSeq(
    W,
    H,
    "LIFECYCLE COMPARISON · WARM POOL VS SNAPSHOT MULTIPLEXING",
    "Agent Sandbox Warm Pool 대 Agent Substrate 스냅샷",
    "상단 경로 A는 SandboxClaim이 SandboxWarmPool에서 준비된 파드를 즉시 채택하고 라우터·제어 평면 경유로 격리 런타임에서 코드를 실행한 뒤 만료·중지 시 파드를 내려 PVC만 유지하며, 하단 경로 B는 Agent Substrate가 스냅샷을 500ms 미만으로 복원해 응답한 뒤 체크포인트를 남기고 워커를 반납하는 시퀀스",
    lead="경로 A는 파드 1:1 채택·폐기(PVC 유지)로 동작하고, 경로 B는 메모리 스냅샷 복원·반납으로 워커를 재활용합니다",
)

s.lanes(
    [
        ("클라이언트", "Agent / SDK"),
        ("제어 평면", "K8s / ate-api"),
        ("풀 · 워커", "WarmPool / worker"),
        ("격리 런타임", "runsc / Kata"),
        ("상태 저장소", "PVC / GCS·S3"),
    ],
    y0=96,
    lane_w=156,
)

# 레일 (z-order: 프레임과 활성 바 아래)
s.rails(936)

# 시작 요청 표지 (프레임 위 여백, 레일 관통 방지 배경 마스크)
s.o.append(f'<rect x="26" y="156" width="224" height="22" rx="2" fill="{PAPER}"/>')
s.t(32, 172, "시작: 에이전트 세션 실행 · 유휴 전환", 13, INFO, KR, "start", 600)

# 단일 ALT 결합 프래그먼트 프레임 (2영역) — 모든 간격 4의 배수(stride=60)
FX, FY, FW, FH = 24, 188, 912, 740
DIV_Y = 532
s.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{INK}05" stroke="{INK}38" stroke-width="1"/>')
# ALT 연산자 탭
s.o.append(f'<rect x="{FX}" y="{FY}" width="48" height="20" rx="2" fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>')
s.t(FX + 24, FY + 14, "ALT", 9, MUTED, MONO, "middle", 600)
# ALT 영역 구분선
s.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# 영역 가드 라벨 (배경 마스크로 레일 관통 방지)
s.o.append(f'<rect x="84" y="196" width="404" height="20" rx="2" fill="{PAPER}"/>')
s.t(90, 211, "[경로 A] Agent Sandbox — Warm Pool 채택 · 폐기", 13, OK, KR, "start", 600)

s.o.append(f'<rect x="36" y="540" width="448" height="20" rx="2" fill="{PAPER}"/>')
s.t(42, 555, "[경로 B] Agent Substrate — 스냅샷 복원 · 워커 반납", 13, WARN, KR, "start", 600)

# Activation bars (풀·워커는 A2 채택·보충 개시 직후 종료해 A3·A4 와 겹치지 않음)
s.act("제어 평면", 240, 496)
s.act("풀 · 워커", 296, 320)
s.act("격리 런타임", 416, 444)

s.act("제어 평면", 580, 836)
s.act("풀 · 워커", 700, 896)
s.act("격리 런타임", 700, 776)

# 영역 1: 경로 A (Agent Sandbox Warm Pool, stride=60)
s.msg_kr("클라이언트", "제어 평면", "A1 SandboxClaim 생성", 248, INFO, mk="info", sub="warmPoolRef 지정")
s.msg_kr("제어 평면", "풀 · 워커", "A2 WarmPool 채택", 308, OK, mk="ok", sub="Ready 파드 · 보충 시작")
s.msg_kr("클라이언트", "제어 평면", "A3 코드 실행 요청", 368, OK, mk="ok", sub="라우터 · K8s exec")
s.msg_kr("제어 평면", "격리 런타임", "A3 격리 파드 실행", 428, OK, mk="ok", sub="runtimeClassName 격리")
s.msg_kr("제어 평면", "상태 저장소", "A4 만료 폐기 · Suspended", 488, WARN, mk="warn", sub="Pod 삭제 · PVC만 유지", sz=12)

# 영역 2: 경로 B (Agent Substrate 스냅샷 멀티플렉싱, stride=60)
s.msg_kr("클라이언트", "제어 평면", "B1 HTTP 요청", 588, INFO, mk="info", sub="ate-target-actor")
s.msg_kr("제어 평면", "상태 저장소", "B2 스냅샷 조회", 648, WARN, mk="warn", sub="로컬 locality · GCS/S3")
# Focal 1곳: 메모리 스냅샷 복원 (solid accent)
s.msg_kr("풀 · 워커", "격리 런타임", "B3 RestoreWorkload", 708, ACC, mk="acc", sub="<500ms 메모리 복원", sw=1.8)
s.msg_kr("격리 런타임", "클라이언트", "B4 응답 반환", 768, OK, mk="ok", dash="4 3", sub="ACTOR_STATE_RUNNING")
s.msg_kr("제어 평면", "풀 · 워커", "B5 SuspendActor", 828, WARN, mk="warn", sub="체크포인트 · 워커 반납")
s.msg_kr("풀 · 워커", "상태 저장소", "B6 스냅샷 업로드", 888, MUTED, mk="arrow-open", dash="4 3", sub="MEMORY · 비동기 기본", sw=1.2)

# 범례 (바닥 여유 24px >= 16px)
s.legend(
    956,
    [
        ("요청 진입", INFO),
        ("경로 A · 응답", OK),
        ("제어 · 정리", WARN),
        ("스냅샷 복원", ACC),
    ],
)

s.save(str(_HERE.parent / "01-01.sandbox-lifecycle.svg"))

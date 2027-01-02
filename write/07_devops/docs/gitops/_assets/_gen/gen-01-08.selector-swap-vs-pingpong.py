#!/usr/bin/env python3
# 타입 스펙: type-sequence
# 01-08 §1 — 기본 Canary 셀렉터 교체 승격(A1~A5, 타깃 재등록 503) vs Canary PingPong 가중치 교대 승격(B1~B4, 무중단)
# 본문 근거: 01-08 §1 「셀렉터 교체와 승격 503 원인」, §2 「PingPong과 가중치 전환 구조」
# 공식 근거: AWS Load Balancer Controller v3.8.0 pod_readiness_gate_mutator.go (verbs=create),
#           Argo Rollouts v1.11.0 stages.go·service.go·alb.go·sync.go (pingPong v1.2+)
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    ACC,
    BAD,
    INFO,
    INK,
    KR,
    MONO,
    MUTED,
    OK,
    PAPER,
    PAPER2,
    RULE,
    WARN,
    Seq,
)


def _fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


class KrSeq(Seq):
    """dd.Seq 서브클래스 — 한글 라벨에 13px KR 스택, 비동기 오픈 화살표, ALT 프레임을 지원한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=lead)
        defs_end = self.o.index("</defs>")
        open_markers = [
            f'<marker id="warn-open" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
            f'<polyline points="0,1 7,4 0,7" fill="none" stroke="{WARN}" stroke-width="1.3"/></marker>',
            f'<marker id="ok-open" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
            f'<polyline points="0,1 7,4 0,7" fill="none" stroke="{OK}" stroke-width="1.3"/></marker>',
        ]
        self.o[defs_end:defs_end] = open_markers

    def lanes(self, names, y0=96, lane_w=156, x0=24, stride=188):
        self.LX = {}
        for i, (nm, sub) in enumerate(names):
            cx = x0 + lane_w // 2 + i * stride
            self.LX[nm] = cx
            self.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(cx, y0 + 20, nm, 13, INK, _fam(nm), "middle", 600)
            self.t(cx, y0 + 38, sub, 12, MUTED, _fam(sub), "middle")
        self.lane_top = y0 + 48
        return self.LX

    def act(self, a, y1, y2):
        cx = self.LX[a]
        self.o.append(
            f'<rect x="{cx - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'rx="2" fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 4 * d_dir} {y} L {x2 - 5 * d_dir} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        lfam = _fam(label)
        lsize = 13 if lfam == KR else 12
        self.t(mx, y - 9, label, lsize, c, lfam, "middle", 600)
        if sub:
            sfam = _fam(sub)
            ssize = 13 if sfam == KR else 12
            self.t(mx, y + 17, sub, ssize, MUTED, sfam, "middle")


W = 960
LEGEND_Y = 856
H = LEGEND_Y + 48  # 904 (margin = 904 - (856+22) = 26 >= 16)

d = KrSeq(
    W,
    H,
    "GITOPS · 01-08 · SEQUENCE",
    "기본 셀렉터 교체 503과 PingPong 가중치 전환",
    "기본 Canary 승격은 stableService 셀렉터를 v2로 교체해 Target Group 재등록 initial 공백(등록 전파와 첫 헬스 체크 1회 통과 전, 이슈 #4433 약 10s·블로그 사례 약 30s) 동안 503을 일으킬 수 있지만, "
    "PingPong은 v2 배포 시작 시 생성 전 pongService 셀렉터와 Readiness Gate를 확보하고 단계·승격 때 Ingress 어노테이션 패치와 LBC ModifyRule 갱신으로 가중치를 단계별 0:100으로 교대해 무중단을 유지한다.",
    lead="A 경로는 셀렉터 교체로 타깃 재등록 503 공백이 생기고, B 경로는 고정 TG 가중치만 전환합니다",
)

# ── 1. 참여자 레인 5개 (좌표 4의 배수) ────────────────────────────────
actors = [
    ("클라이언트", "Client"),
    ("ALB", "Target Group"),
    ("AWS LBC", "Webhook · Sync"),
    ("Service · Pod", "hash · Gate"),
    ("Argo Rollouts", "Controller"),
]
LX = d.lanes(actors, y0=96, lane_w=156, x0=24, stride=188)
d.rails(840)

# 인터-레인 중앙 좌표 (라벨이 생명선과 겹치지 않는 4개 복도)
G01 = (LX["클라이언트"] + LX["ALB"]) // 2               # 196
G12 = (LX["ALB"] + LX["AWS LBC"]) // 2                 # 384
G23 = (LX["AWS LBC"] + LX["Service · Pod"]) // 2       # 572
G34 = (LX["Service · Pod"] + LX["Argo Rollouts"]) // 2 # 760

# ── 2. 시작 요청 배지 (여유 폭 확보로 text-box 0건) ─────────────────────
d.o.append(
    f'<rect x="{G34 - 92}" y="156" width="184" height="28" rx="9" '
    f'fill="{PAPER2}" stroke="{INFO}" stroke-width="1.1"/>'
)
d.t(G34, 175, "시작: A 승격 · B 배포", 13, INFO, KR, "middle", 600)

# ── 3. ALT Combined Fragment 프레임 (A 기본 Canary vs B PingPong) ──────
FX, FY, FW, FH = 24, 196, 912, 632
DIV_Y = 488
B_PHASE_Y = 632
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="rgba(245,245,243,0.03)" stroke="{RULE}" stroke-width="1"/>'
)
# ALT 탭 (eyebrow mono 8px ASCII)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Region 1 가드 라벨 (한글 13px KR)
d.t(FX + 56, FY + 16, "[A] 기본 Canary · 셀렉터 교체 (재등록 503)", 13, BAD, KR, "start", 600)

# Region 1/2 점선 구분선
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")
# Region 2 가드 라벨 (한글 13px KR)
d.t(FX + 16, DIV_Y + 22, "[B] Canary PingPong · 고정 TG 가중치 교대 (무중단)", 13, OK, KR, "start", 600)
# Region B 단계 구분선 (배포 시작 B1·B2 / 단계·승격 B3a~B4)
d.line(FX + 8, B_PHASE_Y, FX + FW - 8, B_PHASE_Y, RULE, 0.8, "2 3")

# ── 4. 활성 막대 (Activation bars — A4 칩과 겹치지 않게 분할 배치) ──────
# Region A
d.act("Argo Rollouts", 228, 264)
d.act("Service · Pod", 236, 308)
d.act("AWS LBC", 288, 352)
d.act("ALB", 328, 360)   # A3 타깃 등록 수신 구간
d.act("ALB", 412, 468)   # A5 요청 수신 및 503 반환 구간
# Region B
d.act("Argo Rollouts", 528, 688)
d.act("Service · Pod", 536, 580)
d.act("AWS LBC", 568, 740)
d.act("ALB", 576, 812)

# ── 5. Region A 메시지 (A1~A5: 셀렉터 교체 -> 재등록 503) ───────────────
d.msg("Argo Rollouts", "Service · Pod", "A1 hash=v1→v2 패치", 244, WARN, mk="warn", sub="stableService", lx=G34)
d.msg("Service · Pod", "AWS LBC", "A2 EndpointSlice 교체", 296, WARN, mk="warn-open", dash="5 3", sub="v2 Gate 미주입", lx=G23)
d.msg("AWS LBC", "ALB", "A3 v1 해제 · v2 등록", 344, WARN, mk="warn", sub="RegisterTargets", lx=G12)

# A4: ALB 상태 칩 (initial 대기 공백) — 활성 막대 360..412 빈 구간에 여유 있게 배치
cx_alb = LX["ALB"]
d.o.append(
    f'<rect x="{cx_alb - 84}" y="372" width="168" height="28" rx="9" '
    f'fill="{PAPER}" stroke="{BAD}" stroke-width="1.2"/>'
)
d.t(cx_alb, 391, "A4 TG initial 공백", 13, BAD, KR, "middle", 600)

# A5: 클라이언트 <-> ALB (503 반환)
d.msg("클라이언트", "ALB", "A5 GET /api", 428, INFO, mk="info", lx=G01)
d.msg("ALB", "클라이언트", "503 (initial)", 460, BAD, mk="bad", dash="5 3", lx=G01)

# ── 6. Region B 메시지 (B1~B4: PingPong 가중치 전환 -> 200 OK) ──────────
d.o.append(
    f'<rect x="{G01 - 52}" y="556" width="104" height="24" rx="9" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(G01, 572, "배포 시작", 12, MUTED, KR, "middle", 600)
d.msg("Argo Rollouts", "Service · Pod", "B1 pong=v2 선패치", 544, OK, mk="ok", sub="생성 시 Gate 주입", lx=G34)
d.msg("ALB", "AWS LBC", "B2 TG-pong healthy", 592, OK, mk="ok", dash="5 3", sub="Gate True 통과", lx=G12)

d.o.append(
    f'<rect x="{G01 - 52}" y="688" width="104" height="24" rx="9" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(G01, 704, "단계·승격", 12, MUTED, KR, "middle", 600)
d.msg("Argo Rollouts", "AWS LBC", "B3a Ingress 패치", 676, ACC, mk="acc", sub="가중치 0→100 (단계별)", lx=G34)
d.msg("AWS LBC", "ALB", "B3b ModifyRule 교대", 728, ACC, mk="acc", sub="ForwardConfig 반영", lx=G12)
d.msg("클라이언트", "ALB", "B4 GET /api", 772, INFO, mk="info", lx=G01)
d.msg("ALB", "클라이언트", "200 OK · 재등록 0회", 804, OK, mk="ok", dash="5 3", lx=G01)

# ── 7. 범례 (사용된 4종 상태색 + ACC focal 1곳) ────────────────────────
d.legend(
    LEGEND_Y,
    [
        ("요청 · 시작", INFO),
        ("셀렉터 · 재등록", WARN),
        ("initial · 503", BAD),
        ("가중치 교대", ACC),
        ("Gate 통과 · 200", OK),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(pathlib.Path(__file__).resolve().parent.parent / "01-08.selector-swap-vs-pingpong.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)

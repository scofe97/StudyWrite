# 타입 스펙: type-sequence
# 07-01 §3 동적 Pod Agent 생성, Agent → Controller 역연결, Controller → K8s API(pods/exec) → Tool Container 실행 시퀀스
# 값 출처: jenkinsci/kubernetes-plugin 태그 4560.vc25b_83890c34 (README.md, pipeline/ContainerExecDecorator.java)
"""07-01 동적 Pod Agent 생성 흐름 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.dynamic-pod-flow.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


def fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def est_w(txt, size):
    return sum(size * (1.0 if "가" <= ch <= "힣" else 0.62) for ch in str(txt)) + 14


class KrSeq(Seq):
    """Seq 서브클래스: 한글 라벨은 KR 스택 13px 로, 코드·포트는 MONO 로 출력."""

    def lanes(s, names, y0=120, lane_w=180):
        s.LX = {}
        n = len(names)
        span = (s.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, fam(nm), "middle", 600)
            s.t(x, y0 + 40, sub, 13 if fam(sub) == KR else 12, MUTED, fam(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None, mask=False):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.6, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        use_mask = mask or (lx is None and abs(x2 - x1) > 260)
        if use_mask:
            lw = est_w(label, 13)
            s.o.append(f'<rect x="{mx - lw / 2:.0f}" y="{y - 23}" width="{lw:.0f}" height="18" rx="3" fill="{PAPER}"/>')
        s.t(mx, y - 9, label, 13, c, fam(label), "middle", 600)
        if sub:
            ss = 13 if fam(sub) == KR else 11
            if use_mask:
                sw = est_w(sub, ss)
                s.o.append(f'<rect x="{mx - sw / 2:.0f}" y="{y + 5}" width="{sw:.0f}" height="18" rx="3" fill="{PAPER}"/>')
            s.t(mx, y + 19, sub, ss, MUTED, fam(sub))


W, H = 960, 644
d = KrSeq(
    W,
    H,
    "JENKINS · DYNAMIC POD AGENT SEQUENCE",
    "동적 Pod Agent 생성과 역연결 · pods/exec 흐름",
    "Controller 의 Pod 생성 요청, Worker 노드의 Pod 기동, Agent 에서 Controller 로의 역연결, Controller 가 K8s API pods/exec 로 도구 컨테이너에 직접 명령을 보내는 경로, Pod 정리까지의 시퀀스",
    lead="Agent(jnlp)는 Controller 로 먼저 역연결하고, container() 명령은 Controller 가 K8s API(pods/exec)로 도구 컨테이너에 직접 보냅니다",
)

# ── 1. 같은 Pod 묶음 프레임 (jnlp 컨테이너 + Tool Container) ────────────────
# 레인 좌표: lane_w=180, span=732 → x = 114, 358, 602, 846
# jnlp 컨테이너 왼쪽 모서리 = 512, Tool Container 오른쪽 모서리 = 936
POD_X, POD_Y, POD_W, POD_H = 504, 96, 440, 480
d.o.append(
    f'<rect x="{POD_X}" y="{POD_Y}" width="{POD_W}" height="{POD_H}" rx="8" '
    f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
)
lbl = "같은 Pod · emptyDir 공유"
lw = 176
d.o.append(f'<rect x="{POD_X + 12}" y="{POD_Y - 9}" width="{lw}" height="18" fill="{PAPER}"/>')
d.t(POD_X + 20, POD_Y + 4, lbl, 13, MUTED, KR, "start", 600)

# 시작 요청 트리거 표시 (Controller 상단)
d.t(114, 108, "시작: 큐 Executor 대기", 13, INFO, KR, "middle", 600)

# ── 2. Lanes & Rails ─────────────────────────────────────────────────────────
d.lanes(
    [
        ("Controller", "Kubernetes Plugin"),
        ("K8s API", "Scheduler · Node"),
        ("jnlp 컨테이너", "inbound agent"),
        ("Tool Container", "예: maven"),
    ],
    y0=120,
    lane_w=180,
)
d.rails(568)


def act(lane, y1, y2, stroke=MUTED):
    cx = d.LX[lane]
    d.o.append(
        f'<rect x="{cx - 4:.1f}" y="{y1}" width="8" height="{y2 - y1}" '
        f'fill="{INK}0F" stroke="{stroke}" stroke-width="0.8"/>'
    )


act("Controller", 192, 556, INFO)
act("K8s API", 200, 264, INFO)
# jnlp 컨테이너는 2~4단계(역연결·기본 단계) 활성, 5단계(pods/exec)에서는 exec 경로 jnlp 미경유임을 시각적으로 드러냄
act("jnlp 컨테이너", 252, 392, ACC)
act("K8s API", 412, 492, OK)
act("Tool Container", 456, 500, OK)

# ── 3. Messages (1~6 본문 §3 과 1:1 매칭) ────────────────────────────────────
d.msg("Controller", "K8s API", "1. Pod 생성 요청", 204, INFO, "info", sub="PodTemplate 명세")
# 2번 라벨은 같은 Pod 점선 왼쪽 변(504)과 겹치지 않게 K8s API 쪽(432)으로 정렬
d.msg("K8s API", "jnlp 컨테이너", "2. 스케줄링 · 기동", 256, INFO, "info", sub="jnlp + 도구 컨테이너", lx=430)
d.msg("jnlp 컨테이너", "Controller", "3. Agent 역연결", 312, ACC, "acc", sub="TCP 50000 / WebSocket(HTTP(S))")
d.msg("Controller", "jnlp 컨테이너", "4. 단계 실행 지시", 368, OK, "ok", sub="Executor 배정 · 기본 컨테이너")
d.msg("Controller", "K8s API", "5a. pods/exec 요청", 424, OK, "ok", sub="container('maven') 호출")
# 5b 라벨은 jnlp 컨테이너 레인(602)을 피해 jnlp 컨테이너~Tool Container 중앙(724)에 배치 (마스크 불필요, 겹침 0)
d.msg("K8s API", "Tool Container", "5b. container() 실행", 476, OK, "ok", sub="exec 경로 jnlp 미경유", lx=724, mask=False)
d.msg("Controller", "K8s API", "6. Pod 정리", 536, WARN, "warn", dash="4 3", sub="podRetention 정책")

# ── 4. Legend ────────────────────────────────────────────────────────────────
d.legend(
    592,
    [
        ("Pod 프로비저닝", INFO),
        ("Agent 역연결 (핵심)", ACC),
        ("단계 · pods/exec 실행", OK),
        ("완료 후 정리", WARN),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.dynamic-pod-flow.svg"
d.save(str(out_path))
print("saved", out_path)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — Control Plane(controller-manager·API Server·kube-scheduler), Controller Pod(사이드카 4종 ↔ csi.sock ↔ CSI Controller), 외부 Storage Backend, Worker Node(kubelet·노드 사이드카 node-driver-registrar·CSI Node·노드 마운트 경계)의 실행 계층 구획과 사전 등록·API 감시·gRPC 소켓·마운트 흐름. focal 은 CSI Controller 1곳.
"""CSI 컴포넌트 아키텍처와 사이드카 5종 역할 분담 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Arch13(D):
    """한글 13px 가독성과 내부 존 헤더 규약을 지키는 Architecture 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def zone_in(self, x, y, w, h, label, c=MUTED):
        """존 경계 rect 와 상단 내부 라벨(테두리 걸침 방지, 첫 노드와 16px+ 여유)."""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = _has_kr(label)
        sz = 13 if kr else 12
        self.t(x + 16, y + 22, label, sz, c, KR if kr else MONO, "start", 600)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False, sub2=None, sub3=None):
        """실행 컴포넌트 카드. 배경 불투명 PAPER 위에 상태색 톤을 얹어 뒤 선을 가린다."""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub and sub2 and sub3:
            mid = y + h // 2
            self.t(cx, mid - 26, title, tsz, tc, tf, "middle", 600)
            for idx, txt in enumerate((sub, sub2, sub3)):
                sf = KR if _has_kr(txt) else MONO
                self.t(cx, mid - 6 + idx * 20, txt, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        elif sub and sub2:
            mid = y + h // 2
            self.t(cx, mid - 18, title, tsz, tc, tf, "middle", 600)
            sf1 = KR if _has_kr(sub) else MONO
            sf2 = KR if _has_kr(sub2) else MONO
            self.t(cx, mid + 4, sub, 13 if sf1 == KR else 11, MUTED, sf1, "middle", 400)
            self.t(cx, mid + 24, sub2, 13 if sf2 == KR else 11, MUTED, sf2, "middle", 400)
        elif sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 4, title, tsz, tc, tf, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 640
assert W % 4 == 0 and H % 4 == 0

d = Arch13(
    W,
    H,
    "ARCHITECTURE · 02-01 §1",
    "CSI 아키텍처와 사이드카 5종 역할 분담",
    "워커 노드에서 node-driver-registrar 와 kubelet 이 사전 등록과 CSINode 갱신을 마친 상태에서, PVC·Pod 생성 시 Control Plane 은 API 서버만 갱신하고 Controller Pod 의 사이드카 4종이 csi.sock gRPC 로 CSI Controller 와 외부 Storage Backend 를 호출하며, kubelet 이 호스트 csi.sock 으로 CSI Node 를 직접 불러 노드 연결 블록 장치나 NFS 공유를 파드 경로에 마운트하는 아키텍처 도식.",
    lead="시작: 노드 사전 등록 뒤, PVC·Pod 생성 시 API 경로(1~4)와 kubelet 직접 호출(5~6)로 나뉩니다",
)

# ── 1. 실행 계층 구획 (z-order: zones → arrows → nodes) ────────────────────
# Zone 1: Control Plane (x=16..216, y=96..576)
d.zone_in(16, 96, 200, 480, "CONTROL PLANE")
# Zone 2: Controller Pod (x=272..724, y=96..332)
d.zone_in(272, 96, 452, 236, "CONTROLLER POD (사이드카 4 + 드라이버)")
# Zone 3: Worker Node (x=272..940, y=360..576 — 노드 마운트 경계 포함)
d.zone_in(272, 360, 668, 216, "WORKER NODE (노드 사이드카 1 + CSI Node)")

# DaemonSet 내부 묶음 테두리 (node-driver-registrar + CSI Node)
d.o.append(
    f'<rect x="532" y="396" width="192" height="164" rx="6" '
    f'fill="{INK}04" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="3 3"/>'
)

# ── 2. 직각 연결 화살표 (nodes 보다 먼저 그림) ─────────────────────────────
# 1) controller-manager -> API Server (vertical, 62px)
d.arrow([(116, 200), (116, 262)], INFO, m="info", sw=1.5)
d.t(124, 236, "1 API 갱신", 13, INFO, KR, "start", 600)

# Scheduler -> API Server (vertical dashed, 82px)
d.arrow([(116, 452), (116, 370)], INFO, m="info", sw=1.3, dash="4 3")
d.t(124, 416, "Pod 배치", 13, INFO, KR, "start", 400)

# 2) API Server -> Controller Sidecars (좌측 분배 버스 x=280 연결)
d.arrow([(204, 296), (244, 296), (244, 224), (280, 224)], INFO, m="info", sw=1.5)
d.t(244, 204, "2 감시", 13, INFO, KR, "middle", 600)
d.line(280, 158, 280, 290, INFO, 1.2)
for sy in (158, 202, 246, 290):
    d.line(280, sy, 292, sy, INFO, 1.2)

# Sidecars -> 우측 수집 버스 x=460 (non-arrow lines)
for sy in (158, 202, 246, 290):
    d.line(448, sy, 460, sy, ACC, 1.2)
d.line(460, 158, 460, 290, ACC, 1.2)

# 3) Sidecars bus -> CSI Controller via emptyDir csi.sock (horizontal, 94px)
d.arrow([(460, 224), (554, 224)], ACC, m="acc", sw=1.6)
d.t(508, 212, "3 csi.sock", 12, ACC, MONO, "middle", 600)
d.t(508, 242, "gRPC", 12, MUTED, MONO, "middle", 400)

# 4) CSI Controller -> Storage Backend (horizontal, 78px; corridor 724..788 center=756)
d.arrow([(708, 224), (786, 224)], OK, m="ok", sw=1.5)
d.t(756, 212, "4 API", 12, OK, MONO, "middle", 600)

# Storage Backend -> Worker Node Mount Boundary (vertical dashed, 154px)
d.arrow([(864, 332), (864, 486)], OK, m="ok", sw=1.4, dash="4 3")
d.t(852, 428, "Attach · NFS 제공", 13, OK, KR, "end", 600)

# 사전 등록: node-driver-registrar -> kubelet (registration socket, horizontal left dashed)
d.arrow([(544, 436), (406, 436)], INFO, m="info", sw=1.4, dash="4 3")
d.t(468, 424, "사전 등록", 13, INFO, KR, "middle", 600)
d.t(468, 454, "-reg.sock", 11, MUTED, MONO, "middle", 400)

# 사전 등록: kubelet -> API Server (CSINode registration, dashed orthogonal)
d.arrow([(288, 468), (244, 468), (244, 340), (206, 340)], INFO, m="info", sw=1.3, dash="4 3")
d.t(244, 490, "사전:", 13, INFO, KR, "middle", 600)
d.t(244, 508, "CSINode", 11, INFO, MONO, "middle", 400)

# 5) kubelet -> CSI Node via host csi.sock (horizontal right, 138px)
d.arrow([(404, 520), (542, 520)], WARN, m="warn", sw=1.5)
d.t(468, 508, "5 csi.sock", 12, WARN, MONO, "middle", 600)
d.t(468, 538, "Stage · Publish", 11, MUTED, MONO, "middle", 400)

# 6) CSI Node -> Worker Node Mount Boundary (horizontal right, 82px)
d.arrow([(712, 520), (794, 520)], OK, m="ok", sw=1.5)
d.t(760, 508, "6 마운트", 13, OK, KR, "middle", 600)

# ── 3. 컴포넌트 노드 배치 ──────────────────────────────────────────────────
# Control Plane (x=28..204, w=176)
d.node(28, 136, 176, 64, "controller-manager", "pv · attachdetach", c=INFO)
d.node(28, 264, 176, 104, "API Server", "PVC · PV · CSIDriver", c=INFO, sub2="VolumeAttachment", sub3="CSINode")
d.node(28, 452, 176, 64, "kube-scheduler", "토폴로지 · RWOP", c=INFO)

# Controller Pod — Sidecars 4종 (x=292..448, w=156, stride=44px)
SIDECARS = [
    ("external-provisioner", 140),
    ("external-attacher", 184),
    ("external-resizer", 228),
    ("external-snapshotter", 272),
]
for nm, sy in SIDECARS:
    d.node(292, sy, 156, 36, nm, c=INFO)

# Controller Pod — CSI Controller (focal 1곳, x=556..708, w=152)
d.node(556, 176, 152, 96, "CSI Controller", "Controller 플러그인", c=ACC, focal=True, sub2="Create · Publish")

# External Storage Backend (x=788..940, y=96..332, w=152, h=236, center=864)
d.o.append(f'<rect x="788" y="96" width="152" height="236" rx="8" fill="{PAPER}"/>')
d.tone(788, 96, 152, 236, OK, r=8, op="12", sw=1.2)
d.t(864, 122, "Storage Backend", 12, OK, MONO, "middle", 600)
d.t(864, 144, "클라우드 · SAN · NFS", 13, MUTED, KR, "middle", 400)
d.box(800, 192, 128, 64, PAPER2, RULE, 0.8, 6)
d.t(864, 216, "볼륨 · 스냅샷", 13, INK, KR, "middle", 600)
d.t(864, 238, "Attach · Expand", 11, MUTED, MONO, "middle", 400)

# Worker Node — kubelet (x=288..404, w=116)
d.node(288, 408, 116, 144, "kubelet", "플러그인 감시", c=INFO, sub2="Node RPC 호출")

# Worker Node — DaemonSet (x=544..712, w=168)
d.node(544, 404, 168, 64, "node-driver-registrar", "노드 사이드카", c=INFO, sub2="plugins_registry")
d.node(544, 488, 168, 64, "CSI Node", "Node 플러그인", c=WARN, sub2="Identity · Node")

# Worker Node — 노드 마운트 경계 (x=796..932, y=488..552)
d.o.append(f'<rect x="796" y="488" width="136" height="64" rx="6" fill="{PAPER}"/>')
d.tone(796, 488, 136, 64, OK, r=6, op="12", sw=1.1)
d.t(864, 514, "노드 장치 · NFS", 13, INK, KR, "middle", 600)
d.t(864, 536, "포맷 · 파드 마운트", 13, MUTED, KR, "middle", 400)

# ── 4. 범례 (하단 여유 20px >= 16px) ───────────────────────────────────────
LEG_Y = 596
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("K8s 제어면 · 사이드카 5종", INFO),
        ("CSI Controller · csi.sock (강조)", ACC),
        ("CSI Node · Node RPC", WARN),
        ("외부 백엔드 · 마운트", OK),
    ],
)

out = d.save("02-01.csi-component-architecture.svg")
print("saved:", out)

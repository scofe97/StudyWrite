#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""Sidecar(Istio), Cilium Service Mesh, Istio Ambient 3모델의 실행 계층별 패킷 경유 경로 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

sys.dont_write_bytecode = True

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# ── 캔버스·열·실행 계층 존 좌표 (전부 4의 배수, W=980 ≤ 1000) ──────────────────
W = 980
LEFT_PAD = 12
RIGHT_PAD = 48
ZONE_W = W - LEFT_PAD - RIGHT_PAD  # 920 (x: 12..932)

COL_W = 244
COL_GAP = 20
COL_X = [156, 156 + COL_W + COL_GAP, 156 + 2 * (COL_W + COL_GAP)]  # 156, 420, 684
COL_CX = [x + COL_W // 2 for x in COL_X]  # 278, 542, 806

# 3개 평면 실행 계층 존 (max 3 flat zones 규약 준수; 좌측 144px 영역에 존 라벨 배치해 수직 화살표 교차 원천 차단)
Z1_Y, Z1_H = 140, 108  # 유저 공간 · Pod (140..248)
Z2_Y, Z2_H = 296, 112  # 커널 공간 · eBPF · TCP/IP (296..408)
Z3_Y, Z3_H = 456, 112  # 유저 공간 · Node / NS 공유 프록시 (456..568)

LEG_Y = 592
H = 640
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "ARCHITECTURE · SIDECAR VS CILIUM EBPF VS ISTIO AMBIENT",
    "실행 계층별 서비스 메시 데이터패스 경로 대조",
    "파드당 Sidecar(A), Cilium Service Mesh(B), Istio Ambient(C) 세 모델이 유저 공간 Pod, 커널 공간 eBPF·TCP/IP 스택, "
    "유저 공간 Node·Namespace 공유 프록시 세 실행 계층을 어떻게 거치는지 대조한다. "
    "Sidecar 는 앱과 파드 내 Envoy 사이에서 커널 TCP/IP 스택을 왕복 재진입한다. "
    "Cilium 은 eBPF 소켓 레벨 로드밸런싱으로 L3·L4 트래픽을 커널에서 단락 처리하고, L7 정책이나 Gateway API 가 걸린 트래픽만 "
    "TPROXY 로 노드 공유 cilium-envoy 에 선택 우회한다. "
    "Istio Ambient 는 istio-cni 가 로컬 ztunnel 캡처 포트(15001/15006)로 트래픽을 넘긴 뒤 ztunnel 이 HBONE(15008) L4 mTLS 를 맡고, "
    "L7 기능이 필요한 경우에만 HBONE(15008)으로 네임스페이스 단위 waypoint Envoy 를 경유한다.",
    lead="Cilium 은 L3·L4 를 커널 eBPF 에서 단락 처리하고, L7 프록시 배치 위치에서 Cilium(노드 공유)과 Ambient(NS 격리)가 갈립니다",
)

# ── 1) 열 머리글 (y=92, h=32) ───────────────────────────────────────────────
HEADERS = [
    ("A · 파드당 Sidecar", WARN),
    ("B · Cilium Mesh", ACC),
    ("C · Istio Ambient", OK),
]
for i, (label, col) in enumerate(HEADERS):
    x = COL_X[i]
    d.tone(x, 92, COL_W, 32, col, r=6, op="12", sw=1.0)
    d.t(COL_CX[i], 113, label, 13, col, KR, weight=600)

# ── 2) 실행 계층 존 3개 (z-order: zones → arrows → nodes) ───────────────────
d.zone(LEFT_PAD, Z1_Y, ZONE_W, Z1_H, "Pod (유저)", size=12, c=MUTED)
d.t(24, Z1_Y + 52, "유저 공간", 12, MUTED, KR, anchor="start", weight=600)
d.t(24, Z1_Y + 72, "앱 · 사이드카", 12, SOFT, KR, anchor="start")

d.zone(LEFT_PAD, Z2_Y, ZONE_W, Z2_H, "커널 (eBPF·TCP)", size=12, c=MUTED)
d.t(24, Z2_Y + 52, "커널 공간", 12, MUTED, KR, anchor="start", weight=600)
d.t(24, Z2_Y + 72, "L3·L4 · 가로채기", 12, SOFT, KR, anchor="start")

d.zone(LEFT_PAD, Z3_Y, ZONE_W, Z3_H, "공유 프록시", size=12, c=MUTED)
d.t(24, Z3_Y + 52, "유저 공간", 12, MUTED, KR, anchor="start", weight=600)
d.t(24, Z3_Y + 72, "노드 · NS 배치", 12, SOFT, KR, anchor="start")

# ── 3) 화살표 (수직·수평 직교만 사용, 대각선 금지) ──────────────────────────
# Col A: App(x=212) -> Kernel(y=320) -> Sidecar(x=312) -> Kernel(x=372)
d.arrow([(212, 232), (212, 320)], WARN, "warn", 1.4)
d.t(204, 276, "A1 가로채기", 13, WARN, KR, anchor="end", weight=600)

d.arrow([(312, 320), (312, 232)], WARN, "warn", 1.4)
d.t(304, 276, "A2 수신", 13, WARN, KR, anchor="end", weight=600)

d.arrow([(372, 232), (372, 320)], BAD, "bad", 1.5)
d.t(380, 276, "A3 재진입", 13, BAD, KR, anchor="start", weight=600)

# Col B: App(x=484) -> eBPF Kernel(y=320); L7만 TPROXY down(x=504) & return up(x=588)
d.arrow([(484, 232), (484, 320)], ACC, "acc", 1.6)
d.t(494, 276, "B1 소켓 단락 (NAT 생략)", 13, ACC, KR, anchor="start", weight=600)

d.arrow([(504, 392), (504, 480)], ACC, "acc", 1.4, dash="4 3")
d.t(496, 436, "B2 TPROXY", 13, ACC, KR, anchor="end", weight=600)

d.arrow([(588, 480), (588, 392)], WARN, "warn", 1.4, dash="4 3")
d.t(596, 436, "B3 복귀", 13, WARN, KR, anchor="start", weight=600)

# Col C: App(x=740) -> istio-cni Kernel(y=320) -> ztunnel(x=740, y=484) -> waypoint(HBONE 15008 경유)
d.arrow([(740, 232), (740, 320)], OK, "ok", 1.4)
d.t(750, 276, "C1 netns 규칙", 13, OK, KR, anchor="start", weight=600)

d.arrow([(740, 392), (740, 484)], OK, "ok", 1.4)
d.t(750, 436, "C2 로컬 캡처", 13, OK, KR, anchor="start", weight=600)

# ztunnel(692..792) -> waypoint(824..924), gap 32px (단방향 HBONE 15008 경유 후 목적지 전달)
d.arrow([(792, 516), (824, 516)], OK, "ok", 1.4, dash="4 3")
d.t(808, 474, "C3 HBONE 15008", 12, OK, MONO, anchor="middle", weight=600)

# ── 4) 노드 상자 ────────────────────────────────────────────────────────────
# Zone 1: Pod (y=164, h=68, bottom=232)
# Col A
d.tone(160, 164, 104, 68, INFO, r=6, op="14", sw=1.1)
d.t(212, 192, "App 컨테이너", 13, INFO, KR, weight=600)
d.t(212, 214, "시작: 요청", 12, MUTED, KR)

d.tone(284, 164, 116, 68, WARN, r=6, op="14", sw=1.1)
d.t(342, 192, "Sidecar Envoy", 12, WARN, MONO, weight=600)
d.t(342, 214, "파드당 1·L4+L7", 12, MUTED, KR)

# Col B
d.tone(440, 164, 204, 68, INFO, r=6, op="14", sw=1.1)
d.t(542, 192, "순수 App Pod", 13, INFO, KR, weight=600)
d.t(542, 214, "시작: 요청 · 사이드카 0", 12, MUTED, KR)

# Col C
d.tone(704, 164, 204, 68, INFO, r=6, op="14", sw=1.1)
d.t(806, 192, "순수 App Pod", 13, INFO, KR, weight=600)
d.t(806, 214, "시작: 요청 · 사이드카 0", 12, MUTED, KR)

# Zone 2: Kernel (y=320, h=72, bottom=392)
# Col A (커널 계층이므로 INFO 색으로 범례 '앱·커널'과 일치)
d.tone(164, 320, 232, 72, INFO, r=6, op="12", sw=1.1)
d.t(280, 348, "iptables · TCP/IP 스택", 13, INFO, KR, weight=600)
d.t(280, 372, "루프백 왕복 · 2회 순회", 12, MUTED, KR)

# Col B — 유일한 FOCAL 1곳
d.tone(428, 320, 228, 72, ACC, r=6, op="1A", sw=1.6)
d.t(542, 348, "eBPF 소켓 LB · L3/L4", 13, ACC, KR, weight=600)
d.t(542, 372, "connect()·sendmsg() 단락", 12, INK, KR)

# Col C
d.tone(692, 320, 228, 72, INFO, r=6, op="12", sw=1.1)
d.t(806, 348, "istio-cni netns 규칙", 13, INFO, KR, weight=600)
d.t(806, 372, "15001/15006 로컬 캡처", 12, MUTED, KR)

# Zone 3: Shared Proxy (y=480, h=68, bottom=548)
# Col A (빈 슬롯 — 공유 프록시 없음)
d.o.append(
    f'<rect x="164" y="480" width="232" height="68" rx="6" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="0.9" stroke-dasharray="4 4"/>'
)
d.t(280, 508, "공유 프록시 없음", 13, SOFT, KR, weight=600)
d.t(280, 530, "파드 수 N 비례 O(N) 메모리", 12, SOFT, KR)

# Col B
d.tone(436, 480, 212, 68, WARN, r=6, op="14", sw=1.1)
d.t(542, 508, "cilium-envoy (노드 공유)", 13, WARN, KR, weight=600)
d.t(542, 530, "DaemonSet · L7 정책·GW", 12, MUTED, KR)

# Col C
d.tone(692, 484, 100, 64, OK, r=6, op="14", sw=1.1)
d.t(742, 512, "ztunnel", 12, OK, MONO, weight=600)
d.t(742, 532, "Rust · HBONE", 12, MUTED, KR)

d.tone(824, 484, 100, 64, OK, r=6, op="14", sw=1.1)
d.t(874, 512, "waypoint", 12, OK, MONO, weight=600)
d.t(874, 532, "NS 격리 L7", 12, MUTED, KR)

# ── 5) 범례 (상태색 4종 + Focal 1종) ────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("앱·커널", INFO),
        ("사이드카·공유 L7", WARN),
        ("스택 재진입", BAD),
        ("eBPF 단락(Focal)", ACC),
        ("Ambient 분리", OK),
    ],
)

out = ASSETS / "01-01.sidecar-cilium-ambient-datapath.svg"
d.save(str(out))
print(f"wrote {out.name}")

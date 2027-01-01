#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""RuntimeClass Admission · kube-scheduler · kubelet CRI · containerd 심 분기 아키텍처.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
실제 설정 필드(runtimeClassName, handler, nodeSelector, podFixed, runtime_type)가
Control Plane -> Worker Node (Userspace -> Isolation Boundary) 를 통과하며
다른 Pod의 runc 경로(5a/6a)와 spin-v2 WASI 경로(5b/6b, /pause Linux 분기 포함)로 갈라지는 흐름을 보인다.
"""
import importlib.util
import pathlib
import sys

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


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def draw_zone(d, x, y, w, h, label, size=12, c=MUTED, fill_op="05", stroke_op="33", dash="4 4"):
    """실행 계층·권한 경계 구획 (상단 내부 여백 라벨, 테두리 겹침 방지)."""
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}{fill_op}" stroke="{INK}{stroke_op}" stroke-width="1"{dash_attr}/>'
    )
    d.t(x + 16, y + 20, label, size, c, KR if has_kr(label) else MONO, "start", 600)


def node_card(d, x, y, w, h, title, line2, line3=None, c=INFO, focal=False):
    sw = 1.4 if focal else 1.2
    op = "18" if focal else "12"
    d.tone(x, y, w, h, c, r=6, op=op, sw=sw)
    cx = x + w / 2
    s_t = 14 if has_kr(title) else 13
    s_2 = 13 if has_kr(line2) else 12
    if line3 is None:
        d.t(cx, y + h / 2 - 4, title, s_t, c, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + h / 2 + 16, line2, s_2, MUTED, KR if has_kr(line2) else MONO, "middle", 400)
    else:
        s_3 = 13 if has_kr(line3) else 12
        d.t(cx, y + 20, title, s_t, c, KR if has_kr(title) else MONO, "middle", 600)
        d.t(cx, y + 40, line2, s_2, INK, KR if has_kr(line2) else MONO, "middle", 400)
        d.t(cx, y + 58, line3, s_3, MUTED, KR if has_kr(line3) else MONO, "middle", 400)


def badge(d, cx, cy, txt, c):
    """순서 번호 알약 배지 (rx=9 로 chip 규칙 회피, 숫자 완전 감쌈)."""
    w = 24 if len(txt) <= 1 else 30
    d.o.append(
        f'<rect x="{cx - w / 2}" y="{cy - 9}" width="{w}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(cx, cy + 4, txt, 11, c, MONO, "middle", 600)


W, H = 920, 764
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES · RUNTIMECLASS · RUNWASI",
    "RuntimeClass와 containerd 심 분기",
    "Pod 매니페스트의 runtimeClassName이 RuntimeClass Admission에서 handler spin-v2를 조회하고 kube-scheduler와 워커 노드의 kubelet CRI, containerd config.toml을 거쳐 runc와 WASI 격리 경계로 갈라지는 실행 아키텍처",
    lead="runtimeClassName이 Admission·CRI·containerd 테이블을 거쳐 워커 노드 안의 runc와 WASI 격리로 분기"
)

# ── 1. 실행 계층 구획 (z-order: outer zones -> inner zones -> arrows -> nodes) ──
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 872, 120
ZW_X, ZW_Y, ZW_W, ZW_H = 24, 260, 872, 444
ZU_X, ZU_Y, ZU_W, ZU_H = 36, 292, 848, 224
ZI_X, ZI_Y, ZI_W, ZI_H = 36, 556, 848, 132

draw_zone(d, Z1_X, Z1_Y, Z1_W, Z1_H, "CONTROL PLANE")
draw_zone(d, ZW_X, ZW_Y, ZW_W, ZW_H, "WORKER NODE", fill_op="03", stroke_op="44", dash=None)
draw_zone(d, ZU_X, ZU_Y, ZU_W, ZU_H, "USERSPACE")
draw_zone(d, ZI_X, ZI_Y, ZI_W, ZI_H, "ISOLATION BOUNDARY")

# ── 노드 좌표 (모두 4의 배수, 존 라벨 하단 y+20 에서 16px 이상 이격) ────────
# Zone 1 (y = 132..204, h = 72)
POD_X, POD_Y, POD_W, POD_H = 40, 132, 212, 72
ADM_X, ADM_Y, ADM_W, ADM_H = 308, 132, 300, 72
SCH_X, SCH_Y, SCH_W, SCH_H = 664, 132, 216, 72

# Worker Node Userspace Row A (y = 328..396, h = 68)
KBL_X, KBL_Y, KBL_W, KBL_H = 52, 328, 300, 68
CTD_X, CTD_Y, CTD_W, CTD_H = 456, 328, 412, 68

# Worker Node Userspace Row B (y = 444..504, h = 60)
SHM_R_X, SHM_R_Y, SHM_R_W, SHM_R_H = 52, 444, 372, 60
SHM_W_X, SHM_W_Y, SHM_W_W, SHM_W_H = 496, 444, 372, 60

# Worker Node Isolation Boundary (y = 592..668, h = 76)
EXE_R_X, EXE_R_Y, EXE_R_W, EXE_R_H = 52, 592, 372, 76
EXE_W_X, EXE_W_Y, EXE_W_W, EXE_W_H = 496, 592, 372, 76

# ── 2. 직교 화살표 (노드보다 먼저 그려 z-order 확보) ──────────────────────
# 1. Pod -> RuntimeClass Admission (수평)
d.path(f"M {POD_X + POD_W} 168 H {ADM_X - 2}", INFO, 1.4, m="info")
badge(d, 280, 148, "1", INFO)

# 2. RuntimeClass Admission -> kube-scheduler (수평)
d.path(f"M {ADM_X + ADM_W} 168 H {SCH_X - 2}", INFO, 1.4, m="info")
badge(d, 636, 148, "2", INFO)

# 3. kube-scheduler -> kubelet (x=204 는 USERSPACE x=52..120 우측으로 완전 이격)
d.path(
    f"M {SCH_X + 108} {SCH_Y + SCH_H} V 236 Q {SCH_X + 108} 244 {SCH_X + 100} 244 "
    f"H 212 Q 204 244 204 252 V {KBL_Y - 2}",
    INFO, 1.4, m="info"
)
badge(d, 492, 228, "3", INFO)
d.t(516, 232, "Pod 바인딩", 13, INFO, KR, "start", 600)

# 4. kubelet -> containerd (수평 CRI gRPC)
d.path(f"M {KBL_X + KBL_W} 362 H {CTD_X - 2}", INFO, 1.4, m="info")
badge(d, 404, 342, "4", INFO)
d.t(404, 382, "CRI gRPC", 12, INFO, MONO, "middle", 600)

# 5a. containerd -> containerd-shim-runc-v2 (다른 Pod의 기본 runc 경로, WARN)
d.path(
    f"M {CTD_X + 76} {CTD_Y + CTD_H} V 416 Q {CTD_X + 76} 424 {CTD_X + 68} 424 "
    f"H 244 Q 236 424 236 432 V {SHM_R_Y - 2}",
    WARN, 1.4, m="warn"
)
badge(d, 412, 408, "5a", WARN)
d.t(388, 412, "다른 Pod (미지정·runc)", 13, WARN, KR, "end", 600)

# 5b. containerd -> containerd-shim-spin-v2 (Wasm 경로, OK)
d.path(f"M 684 {CTD_Y + CTD_H} V {SHM_W_Y - 2}", OK, 1.4, m="ok")
badge(d, 712, 418, "5b", OK)
d.t(734, 422, "handler: spin-v2", 12, OK, MONO, "start", 600)

# 6a. runc shim -> Linux Container (x=284 는 ISOLATION BOUNDARY x=52..192 우측으로 이격)
d.path(f"M 284 {SHM_R_Y + SHM_R_H} V {EXE_R_Y - 2}", WARN, 1.4, m="warn")
badge(d, 256, 536, "6a", WARN)
d.t(298, 540, "rootfs·syscall", 12, WARN, MONO, "start", 600)

# 6b. spin shim -> WASI Isolation Sandbox
d.path(f"M 684 {SHM_W_Y + SHM_W_H} V {EXE_W_Y - 2}", OK, 1.4, m="ok")
badge(d, 712, 536, "6b", OK)
d.t(734, 540, ".wasm · /pause 분기", 13, OK, KR, "start", 600)

# ── 3. 노드 카드 ─────────────────────────────────────────────────────────
node_card(d, POD_X, POD_Y, POD_W, POD_H, "시작: Pod 생성", "runtimeClassName:", "wasmtime-spin-v2", c=INFO)
node_card(d, ADM_X, ADM_Y, ADM_W, ADM_H, "RuntimeClass Admission", "handler: spin-v2 · spin=true", "podFixed 주입 (선언 시)", c=INFO)
node_card(d, SCH_X, SCH_Y, SCH_W, SCH_H, "kube-scheduler", "spin=true 노드 선택", "requests+overhead", c=INFO)

node_card(d, KBL_X, KBL_Y, KBL_W, KBL_H, "kubelet", "RunPodSandbox(handler)", "CreateContainer(sandbox_id)", c=INFO)
node_card(d, CTD_X, CTD_Y, CTD_W, CTD_H, "containerd 테이블", "runtimes.<handler> → runtime_type", c=ACC, focal=True)

node_card(d, SHM_R_X, SHM_R_Y, SHM_R_W, SHM_R_H, "containerd-shim-runc-v2", "io.containerd.runc.v2", c=WARN)
node_card(d, SHM_W_X, SHM_W_Y, SHM_W_W, SHM_W_H, "containerd-shim-spin-v2", "io.containerd.spin.v2 · AOT", c=OK)

node_card(d, EXE_R_X, EXE_R_Y, EXE_R_W, EXE_R_H, "Linux 컨테이너 (runc)", "호스트 커널 공유 · NS · cgroup", c=WARN)
node_card(d, EXE_W_X, EXE_W_Y, EXE_W_W, EXE_W_H, "WASI 격리 샌드박스", "선형 메모리 · 명시 권한 · NS/cgroup", "/pause는 Linux 분기", c=OK)

# ── 4. 범례 ──────────────────────────────────────────────────────────────
LEG_Y = 720
assert H - (LEG_Y + 24) >= 16
d.legend(LEG_Y, [
    ("제어·CRI 경로", INFO),
    ("containerd 분기", ACC),
    ("runc 공유 커널", WARN),
    ("runwasi WASI 격리", OK),
])

d.save("02-04.runtimeclass-shim-dispatch.svg")

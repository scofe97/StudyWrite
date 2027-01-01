#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""runwasi OCI 레이어 자동 분기와 AOT 사전 컴파일 캐시 흐름도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
한 Pod 안에서 /pause 컨테이너는 ExecutorType::Linux 로, .wasm OCI 레이어는
ExecutorType::Wasm 으로 갈라지며 AOT 캐시 히트/미스를 거쳐 같은 Pod NS·cgroup 을 공유하는 흐름을 보인다.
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


def oval(d, x, y, w, h, label, c=INFO):
    d.tone(x, y, w, h, c, r=20, op="14", sw=1.3)
    d.t(x + w / 2, y + h / 2 + 5, label, 13, INK, KR if has_kr(label) else MONO, "middle", 600)


def step_box(d, x, y, w, h, title, sub, c=INFO):
    d.tone(x, y, w, h, c, r=6, op="12", sw=1.2)
    cx = x + w / 2
    d.t(cx, y + h / 2 - 4, title, 13, c, KR if has_kr(title) else MONO, "middle", 600)
    d.t(cx, y + h / 2 + 15, sub, 12, MUTED, KR if has_kr(sub) else MONO, "middle", 400)


def diamond(d, cx, cy, hw, hh, line1, line2, c=INFO, focal=False):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    op = "18" if focal else "12"
    sw = 1.5 if focal else 1.2
    d.o.append(f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>')
    d.t(cx, cy - 3, line1, 13, INK, KR if has_kr(line1) else MONO, "middle", 600)
    d.t(cx, cy + 15, line2, 12, c if focal else MUTED, KR if has_kr(line2) else MONO, "middle", 500)


def badge(d, cx, cy, txt, c):
    w = 24 if len(txt) <= 1 else 30
    d.o.append(
        f'<rect x="{cx - w / 2}" y="{cy - 9}" width="{w}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(cx, cy + 4, txt, 11, c, MONO, "middle", 600)


def draw_zone(d, x, y, w, h, label, label_x=None, anchor="start"):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    lx = label_x if label_x is not None else x + 16
    d.t(lx, y + 20, label, 12, MUTED, KR if has_kr(label) else MONO, anchor, 600)


W, H = 920, 656
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "RUNWASI · OCI LAYER DISPATCH · AOT CACHE",
    "runwasi OCI 분기와 AOT 캐시 흐름",
    "한 Pod 안에서 /pause는 Linux 컨테이너로, .wasm 레이어는 AOT 캐시 조회와 사전 컴파일을 거쳐 Wasmtime으로 실행되며 같은 Pod 네임스페이스와 cgroup을 공유하는 흐름",
    lead="runwasi Executor가 OCI 레이어로 Linux와 Wasm 실행을 가르고 AOT 캐시를 재사용"
)

# ── 1. 하단 Pod Sandbox 공유 구획 (라벨은 화살표 x=168 · x=604 사이 중앙 x=396 에 배치) ──
draw_zone(d, 32, 464, 856, 124, "POD SANDBOX (공유 NS · cgroup)", label_x=396, anchor="middle")

# ── 2. 직교 화살표 (노드보다 먼저) ────────────────────────────────────────
# 1. Start -> Diamond 1 (OCI 레이어 판별)
d.path("M 460 136 V 170", INFO, 1.4, m="info")
badge(d, 434, 152, "1", INFO)
d.t(474, 156, "OCI 레이어 검사", 12, INFO, KR, "start", 600)

# 2a. Diamond 1 (No) -> Linux 분기
d.path("M 332 216 H 176 Q 168 216 168 224 V 294", WARN, 1.4, m="warn")
badge(d, 248, 198, "2a", WARN)
d.t(248, 236, "없음 (/pause)", 12, WARN, KR, "middle", 600)

# 3a. Linux Executor -> /pause 프로세스
d.path("M 168 356 V 502", WARN, 1.4, m="warn")
badge(d, 140, 412, "3a", WARN)
d.t(182, 416, "일반 Linux 실행", 12, WARN, KR, "start", 600)

# 2b. Diamond 1 (Yes) -> Diamond 2 (AOT 캐시)
d.path("M 588 216 H 716 Q 724 216 724 224 V 258", OK, 1.4, m="ok")
badge(d, 656, 198, "2b", OK)
d.t(656, 236, "있음 (.wasm)", 12, OK, KR, "middle", 600)

# 3b. Diamond 2 (Miss) -> AOT 컴파일
d.path("M 592 308 H 432 Q 424 308 424 316 V 346", INFO, 1.4, m="info")
badge(d, 508, 290, "3b", INFO)
d.t(508, 328, "캐시 미스", 12, INFO, KR, "middle", 600)

# 4. AOT 컴파일 -> Wasm 실행 (캐시 저장 후 적재)
d.path("M 424 408 V 428 Q 424 436 432 436 H 596 Q 604 436 604 444 V 502", INFO, 1.4, m="info")
badge(d, 512, 420, "4", INFO)
d.t(512, 454, "캐시 저장·적재", 12, INFO, KR, "middle", 600)

# 3c. Diamond 2 (Hit) -> Wasm 실행 (즉시 적재)
d.path("M 724 356 V 502", OK, 1.4, m="ok")
badge(d, 754, 412, "3c", OK)
d.t(778, 416, "캐시 히트", 12, OK, KR, "start", 600)

# 공유 NS·cgroup 표시 (점선 수평선)
d.line(292, 536, 532, 536, MUTED, 1.1, dash="4 4")
d.t(412, 524, "같은 Pod IP · NS · cgroup 공유", 12, MUTED, KR, "middle", 600)

# ── 3. 노드 (오벌 · 마름모 · 단계 상자) ───────────────────────────────────
oval(d, 224, 96, 472, 40, "시작: 컨테이너 기동 (containerd-shim-spin-v2)", c=INFO)

diamond(d, 460, 216, 128, 44, "OCI 이미지에", ".wasm 레이어?", c=ACC, focal=True)
diamond(d, 724, 308, 132, 48, "AOT 캐시 히트?", "precompiled 라벨", c=INFO)

step_box(d, 48, 296, 240, 60, "ExecutorType::Linux", "youki libcontainer 실행", c=WARN)
step_box(d, 316, 348, 216, 60, "SpinCompiler AOT", "기계어 컴파일 · 콘텐츠 저장", c=INFO)

step_box(d, 48, 504, 244, 64, "/pause 컨테이너", "Pod IP · net/ipc/uts 유지", c=WARN)
step_box(d, 532, 504, 336, 64, "ExecutorType::Wasm", "Wasmtime · run_wasi 앱 실행", c=OK)

# ── 4. 범례 ──────────────────────────────────────────────────────────────
LEG_Y = 612
assert H - (LEG_Y + 24) >= 16
d.legend(LEG_Y, [
    ("공통·캐시 생성", INFO),
    ("OCI 레이어 판별", ACC),
    ("Linux 분기 (/pause)", WARN),
    ("Wasm·캐시 히트", OK),
])

d.save("02-04.runwasi-layer-aot.svg")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-bar — 가로 비례 누적 막대 비교와 6.0 GB 한도선. 상단 막대(JVM 시야, MaxRAMPercentage 80% 한도 4.8 GB 안 Used Heap 4.37 GB = Max 대비 91% · 6 GB 대비 73%, 여유 0.43 GB 지시선 연결)와 하단 막대(커널 cgroup 시야, memory.current (+캐시·커널) = Heap 4.37 GB + 관측 오프힙 ~1.03 GB + 사각지대 ~0.60 GB 합산 → memory.max 6.0 GB 도달 → cgroup OOM killer SIGKILL Exit 137)를 동일 0~6 GB 축 위에 대조한다. focal 은 사각지대 ~0.60 GB 구간 1곳.
"""JVM 시야와 커널 cgroup 시야의 메모리 격차 누적 막대 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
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


class D2(D):
    """공용 dd.py 수정 없이 요약·범례 한글 크기와 좌우 여백 대칭을 맞춘다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 12, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 12.5, MUTED, KR, "start")
            tw = sum(12.5 if "가" <= ch <= "힣" else 7.6 for ch in lab)
            x += 34 + tw


# ── Horizontal Stacked Bar 좌표 공식 (0~6.0 GB 비례 축, 모든 기준 좌표 4의 배수) ──
W, H = 960, 448
PLOT_X0 = 192
PX_PER_GB = 96
MAX_GB = 6.0
LIMIT_X = PLOT_X0 + int(MAX_GB * PX_PER_GB)  # 768

HEAP_GB = 4.37
JVM_MAX_GB = 4.80
OBS_OFF_GB = 1.03  # Non-Heap ~397 MB + Buffer Pool ~630 MB = 1,027 MB ≈ 1.03 GB

HEAP_W = round(HEAP_GB * PX_PER_GB)                 # 420
JVM_MAX_X = PLOT_X0 + round(JVM_MAX_GB * PX_PER_GB) # 653
OFFHEAP_X = PLOT_X0 + HEAP_W                        # 612
OBS_W = round(OBS_OFF_GB * PX_PER_GB)               # 99
GAP_X = OFFHEAP_X + OBS_W                           # 711
GAP_W = LIMIT_X - GAP_X                             # 57

GRID_Y1, GRID_Y2 = 132, 360
ROW1_Y, ROW2_Y = 148, 236
BAR_H = 52
OUT_X, OUT_W, OUT_H = 788, 160, 44
LEGEND_Y = 404  # 하단 여유 448 - (404 + 24) = 20px >= 16px

assert W % 4 == 0 and H % 4 == 0
assert GAP_X + GAP_W == LIMIT_X

d = D2(
    W,
    H,
    "STACKED BAR · 02-01 §2",
    "JVM 시야와 커널 cgroup 시야의 메모리 격차",
    "동일한 0~6.0 GB 축 위에서 JVM 시야(MaxRAMPercentage 80% 한도 4.8 GB 안 Used Heap 4.37 GB = Max 대비 91%, 6 GB 대비 73%, GC 여유 0.43 GB)와 커널 cgroup 시야(memory.current (+캐시·커널) = Heap 4.37 GB + 관측 오프힙 ~1.03 GB[Non-Heap 397 MB · Buffer Pool 630 MB] + 사각지대 ~0.60 GB[NMT G1 GC ~100~150 MB · 힙 덤프 JImage 153 MB · 기타] = limits.memory / memory.max 6.0 GB 도달 → SIGKILL Exit 137)를 대조하는 가로 비례 누적 막대 도식.",
    lead="JVM 은 4.37 GB 를 4.8 GB 안으로 보지만, 커널 memory.current 는 오프힙 ~1.63 GB 를 더해 6.0 GB 에서 종료합니다",
)

# ── 1) 수직 눈금선 및 기준선 (0~6 GB, truncate 금지: 0부터 시작) ─────────────
for gb in range(0, 7):
    gx = PLOT_X0 + gb * PX_PER_GB
    if gb == 0:
        d.line(gx, GRID_Y1, gx, GRID_Y2, f"{INK}40", 1.0)
    elif gb < 6:
        d.line(gx, GRID_Y1, gx, GRID_Y2, f"{INK}14", 0.8)
    else:
        d.line(gx, GRID_Y1, gx, GRID_Y2, BAD, 1.6, dash="4 3")

    tick_col = BAD if gb == 6 else MUTED
    tick_w = 700 if gb == 6 else 400
    d.t(gx, GRID_Y2 + 20, f"{gb} GB", 11, tick_col, MONO, "middle", tick_w)

# X축 바닥선
d.line(PLOT_X0, GRID_Y2, LIMIT_X, GRID_Y2, f"{INK}40", 1.0)

# JVM 4.8 GB 상한 보조선 (Row 1 구간 한정)
d.line(JVM_MAX_X, GRID_Y1, JVM_MAX_X, ROW1_Y + BAR_H + 8, OK, 1.2, dash="3 3")
d.t(JVM_MAX_X - 4, GRID_Y1 - 8, "Max Heap 4.8 GB", 11, OK, MONO, "end", 600)

# 6.0 GB 한도 상단 라벨
d.t(LIMIT_X, GRID_Y1 - 24, "limits.memory = 6.0 GB", 11, BAD, MONO, "middle", 700)
d.t(LIMIT_X, GRID_Y1 - 8, "cgroup memory.max", 10.5, BAD, MONO, "middle", 500)

# ── 2) Row 1: JVM 시야 (Used Heap 4.37 GB / Max Heap 4.80 GB) ────────────────
d.t(PLOT_X0 - 12, ROW1_Y + 22, "JVM 시야", 14, INK, KR, "end", 700)
d.t(PLOT_X0 - 12, ROW1_Y + 42, "MaxRAM 80% (4.8 GB)", 11, MUTED, MONO, "end", 400)

# 4.37~4.80 GB 미사용 힙 여유 트랙 (OK 테두리로 정상 여유 표시)
d.o.append(
    f'<rect x="{OFFHEAP_X}" y="{ROW1_Y}" width="{JVM_MAX_X - OFFHEAP_X}" height="{BAR_H}" '
    f'rx="2" fill="{OK}14" stroke="{OK}" stroke-width="1.0"/>'
)

# Used Heap 4.37 GB 막대 (두 행 모두 INFO 로 색 통일)
d.o.append(f'<rect x="{PLOT_X0}" y="{ROW1_Y}" width="{HEAP_W}" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.tone(PLOT_X0, ROW1_Y, HEAP_W, BAR_H, INFO, r=4, op="16", sw=1.3)
d.t(PLOT_X0 + HEAP_W // 2, ROW1_Y + 22, "Used Heap 4.37 GB", 13.5, INK, MONO, "middle", 700)
d.t(PLOT_X0 + HEAP_W // 2, ROW1_Y + 42, "Max 대비 91% (6 GB 대비 73%)", 12.5, INFO, KR, "middle", 600)

# 여유 트랙(0.43 GB) → Row 1 판정 카드 지시선
r1_out_y = ROW1_Y + (BAR_H - OUT_H) // 2
d.line(JVM_MAX_X + 2, ROW1_Y + BAR_H // 2, OUT_X - 4, ROW1_Y + BAR_H // 2, OK, 1.1, dash="3 2")
d.o.append(f'<circle cx="{JVM_MAX_X}" cy="{ROW1_Y + BAR_H // 2}" r="3" fill="{OK}"/>')
d.tone(OUT_X, r1_out_y, OUT_W, OUT_H, OK, r=6, op="12", sw=1.1)
d.t(OUT_X + OUT_W // 2, r1_out_y + 19, "정상 구간 착시", 13, OK, KR, "middle", 700)
d.t(OUT_X + OUT_W // 2, r1_out_y + 37, "GC 여유 0.43 GB", 12.5, MUTED, KR, "middle", 400)

# ── 3) Row 2: 커널 cgroup 시야 (4.37 + ~1.03 + ~0.60 = 6.00 GB) ─────────────
d.t(PLOT_X0 - 12, ROW2_Y + 22, "커널 cgroup 시야", 14, INK, KR, "end", 700)
d.t(PLOT_X0 - 12, ROW2_Y + 42, "memory.current + 캐시·커널", 11.5, MUTED, KR, "end", 400)

# 구간 A: JVM Heap 4.37 GB (INFO — Row 1 과 동일 색)
d.o.append(f'<rect x="{PLOT_X0}" y="{ROW2_Y}" width="{HEAP_W}" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.tone(PLOT_X0, ROW2_Y, HEAP_W, BAR_H, INFO, r=4, op="16", sw=1.3)
d.t(PLOT_X0 + HEAP_W // 2, ROW2_Y + 22, "JVM Heap 4.37 GB", 13.5, INK, MONO, "middle", 700)
d.t(PLOT_X0 + HEAP_W // 2, ROW2_Y + 42, "JMX · Grafana 관측", 12.5, MUTED, KR, "middle", 400)

# 구간 B: 관측 오프힙 ~1.03 GB (WARN)
d.o.append(f'<rect x="{OFFHEAP_X}" y="{ROW2_Y}" width="{OBS_W}" height="{BAR_H}" rx="3" fill="{PAPER}"/>')
d.tone(OFFHEAP_X, ROW2_Y, OBS_W, BAR_H, WARN, r=3, op="16", sw=1.2)
d.t(OFFHEAP_X + OBS_W // 2, ROW2_Y + 22, "관측 ~1.03", 12, WARN, KR, "middle", 700)
d.t(OFFHEAP_X + OBS_W // 2, ROW2_Y + 41, "1,027 MB", 10.5, MUTED, MONO, "middle", 500)

# 구간 C: 사각지대 ~0.60 GB (FOCAL 1곳: ACC)
d.o.append(f'<rect x="{GAP_X}" y="{ROW2_Y}" width="{GAP_W}" height="{BAR_H}" rx="3" fill="{PAPER}"/>')
d.tone(GAP_X, ROW2_Y, GAP_W, BAR_H, ACC, r=3, op="24", sw=1.8)
d.t(GAP_X + GAP_W // 2, ROW2_Y + 22, "~0.60", 10.5, ACC, MONO, "middle", 700)
d.t(GAP_X + GAP_W // 2, ROW2_Y + 41, "GB", 10.5, INK, MONO, "middle", 600)

# 브래킷 1: 관측 ~1.03 GB (612~711) 하단 귀속 주석
b1_y = ROW2_Y + BAR_H + 8
d.line(OFFHEAP_X + 2, b1_y - 4, OFFHEAP_X + 2, b1_y, WARN, 1.0)
d.line(GAP_X - 2, b1_y - 4, GAP_X - 2, b1_y, WARN, 1.0)
d.line(OFFHEAP_X + 2, b1_y, GAP_X - 2, b1_y, WARN, 1.0)
d.o.append(f'<rect x="330" y="{b1_y + 4}" width="368" height="20" fill="{PAPER}"/>')
d.t(
    GAP_X - 14,
    b1_y + 18,
    "Non-Heap 397 MB · Buffer Pool 630 MB (Artery·Netty)",
    10.5,
    WARN,
    MONO,
    "end",
    500,
)

# 브래킷 2: 사각지대 ~0.60 GB (711~768) 하단 귀속 주석 (한 단 내려 겹침 차단)
b2_y = ROW2_Y + BAR_H + 36
d.line(GAP_X + 2, ROW2_Y + BAR_H + 4, GAP_X + 2, b2_y, ACC, 1.2)
d.line(LIMIT_X - 2, ROW2_Y + BAR_H + 4, LIMIT_X - 2, b2_y, ACC, 1.2)
d.line(GAP_X + 2, b2_y, LIMIT_X - 2, b2_y, ACC, 1.2)
d.o.append(f'<rect x="444" y="{b2_y + 4}" width="322" height="20" fill="{PAPER}"/>')
d.t(
    LIMIT_X - 4,
    b2_y + 18,
    "G1 GC ~100~150 MB(NMT) · JImage 153 MB(덤프)",
    12,
    ACC,
    KR,
    "end",
    600,
)

# 6.0 GB 벽 도달 → OOM Killer 화살표 및 결과 카드
r2_out_y = ROW2_Y + (BAR_H - OUT_H) // 2
d.arrow([(LIMIT_X, ROW2_Y + BAR_H // 2), (OUT_X - 2, ROW2_Y + BAR_H // 2)], BAD, "bad", 1.6)
d.tone(OUT_X, r2_out_y, OUT_W, OUT_H, BAD, r=6, op="18", sw=1.5)
d.t(OUT_X + OUT_W // 2, r2_out_y + 19, "cgroup OOM Killer", 12, BAD, MONO, "middle", 700)
d.t(OUT_X + OUT_W // 2, r2_out_y + 37, "SIGKILL · Exit 137", 11.5, INK, MONO, "middle", 600)

# ── 4) 범례 (하단 여유 20px >= 16px, 상태색 4 + focal 1) ────────────────────
d.legend(
    LEGEND_Y,
    [
        ("JVM Heap 4.37 GB", INFO),
        ("Max Heap 여유 0.43 GB", OK),
        ("관측 오프힙 ~1.03 GB", WARN),
        ("사각지대 ~0.60 GB", ACC),
        ("6 GB 한도 · OOM", BAD),
    ],
)

out = d.save(str(ASSETS / "02-01.jvm-vs-cgroup-memory-limit.svg"))
print("saved:", out)

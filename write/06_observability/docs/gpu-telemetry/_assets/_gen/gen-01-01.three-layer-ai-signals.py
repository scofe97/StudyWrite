#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""GPU 하드웨어·추론 서빙·에이전트 실행 3층 AI 관측 신호 카탈로그와 교차 진단 축 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ImportError:
    _dd_src = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D, esc = _dd.D, _dd.esc
    PAPER2, INK, MUTED, SOFT, RULE = _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.SOFT, _dd.RULE
    ACC, OK, WARN, INFO = _dd.ACC, _dd.OK, _dd.WARN, _dd.INFO
    KR, MONO = _dd.KR, _dd.MONO


def _fam(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class LayerD(D):
    """폭 920 본문 가독성(12px / 920 = 1.3%)에 맞춰 lead 와 범례를 12px 로 출력한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            kr_cnt = sum(1 for ch in lab if "가" <= ch <= "힣")
            asc_cnt = len(lab) - kr_cnt
            x += 22 + int(kr_cnt * 12.5 + asc_cnt * 7.2) + 32


# 4px 격자 상수 (W=920, 본문 12px = 1.30%)
W = 920
STACK_X = 88
STACK_W = 784  # 88 + 784 = 872 (= W - 48)
Y0 = 104
LAYER_H = 84
BAR_H = 60

# (tag, name, sub_l, sig_r1, sig_r2, col, is_focal, is_axis, y, h)
rows = [
    (
        "L3",
        "에이전트 실행 층",
        "도구 호출 실패 · 토큰 비용 · 평가 점수",
        "gen_ai.invoke_agent · gen_ai.execute_tool",
        "gen_ai.usage.* · Score · Langfuse · Tempo",
        OK,
        False,
        False,
        104,
        LAYER_H,
    ),
    (
        "L2",
        "추론 서빙 층 (핵심 브리지)",
        "대기열 적체 · KV 캐시 선점 · TTFT·TPOT",
        "vllm:num_requests_waiting · kv_cache_usage_perc",
        "TTFT · TPOT · vllm:num_preemptions",
        ACC,
        True,
        False,
        204,
        LAYER_H,
    ),
    (
        "L1",
        "GPU 하드웨어 층",
        "VRAM 누수 · XID 오류 · HBM 대역폭",
        "DCGM_FI_DEV_FB_USED · DCGM_FI_DEV_XID_ERRORS",
        "DCGM_FI_DEV_GPU_UTIL · PROF_DRAM_ACTIVE · MIG",
        INFO,
        False,
        False,
        304,
        LAYER_H,
    ),
    (
        "상관",
        "교차 진단 축 · 공통 조인 키",
        "동일 시간창 정렬로 원인 층 특정",
        "trace_id ↔ pod · namespace · GPU_I_ID",
        "Prometheus · Tempo · Langfuse → Grafana",
        WARN,
        False,
        True,
        404,
        BAR_H,
    ),
]

STACK_BOT = 404 + BAR_H  # 464
LEGEND_Y = STACK_BOT + 24  # 488
H = LEGEND_Y + 48  # 536
assert W % 4 == 0 and H % 4 == 0 and H - (LEGEND_Y + 24) >= 16

d = LayerD(
    W,
    H,
    "AI OBSERVABILITY · THREE-LAYER SIGNAL CATALOG",
    "3층 AI 관측 신호 카탈로그와 교차 진단 축",
    "상단 L3 에이전트 실행 층(gen_ai.invoke_agent, gen_ai.execute_tool, gen_ai.usage.*, 평가 점수), "
    "중단 L2 추론 서빙 층(vllm:num_requests_waiting, vllm:kv_cache_usage_perc, TTFT·TPOT, num_preemptions), "
    "하단 L1 GPU 하드웨어 층(DCGM_FI_DEV_FB_USED, DCGM_FI_DEV_XID_ERRORS, DCGM_FI_DEV_GPU_UTIL, PROF_DRAM_ACTIVE)과 "
    "하단 교차 진단 축(trace_id·pod·GPU_I_ID 시간축 정렬)을 계층으로 구분한다.",
    lead="장애 증상은 L3에서 드러나고 원인은 L2·L1으로 내려가며, 하단 공통 키로 세 층을 교차 확인합니다",
)

# 좌측 여백 세로 진단 방향 화살표 (회전 텍스트 미사용 -> dd-overflow-check 통과)
AX = 44
d.t(AX, Y0 + 18, "증상", 12, MUTED, KR, "middle", 600)
d.t(AX, Y0 + 34, "진입", 12, MUTED, KR, "middle", 400)
d.arrow([(AX, Y0 + 48), (AX, 304 + LAYER_H - 36)], MUTED, "ar", sw=1.4)
d.t(AX, 304 + LAYER_H - 18, "HW", 11, MUTED, MONO, "middle", 600)
d.t(AX, 304 + LAYER_H - 2, "원점", 12, MUTED, KR, "middle", 400)

for tag, name, sub_l, sig_r1, sig_r2, col, is_focal, is_axis, y, h in rows:
    if is_axis:
        d.o.append(
            f'<rect x="{STACK_X}" y="{y}" width="{STACK_W}" height="{h}" rx="6" '
            f'fill="{col}14" stroke="{col}" stroke-width="1.2" stroke-dasharray="6 4"/>'
        )
        d.t(STACK_X + 28, y + 35, tag, 12, col, KR, "middle", 600)
        d.line(STACK_X + 56, y + 10, STACK_X + 56, y + h - 10, col, 0.8, "3 3")
        d.t(STACK_X + 72, y + 25, name, 13, col, _fam(name), "start", 600)
        d.t(STACK_X + 72, y + 46, sub_l, 12, INK, _fam(sub_l), "start")
        d.t(STACK_X + STACK_W - 18, y + 25, sig_r1, 11, col, MONO, "end", 600)
        d.t(STACK_X + STACK_W - 18, y + 46, sig_r2, 11, MUTED, MONO, "end")
    else:
        if is_focal:
            d.tone(STACK_X, y, STACK_W, h, col, r=6, op="18", sw=1.5)
        else:
            d.tone(STACK_X, y, STACK_W, h, col, r=6, op="12", sw=1.0)
        d.t(STACK_X + 28, y + 47, tag, 13, col, MONO, "middle", 600)
        d.line(STACK_X + 56, y + 12, STACK_X + 56, y + h - 12, RULE, 0.8)
        d.t(STACK_X + 72, y + 34, name, 14, col if is_focal else INK, _fam(name), "start", 600)
        d.t(STACK_X + 72, y + 58, sub_l, 12, INK if is_focal else MUTED, _fam(sub_l), "start")
        d.t(STACK_X + STACK_W - 18, y + 34, sig_r1, 11, col, MONO, "end", 600)
        d.t(STACK_X + STACK_W - 18, y + 58, sig_r2, 11, MUTED, MONO, "end")

d.legend(
    LEGEND_Y,
    [
        ("L3 에이전트", OK),
        ("L2 추론 서빙(Focal)", ACC),
        ("L1 GPU HW", INFO),
        ("교차 진단 축", WARN),
    ],
)

out = ASSETS / "01-01.three-layer-ai-signals.svg"
d.save(str(out))
print(f"wrote {out.name}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 사실 출처: Spring Batch 6.0 Reference — Domain Language (BatchStatus, JobInstance, JobExecution), Advanced Metadata Usage (Stopping, Recovering, Aborting), SimpleJobRepository.java · SimpleJobOperator.java · CommandLineJobOperator.java · TaskExecutorJobLauncher.java v6.0.0
# 타입 스펙: type-state
"""JobInstance 식별 파라미터(JOB_KEY) 기준 JobExecution 상태 전이와 재시작·완료/포기 거부 경계.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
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
    _spec.loader.exec_module(_mod)
    D = _mod.D
    PAPER, PAPER2, INK, MUTED, SOFT, RULE = _mod.PAPER, _mod.PAPER2, _mod.INK, _mod.MUTED, _mod.SOFT, _mod.RULE
    ACC, OK, WARN, BAD, INFO = _mod.ACC, _mod.OK, _mod.WARN, _mod.BAD, _mod.INFO
    KR, MONO = _mod.KR, _mod.MONO


def draw_start_dot(d, cx, cy):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{INK}"/>')


def draw_end_dot(d, cx, cy, c):
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="none" stroke="{c}" stroke-width="1.6"/>')
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{c}"/>')


def state_box(d, x, y, w, h, name, sub, c, op="14", sw=1.2, sub_c=None):
    d.tone(x, y, w, h, c, r=8, op=op, sw=sw)
    d.t(x + w / 2, y + 24, name, 14, c, MONO, "middle", 700)
    d.t(x + w / 2, y + 45, sub, 13, sub_c or MUTED, KR, "middle", 400)


def main():
    W = 960
    # Layout coordinates (all multiples of 4)
    ZONE_X, ZONE_Y, ZONE_W, ZONE_H = 24, 100, 912, 428
    R1_Y, BOX_H = 160, 56
    R1_CY = R1_Y + BOX_H // 2  # 188
    R2_Y = 296
    R3_Y = 404
    BUS_Y = 504
    LEG_Y = ZONE_Y + ZONE_H + 20  # 548
    H = LEG_Y + 44  # 592 (bottom margin >= 20px below legend)

    d = D(
        W, H,
        "SPRING BATCH 6 · JOB EXECUTION STATE",
        "JobInstance 기준 JobExecution 상태 전이",
        "JobInstance 식별 파라미터 해시(JOB_KEY) 기준 STARTING, STARTED, STOPPING, STOPPED, FAILED, COMPLETED, ABANDONED 상태 전이와 재실행 거부 배지",
        lead="중단·실패는 새 JobExecution으로 재시작하고, COMPLETED·ABANDONED는 동일 JOB_KEY 재실행을 거부합니다.",
    )

    # Outer JobInstance zone
    d.zone(ZONE_X, ZONE_Y, ZONE_W, ZONE_H, "JobInstance (JOB_KEY = identifying JobParameters)")

    # Start dot and trigger label
    SX = 52
    draw_start_dot(d, SX, R1_CY)
    d.t(40, R1_Y - 18, "시작: start()", 13, INFO, KR, "start", 600)

    # Row 1: STARTING -> STARTED -> COMPLETED -> End
    B1_X, B1_W = 100, 132   # 100..232, center 166
    B2_X, B2_W = 324, 152   # 324..476, center 400
    B3_X, B3_W = 640, 168   # 640..808, center 724
    EX = 896

    d.arrow([(SX + 8, R1_CY), (B1_X - 4, R1_CY)], INFO, "info", 1.5)
    state_box(d, B1_X, R1_Y, B1_W, BOX_H, "STARTING", "실행 행 생성", INFO)

    d.arrow([(B1_X + B1_W, R1_CY), (B2_X - 4, R1_CY)], INFO, "info", 1.5)
    d.t((B1_X + B1_W + B2_X) / 2, R1_CY - 12, "1 실행 진입", 13, INFO, KR, "middle", 600)

    state_box(d, B2_X, R1_Y, B2_W, BOX_H, "STARTED", "스텝·청크 실행 중", INFO)

    d.arrow([(B2_X + B2_W, R1_CY), (B3_X - 4, R1_CY)], OK, "ok", 1.5)
    d.t((B2_X + B2_W + B3_X) / 2, R1_CY - 12, "2 정상 완료", 13, OK, KR, "middle", 600)

    state_box(d, B3_X, R1_Y, B3_W, BOX_H, "COMPLETED", "JOB_KEY 완료 잠금", OK)

    d.arrow([(B3_X + B3_W, R1_CY), (EX - 12, R1_CY)], OK, "ok", 1.5)
    draw_end_dot(d, EX, R1_CY, OK)

    # Row 2: STOPPING (focal ACC), FAILED (BAD), Rejection badge (BAD dashed pill)
    S1_X, S1_W = 176, 184   # 176..360, center 268
    F1_X, F1_W = 404, 164   # 404..568, center 486
    RJ_X, RJ_W = 620, 308   # 620..928, center 774

    # STARTED -> STOPPING (orthogonal dogleg)
    d.arrow([(368, R1_Y + BOX_H), (368, 252), (268, 252), (268, R2_Y - 4)], ACC, "acc", 1.6)
    d.t(256, 244, "3a JobOperator.stop()", 13, ACC, MONO, "middle", 600)

    # Focal state: STOPPING
    state_box(d, S1_X, R2_Y, S1_W, BOX_H, "STOPPING", "중단 요청 · 승격 주의", ACC, op="20", sw=1.8, sub_c=INK)

    # STARTED -> FAILED (3b exception failure, separated from recover())
    d.arrow([(436, R1_Y + BOX_H), (436, 252), (484, 252), (484, R2_Y - 4)], BAD, "bad", 1.5)
    d.t(476, 276, "3b 예외 실패", 13, BAD, KR, "end", 600)

    # Separate dashed recovery annotation -> FAILED (STARTING/STARTED/STOPPING stuck)
    d.arrow([(544, 260), (544, R2_Y - 4)], MUTED, "ar", 1.3, dash="4 3")
    d.t(504, 234, "고착: JobOperator.recover()", 12.5, MUTED, MONO, "start", 600)
    d.t(504, 252, "STARTING·STARTED·STOPPING", 11.5, MUTED, MONO, "start", 400)

    state_box(d, F1_X, R2_Y, F1_W, BOX_H, "FAILED", "실패 종료", BAD)

    # Rejection badge (distinct dashed pill, NOT a state box)
    RJ_AX = 740
    d.arrow([(RJ_AX, R1_Y + BOX_H), (RJ_AX, R2_Y - 4)], BAD, "bad", 1.4, dash="4 3")
    d.t(RJ_AX + 12, 260, "동일 파라미터 재실행", 13, BAD, KR, "start", 600)

    d.o.append(
        f'<rect x="{RJ_X}" y="{R2_Y}" width="{RJ_W}" height="{BOX_H}" rx="20" '
        f'fill="{BAD}10" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 3"/>'
    )
    d.t(RJ_X + RJ_W / 2, R2_Y + 23, "JobInstanceAlreadyCompleteException", 12.5, BAD, MONO, "middle", 600)
    d.t(RJ_X + RJ_W / 2, R2_Y + 44, "완료 · 포기 인스턴스 재실행 거부", 13, MUTED, KR, "middle", 400)

    # Row 3: STOPPED (WARN) & ABANDONED (MUTED terminal)
    state_box(d, S1_X, R3_Y, S1_W, BOX_H, "STOPPED", "체크포인트 보존", WARN)

    # STOPPING -> STOPPED
    d.arrow([(268, R2_Y + BOX_H), (268, R3_Y - 4)], WARN, "warn", 1.5)
    d.t(280, 382, "청크 커밋 · 정지", 13, WARN, KR, "start", 600)

    # ABANDONED terminal state (shifted right so abandon() labels have 192px clear gap)
    AB_X, AB_W = 696, 152   # 696..848, center 772
    d.box(AB_X, R3_Y, AB_W, BOX_H, PAPER2, MUTED, 1.2, r=8)
    d.t(AB_X + AB_W / 2, R3_Y + 24, "ABANDONED", 14, MUTED, MONO, "middle", 700)
    d.t(AB_X + AB_W / 2, R3_Y + 45, "재시작 영구 제외", 13, MUTED, KR, "middle", 400)

    # ABANDONED -> Rejection badge (re-run blocked)
    d.arrow([(RJ_AX, R3_Y), (RJ_AX, R2_Y + BOX_H + 4)], BAD, "bad", 1.4, dash="4 3")
    d.t(RJ_AX + 12, 382, "재실행", 13, BAD, KR, "start", 600)

    # FAILED (+ STOPPING/STOPPED note) -> ABANDONED via JobOperator.abandon()
    d.arrow([(500, R2_Y + BOX_H), (500, R3_Y + BOX_H // 2), (AB_X - 4, R3_Y + BOX_H // 2)], MUTED, "ar", 1.3, dash="4 3")
    d.t(512, 404, "JobOperator.abandon()", 12.5, MUTED, MONO, "start", 600)
    d.t(512, 422, "STOPPING·STOPPED·FAILED", 11.5, MUTED, MONO, "start", 400)
    d.t(512, 454, "CLI: STOPPED 전용", 12.5, MUTED, KR, "start", 400)

    d.arrow([(AB_X + AB_W, R3_Y + BOX_H // 2), (EX - 12, R3_Y + BOX_H // 2)], MUTED, "ar", 1.3)
    draw_end_dot(d, EX, R3_Y + BOX_H // 2, MUTED)

    # Restart return bus: STOPPED & FAILED -> STARTING (new JobExecution)
    RET_X = 128
    d.path(f"M 444 {R2_Y + BOX_H} L 444 {BUS_Y} L {RET_X} {BUS_Y}", WARN, 1.5)
    d.path(f"M 268 {R3_Y + BOX_H} L 268 {BUS_Y}", WARN, 1.5)
    d.arrow([(RET_X, BUS_Y), (RET_X, R1_Y + BOX_H + 4)], WARN, "warn", 1.5)
    d.t(364, BUS_Y - 12, "4 새 JobExecution 재시작", 13, WARN, KR, "middle", 600)

    # Legend (includes ABANDONED muted)
    d.legend(LEG_Y, [
        ("실행 중", INFO),
        ("중단 요청 (초점)", ACC),
        ("중단 · 재시작", WARN),
        ("실패 · 거부", BAD),
        ("완료 잠금", OK),
        ("포기 · 종결", MUTED),
    ])

    out = ASSETS / "01-01.batch-execution-state.svg"
    d.save(str(out))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

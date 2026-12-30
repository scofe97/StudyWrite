#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""소프트 삭제 유예 구간(활성 행 유일성)과 만료 데이터 물리 회수 3경로 분기 흐름도.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))

try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ImportError:
    _dd_src = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _dd_src)
    _dd = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_dd)
    D = _dd.D
    PAPER2, INK, MUTED, RULE = _dd.PAPER2, _dd.INK, _dd.MUTED, _dd.RULE
    ACC, OK, WARN, INFO, KR, MONO = _dd.ACC, _dd.OK, _dd.WARN, _dd.INFO, _dd.KR, _dd.MONO

W, H = 900, 792
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "OPERATIONS · DATA LIFECYCLE",
    "소프트 삭제 유예와 만료 데이터 물리 회수 흐름",
    "삭제 요청이 들어온 행이 소프트 삭제 유예 구간에서 PostgreSQL 부분 유니크나 MySQL 가상 생성 컬럼으로 재등록 충돌을 피하고, 만료 시 Archive 분리·키셋 분할 Purge·파티션 DETACH·DROP 세 경로로 나뉘어 서로 다른 공간 회수 결과에 도달하는 흐름도",
    lead="유예 구간에서는 활성 행 유일성만 강제하고, 만료 뒤에는 경로마다 다른 OS 공간 회수 결과로 끝납니다",
)

# ── 좌표 상수 (모두 4의 배수, 대칭 배치) ──
CX = 450
START_Y, START_H, START_W = 100, 40, 256        # 100..140
STEP1_Y, STEP1_H, STEP1_W = 180, 68, 404        # 180..248 (x: 248..652)

D1_CY, D1_HW, D1_HH = 320, 148, 36              # y: 284..356, x: 302..598
RE_X, RE_Y, RE_W, RE_H = 668, 288, 204, 64      # 오른쪽 재등록 박스 (cx=770)
M1_Y = 396                                      # 구 삭제 행 만료 복귀 합류점

D2_CY, D2_HW, D2_HH = 468, 156, 36              # y: 432..504, x: 294..606

# 하단 3경로 (균등 간격 stride=306)
P_Y, P_H = 564, 68                              # 564..632
L_CX, L_W = 144, 232                            # x: 28..260
M_CX, M_W = 450, 248                            # x: 326..574
R_CX, R_W = 756, 232                            # x: 640..872

# 경로별 개별 종료 결과 (합류 없음: OS 공간 즉시 회수 여부 분리)
END_Y, END_H = 676, 44                          # 676..720
LEG_Y = 744                                     # 792 - (744+24) = 24px 여유


def diamond(cx, cy, hw, hh, color):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{color}14" stroke="{color}" stroke-width="1.2"/>'
    )


# ── 1. 연결선 먼저 그리기 (z-order: arrows -> nodes) ──
# Start -> Step 1
d.arrow([(CX, START_Y + START_H), (CX, STEP1_Y - 2)], MUTED, "ar", sw=1.4)
d.t(CX - 16, START_Y + START_H + 24, "1", 12, MUTED, MONO, "end", 600)

# Step 1 -> D1
d.arrow([(CX, STEP1_Y + STEP1_H), (CX, D1_CY - D1_HH - 2)], ACC, "acc", sw=1.4)
d.t(CX - 16, STEP1_Y + STEP1_H + 24, "2", 12, ACC, MONO, "end", 600)

# D1 -> Right Re-register (2a)
d.arrow([(CX + D1_HW, D1_CY), (RE_X - 2, D1_CY)], MUTED, "ar", sw=1.4)
d.t((CX + D1_HW + RE_X) // 2, D1_CY - 12, "2a 예", 12, INK, KR, "middle", 600)

# D1 -> Merge dot M1 (2b) -> D2
d.line(CX, D1_CY + D1_HH, CX, M1_Y - 4, MUTED, 1.4)
d.t(CX - 16, D1_CY + D1_HH + 26, "2b 유예 만료", 12, MUTED, KR, "end")

# Re-register box -> dashed return of existing deleted row to M1
d.arrow(
    [(RE_X + RE_W // 2, RE_Y + RE_H), (RE_X + RE_W // 2, M1_Y), (CX + 6, M1_Y)],
    MUTED,
    "ar",
    sw=1.2,
    dash="4 4",
)
d.t(614, M1_Y - 12, "구 삭제 행 만료 시", 12, MUTED, KR, "middle")

d.arrow([(CX, M1_Y + 4), (CX, D2_CY - D2_HH - 2)], MUTED, "ar", sw=1.4)

# D2 -> Left (Archive), Center (Purge), Right (Partition DROP)
d.arrow([(CX - D2_HW, D2_CY), (L_CX, D2_CY), (L_CX, P_Y - 2)], INFO, "info", sw=1.4)
d.t((CX - D2_HW + L_CX) // 2, D2_CY - 12, "보존 의무", 12, INFO, KR, "middle", 600)

d.arrow([(CX, D2_CY + D2_HH), (CX, P_Y - 2)], WARN, "warn", sw=1.4)
d.t(CX - 16, D2_CY + D2_HH + 34, "비파티션·불규칙", 12, WARN, KR, "end", 600)

d.arrow([(CX + D2_HW, D2_CY), (R_CX, D2_CY), (R_CX, P_Y - 2)], OK, "ok", sw=1.4)
d.t((CX + D2_HW + R_CX) // 2, D2_CY - 12, "시계열·파티션", 12, OK, KR, "middle", 600)

# 3경로 -> 각자 결과 Oval 로 분리 직행 (거짓 합류 제거)
d.arrow([(L_CX, P_Y + P_H), (L_CX, END_Y - 2)], INFO, "info", sw=1.4)
d.arrow([(M_CX, P_Y + P_H), (M_CX, END_Y - 2)], WARN, "warn", sw=1.4)
d.arrow([(R_CX, P_Y + P_H), (R_CX, END_Y - 2)], OK, "ok", sw=1.4)

# ── 2. 노드 그리기 ──
# Start Oval (중립색: 상태색 INFO 와 역할 분리)
d.box(CX - START_W // 2, START_Y, START_W, START_H, PAPER2, RULE, 1.2, r=20)
d.t(CX, START_Y + 25, "시작: 삭제·탈퇴 요청", 13, INK, KR, "middle", 600)

# Step 1: Soft Delete 유예 구간 (Focal 1곳: ACC)
d.tone(CX - STEP1_W // 2, STEP1_Y, STEP1_W, STEP1_H, ACC, r=6, op="14", sw=1.4)
d.t(CX, STEP1_Y + 26, "소프트 삭제 유예 · 활성 유일성 유지", 13, ACC, KR, "middle", 600)
d.t(CX, STEP1_Y + 50, "PG 부분 유니크 · MySQL VIRTUAL UNIQUE", 12, INK, KR)

# Diamond 1: 동일 키 재등록?
diamond(CX, D1_CY, D1_HW, D1_HH, WARN)
d.t(CX, D1_CY + 5, "동일 키 재등록?", 13, WARN, KR, "middle", 600)

# Right Action: 재등록 허용 (중립색: INFO 는 보관·이관 전용)
d.box(RE_X, RE_Y, RE_W, RE_H, PAPER2, RULE, 1.2, r=6)
d.t(RE_X + RE_W // 2, RE_Y + 26, "신규 활성 행 INSERT", 13, INK, KR, "middle", 600)
d.t(RE_X + RE_W // 2, RE_Y + 48, "구 삭제 행은 유예 유지", 12, MUTED, KR)

# Merge Dot M1 (구 삭제 행 만료 복귀 지점)
d.o.append(f'<circle cx="{CX}" cy="{M1_Y}" r="4" fill="{INK}"/>')

# Diamond 2: 보존·테이블 조건?
diamond(CX, D2_CY, D2_HW, D2_HH, WARN)
d.t(CX, D2_CY + 5, "보존·테이블 조건?", 13, WARN, KR, "middle", 600)

# Bottom 3 Path Boxes
d.tone(L_CX - L_W // 2, P_Y, L_W, P_H, INFO, r=6, op="14", sw=1.2)
d.t(L_CX, P_Y + 26, "3a Archive 테이블 분리", 13, INFO, KR, "middle", 600)
d.t(L_CX, P_Y + 49, "이관 후 원본 DELETE", 12, MUTED, KR)

d.tone(M_CX - M_W // 2, P_Y, M_W, P_H, WARN, r=6, op="14", sw=1.2)
d.t(M_CX, P_Y + 26, "3b 키셋 소량 분할 Purge", 13, WARN, KR, "middle", 600)
d.t(M_CX, P_Y + 49, "PK LIMIT · WAL·락 제어", 12, MUTED, KR)

d.tone(R_CX - R_W // 2, P_Y, R_W, P_H, OK, r=6, op="14", sw=1.2)
d.t(R_CX, P_Y + 26, "3c 파티션 DETACH·DROP", 13, OK, KR, "middle", 600)
d.t(R_CX, P_Y + 49, "VACUUM 불필요 · 언링크", 12, MUTED, KR)

# 3 Separate End Ovals
d.tone(L_CX - L_W // 2, END_Y, L_W, END_H, INFO, r=22, op="14", sw=1.2)
d.t(L_CX, END_Y + 27, "4a 보관 · 원본 크기 유지", 12, INK, KR, "middle", 600)

d.tone(M_CX - M_W // 2, END_Y, M_W, END_H, WARN, r=22, op="14", sw=1.2)
d.t(M_CX, END_Y + 27, "4b 내부 재사용 · 크기 유지", 12, INK, KR, "middle", 600)

d.tone(R_CX - R_W // 2, END_Y, R_W, END_H, OK, r=22, op="14", sw=1.2)
d.t(R_CX, END_Y + 27, "4c OS 공간 즉시 회수", 12, INK, KR, "middle", 600)

# ── 3. 범례 ──
d.legend(
    LEG_Y,
    [
        ("보관·이관", INFO),
        ("유예·유일성 (Focal)", ACC),
        ("분기·크기 유지", WARN),
        ("OS 즉시 회수", OK),
    ],
)

out = d.save("03-02.soft-delete-lifecycle.svg")
print("wrote", out)

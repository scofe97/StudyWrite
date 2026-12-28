#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state
# 04-03 §3 Gitaly 저장소 이동 API 3종(프로젝트·그룹 위키·스니펫) 예약 뒤 상태 전이와 read-only 잠금·복구 경계 (Lifecycle phase map)
"""04-03 Gitaly 저장소 이동 API 상태 전이 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-03.gitaly-storage-move.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 960
LEG_Y = 508
H = LEG_Y + 48  # 556 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0


def draw_state(d, x, y, w, h, name, sub1, sub2, color, focal=False):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 8, "1C", 1.6)
    else:
        d.tone(x, y, w, h, color, 8, "12", 1.2)
    cx = x + w // 2
    t_col = ACC if focal else color
    d.t(cx, y + 23, name, 12.5, t_col, MONO, "middle", 700)
    d.t(cx, y + 46, sub1, 13, INK, KR, "middle", 600 if focal else 500)
    d.t(cx, y + 66, sub2, 13, MUTED, KR, "middle", 400)


d = D(
    W,
    H,
    "GITLAB · GITALY REPOSITORY STORAGE MOVE STATE MACHINE",
    "Gitaly 저장소 이동 API 상태 전이와 잠금·복구 경계",
    "project·group·snippet 3종 repository_storage_moves POST API로 예약된 이동 잡이 initial, scheduled(임시 read-only 시작·Sidekiq 대기), started(복사·체크섬 검증·잠금 유지), replicated(새 샤드 전환·잠금 해제·구 원본 삭제 중), finished(이동·삭제 완료) 순으로 전이하며, 복사·체크섬 실패 시 failed(원본 유지·잠금 해제·새 레코드 initial로 POST 재예약), 구 원본 삭제 실패 시 cleanup failed(전환 완료·수동 정리)로 갈라지는 생명주기 상태도",
    lead="예약(scheduled) 즉시 read-only로 잠기고 replicated에서 풀리며 실패 시 새 레코드(initial)로 재예약합니다",
)

# ── 1. 상단 진입 트리거 구획 (3종 POST API, 내부 제목으로 테두리 겹침 제거) ──
d.o.append(f'<rect x="16" y="92" width="928" height="72" rx="8" fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
d.t(28, 112, "시작: POST 3종 저장소 이동 API", 13, INFO, KR, "start", 600)

API_ITEMS = [
    (36, 280, "project_repository_storage_moves", "프로젝트 코드·위키·디자인"),
    (340, 280, "group_repository_storage_moves", "그룹 위키 (Premium·Ultimate)"),
    (644, 280, "snippet_repository_storage_moves", "스니펫 저장소"),
]
for ax, aw, endpoint, desc in API_ITEMS:
    d.box(ax, 120, aw, 36, PAPER2, RULE, 0.9, 6)
    d.t(ax + aw // 2, 135, endpoint, 11, INFO, MONO, "middle", 600)
    d.t(ax + aw // 2, 151, desc, 13, MUTED, KR, "middle", 400)

# ── 2. 주 전이 레일 좌표 (5개 상태, x=60..900) ──
ST_Y = 244
ST_H = 76
ST_W = 136
ST_GAP = 40
ST_XS = [60 + i * (ST_W + ST_GAP) for i in range(5)]  # 60, 236, 412, 588, 764 -> right=900
ST_MID = ST_Y + ST_H // 2  # 282
ST_CXS = [x + ST_W // 2 for x in ST_XS]  # 128, 304, 480, 656, 832

# 주 전이 구간 배경 띠
d.o.append(f'<rect x="16" y="192" width="928" height="144" rx="6" fill="{INK}" fill-opacity="0.02"/>')
d.t(28, 212, "주 전이 경로", 13, MUTED, KR, "start", 600)

# 임시 read-only 잠금 구간 표시 막대 (scheduled ~ started 상단, y=224)
RO_X1, RO_X2, RO_Y = ST_XS[1], ST_XS[2] + ST_W, 224  # 236..548
d.line(RO_X1, RO_Y, RO_X2, RO_Y, ACC, 1.5, dash="4 3")
d.line(RO_X1, RO_Y, RO_X1, RO_Y + 8, ACC, 1.5)
d.line(RO_X2, RO_Y, RO_X2, RO_Y + 8, ACC, 1.5)
d.t((RO_X1 + RO_X2) // 2, RO_Y - 8, "임시 read-only 잠금 구간 (scheduled ~ started)", 13, ACC, KR, "middle", 600)

# 하단 예외·복구 구간 띠
d.o.append(f'<rect x="16" y="368" width="928" height="120" rx="6" fill="{INK}" fill-opacity="0.02"/>')
d.t(28, 388, "실패 · 복구 분기", 13, MUTED, KR, "start", 600)

# 하단 오류 상태 좌표
FAIL_W, FAIL_H = 160, 76
FAIL_X, FAIL_Y = ST_CXS[2] - FAIL_W // 2, 396  # 400..560
CLEAN_W, CLEAN_H = 168, 76
CLEAN_X, CLEAN_Y = ST_CXS[3] - CLEAN_W // 2, 396  # 572..740

# ── 3. 화살표 및 시작·종료 의사 상태 (노드보다 먼저 그려 z-order 유지) ──
# 상단 3종 API 구획 -> initial 진입 화살표 (라벨 y=184 는 상자 y=164 와 192 사이 여백 중앙)
d.arrow([(ST_CXS[0], 164), (ST_CXS[0], ST_Y - 2)], INFO, "info", 1.5)
d.t(ST_CXS[0] + 12, 184, "3종 POST 예약", 13, INFO, KR, "start", 600)

# Start filled ink dot (r=6) -> initial
d.o.append(f'<circle cx="32" cy="{ST_MID}" r="6" fill="{INK}"/>')
d.arrow([(38, ST_MID), (ST_XS[0] - 2, ST_MID)], INFO, "info", 1.4)

# Primary transitions (직선 가로 화살표 + 상단 라벨 13px)
TRANS = [
    (0, 1, "예약", INFO, "info"),
    (1, 2, "실행", ACC, "acc"),
    (2, 3, "통과", OK, "ok"),
    (3, 4, "정리", OK, "ok"),
]
for i1, i2, lab, col, mk in TRANS:
    x1 = ST_XS[i1] + ST_W
    x2 = ST_XS[i2] - 2
    d.arrow([(x1, ST_MID), (x2, ST_MID)], col, mk, 1.5)
    d.t((x1 + x2) // 2, ST_MID - 12, lab, 13, col, KR, "middle", 600)

# finished -> Ringed end dot (outer r=8, inner r=4.5)
END_CX = 932
d.arrow([(ST_XS[4] + ST_W, ST_MID), (END_CX - 10, ST_MID)], OK, "ok", 1.5)
d.o.append(f'<circle cx="{END_CX}" cy="{ST_MID}" r="8" fill="{PAPER}" stroke="{OK}" stroke-width="1.5"/>')
d.o.append(f'<circle cx="{END_CX}" cy="{ST_MID}" r="4.5" fill="{OK}"/>')

# started -> failed (복사·체크섬 실패)
d.arrow([(ST_CXS[2], ST_Y + ST_H), (ST_CXS[2], FAIL_Y - 2)], BAD, "bad", 1.5)
d.t(ST_CXS[2] - 12, 356, "복사·체크섬 실패", 13, BAD, KR, "end", 600)

# failed -> initial (POST 재예약으로 새 레코드 생성, 점선 복구 루프 — 좌측 구획 제목과 겹치지 않게 x=164 로 상승)
FAIL_MID = FAIL_Y + FAIL_H // 2  # 434
RETRY_X = 164  # initial 박스(60..196) 우측 진입, "실패 · 복구 분기"(28..140)와 24px 이상 이격
d.arrow([(FAIL_X, FAIL_MID), (RETRY_X, FAIL_MID), (RETRY_X, ST_Y + ST_H + 2)], BAD, "bad", 1.4, dash="4 3")
d.t(RETRY_X + 12, 356, "POST 재예약 (새 레코드)", 13, BAD, KR, "start", 600)

# replicated -> cleanup failed (구 원본 삭제 실패)
d.arrow([(ST_CXS[3], ST_Y + ST_H), (ST_CXS[3], CLEAN_Y - 2)], WARN, "warn", 1.5)
d.t(ST_CXS[3] + 12, 356, "구 원본 삭제 실패", 13, WARN, KR, "start", 600)

# ── 4. 상태 노드 배치 ──
draw_state(d, ST_XS[0], ST_Y, ST_W, ST_H, "initial", "레코드 생성", "큐 등록 전", INFO)
draw_state(d, ST_XS[1], ST_Y, ST_W, ST_H, "scheduled", "read-only 시작", "Sidekiq 대기", INFO)
draw_state(d, ST_XS[2], ST_Y, ST_W, ST_H, "started", "복사 · 체크섬", "read-only 유지", ACC, focal=True)
draw_state(d, ST_XS[3], ST_Y, ST_W, ST_H, "replicated", "잠금 해제 · 전환", "구 원본 삭제 중", OK)
draw_state(d, ST_XS[4], ST_Y, ST_W, ST_H, "finished", "이동 · 삭제 완료", "최종 완료", OK)

# 하단 오류·예외 상태 2종
draw_state(d, FAIL_X, FAIL_Y, FAIL_W, FAIL_H, "failed", "구 원본 유지", "잠금 해제 · 재예약", BAD)
draw_state(d, CLEAN_X, CLEAN_Y, CLEAN_W, CLEAN_H, "cleanup failed", "새 샤드 전환 완료", "구 원본 수동 정리", WARN)

# ── 5. 범례 (dd.py 고정 11px 유지, 폭 여유 확보) ──
d.legend(
    LEG_Y,
    [
        ("예약·대기", INFO),
        ("잠금(핵심)", ACC),
        ("전환·완료", OK),
        ("실패·재예약", BAD),
        ("정리 실패", WARN),
    ],
)

out_path = ASSETS / "04-03.gitaly-storage-move.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

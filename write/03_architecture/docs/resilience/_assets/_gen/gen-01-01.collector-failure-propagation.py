#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-data-flow
"""수집기 실패 전파 단절과 수집 메타데이터 분리 경로 비교 도식.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _home = pathlib.Path(str(pathlib.Path.home()).split("/.agy-homes/")[0])
    _prim = _home / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 480
assert W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "DATA FLOW · COLLECTOR FAILURE PROPAGATION",
    "수집기 실패 전파 단절과 메타데이터 분리 경로",
    "원본 클러스터에 저장소 풀 11개가 있으나 첫 주기 수집이 실패할 때, 기존 경로 A는 수집 DB 0행과 API 200 빈 배열로 실패가 끊겨 화면이 0건으로 오판하고, 개선 경로 B는 실패 이력을 FAILED와 lastSyncedAt null 메타데이터로 전달해 화면을 Unknown으로 분리한다.",
    lead="수집기 장애가 DB 0행으로 바뀌면 화면이 0건으로 오판하므로, 수집 메타데이터를 함께 전달해 Unknown으로 분리합니다",
)

# 시작 요청 트리거
d.t(16, 104, "시작: 신규 클러스터 등록 · 첫 주기 수집", 12, INFO, KR, "start", 600)

# 결정론적 열 좌표 (4px 격자)
COLS = [
    ("01", "원본 클러스터", 136, 140, False),
    ("02", "수집기", 312, 144, False),
    ("03", "수집 DB · API", 492, 184, True),
    ("04", "대시보드 화면", 712, 176, False),
]

# 상단 단계 헤더 (03 focal)
for num, label, x, w, is_focal in COLS:
    cx = x + w // 2
    bg = f"{ACC}24" if is_focal else f"{INK}14"
    st = ACC if is_focal else RULE
    tc = ACC if is_focal else INK
    d.o.append(f'<rect x="{cx - 18}" y="116" width="36" height="18" rx="9" fill="{bg}" stroke="{st}" stroke-width="0.9"/>')
    d.t(cx, 129, num, 11, tc, MONO, "middle", 600)
    d.t(cx, 150, label, 12, ACC if is_focal else MUTED, KR, "middle", 600)

# 레인 배경 띠 (Lane A 기존 · Lane B 개선)
d.o.append(f'<rect x="12" y="164" width="888" height="112" rx="6" fill="{INK}05" stroke="{RULE}" stroke-width="0.8"/>')
d.o.append(f'<rect x="12" y="292" width="888" height="116" rx="6" fill="{OK}08" stroke="{RULE}" stroke-width="0.8"/>')

# 레인 좌측 구분선
d.line(124, 164, 124, 276, RULE, 0.8)
d.line(124, 292, 124, 408, RULE, 0.8)

# ── Lane A: 기존 경로 (실패 전파 단절) ──
d.t(68, 212, "A. 기존 경로", 13, WARN, KR, "middle", 600)
d.t(68, 234, "전파 단절", 12, MUTED, KR)

ay, ah, amid = 178, 84, 220

# A0 원본
d.tone(136, ay, 140, ah, INFO, r=6, op="12", sw=1.0)
d.t(206, ay + 32, "cluster-a", 13, INK, MONO, "middle", 600)
d.t(206, ay + 56, "저장소 풀 11개", 12, INFO, KR)

# A1 화살표 (수집 실패)
d.arrow([(276, amid), (312, amid)], BAD, "bad", sw=1.5, dash="4 3")
d.t(294, amid - 10, "A1", 11, BAD, MONO, "middle", 600)

# A1 수집기
d.tone(312, ay, 144, ah, BAD, r=6, op="14", sw=1.1)
d.t(384, ay + 32, "수집기 실패", 13, BAD, KR, "middle", 600)
d.t(384, ay + 56, "첫 동기화 중단", 12, MUTED, KR)

# A2 화살표
d.arrow([(456, amid), (492, amid)], WARN, "warn", sw=1.5, dash="4 3")
d.t(474, amid - 10, "A2", 11, WARN, MONO, "middle", 600)

# A2 수집 DB · API
d.tone(492, ay, 184, ah, WARN, r=6, op="12", sw=1.0)
d.t(584, ay + 32, "DB 0행 조회", 13, WARN, KR, "middle", 600)
d.t(584, ay + 56, "200 · items: []", 11, INK, MONO)

# A3 화살표
d.arrow([(676, amid), (712, amid)], WARN, "warn", sw=1.5)
d.t(694, amid - 10, "A3", 11, WARN, MONO, "middle", 600)

# A3 화면
d.tone(712, ay, 176, ah, WARN, r=6, op="14", sw=1.1)
d.t(800, ay + 32, "0건 정상 착시", 13, WARN, KR, "middle", 600)
d.t(800, ay + 56, "경고 누락 · 오판", 12, MUTED, KR)

# ── Lane B: 개선 경로 (수집 메타데이터 전달) ──
d.t(68, 344, "B. 개선 경로", 13, OK, KR, "middle", 600)
d.t(68, 366, "메타데이터 분리", 12, MUTED, KR)

by, bh, bmid = 304, 92, 350

# B0 원본
d.tone(136, by, 140, bh, INFO, r=6, op="12", sw=1.0)
d.t(206, by + 36, "cluster-a", 13, INK, MONO, "middle", 600)
d.t(206, by + 60, "저장소 풀 11개", 12, INFO, KR)

# B1 화살표
d.arrow([(276, bmid), (312, bmid)], BAD, "bad", sw=1.5, dash="4 3")
d.t(294, bmid - 10, "B1", 11, BAD, MONO, "middle", 600)

# B1 수집기
d.tone(312, by, 144, bh, BAD, r=6, op="14", sw=1.1)
d.t(384, by + 36, "첫 실패 이력 기록", 13, BAD, KR, "middle", 600)
d.t(384, by + 60, "FAILED · failures: 1", 11, MUTED, MONO)

# B2 화살표 (focal)
d.arrow([(456, bmid), (492, bmid)], ACC, "acc", sw=1.6)
d.t(474, bmid - 10, "B2", 11, ACC, MONO, "middle", 600)

# B2 수집 DB · API (focal 1곳: ACC)
d.tone(492, by, 184, bh, ACC, r=6, op="14", sw=1.4)
d.t(584, by + 28, "메타데이터 응답", 13, ACC, KR, "middle", 600)
d.t(584, by + 50, "collectionState: FAILED", 11, INK, MONO)
d.t(584, by + 72, "lastSyncedAt: null", 11, MUTED, MONO)

# B3 화살표 (개선 경로 전달: OK)
d.arrow([(676, bmid), (712, bmid)], OK, "ok", sw=1.5)
d.t(694, bmid - 10, "B3", 11, OK, MONO, "middle", 600)

# B3 화면 (Unknown 색 통일: BAD)
d.tone(712, by, 176, bh, BAD, r=6, op="14", sw=1.2)
d.t(800, by + 28, "Unknown 전환", 13, BAD, KR, "middle", 600)
d.t(800, by + 50, "수집 실패 배너", 12, INK, KR)
d.t(800, by + 72, "0건 확정 차단", 12, MUTED, KR)

LEG_Y = 432
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("원본 자원", INFO),
        ("실패·Unknown", BAD),
        ("전파 단절·오판", WARN),
        ("메타 계약", ACC),
        ("개선 경로", OK),
    ],
)

out = d.save("01-01.collector-failure-propagation.svg")
print("wrote", out)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
# 04-03 §4 GitLab 이관 범위·규모·Geo 라이선스·HTTPS 연결·메타데이터 조건에 따른 이관 방식 선택 결정 트리
"""04-03 GitLab 이관 방식 선택 결정 트리 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-03.migration-strategy-flowchart.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

W = 960
LEG_Y = 592
H = LEG_Y + 48  # 640 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0


def draw_oval(d, cx, cy, w, h, label, color):
    x, y = cx - w // 2, cy - h // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{PAPER2}" stroke="{color}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, label, 13, color, KR, "middle", 600)


def draw_diamond(d, cx, cy, hw, hh, line1, line2, color, l1_mono=False, l1_size=None, l1_dy=-3, l2_dy=16):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{color}" stroke-width="1.2"/>')
    s1 = l1_size if l1_size is not None else (11 if l1_mono else 13)
    d.t(cx, cy + l1_dy, line1, s1, INK, MONO if l1_mono else KR, "middle", 600)
    d.t(cx, cy + l2_dy, line2, 13, MUTED, KR, "middle", 400)


def draw_outcome(d, cx, y, w, h, title, sub1, sub2, color, focal=False, title_mono=False, sub1_mono=False, sub2_mono=False):
    x = cx - w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, w, h, color, 6, "12", 1.2)
    t_col = ACC if focal else color
    d.t(cx, y + 23, title, 12 if title_mono else 13, t_col, MONO if title_mono else KR, "middle", 700)
    d.t(cx, y + 45, sub1, 11.5 if sub1_mono else 13, INK, MONO if sub1_mono else KR, "middle", 500)
    d.t(cx, y + 65, sub2, 11.5 if sub2_mono else 13, MUTED, MONO if sub2_mono else KR, "middle", 400)


d = D(
    W,
    H,
    "GITLAB · MIGRATION STRATEGY DECISION FLOWCHART",
    "GitLab 이관 방식 선택 결정 트리",
    "인스턴스 전체 이전 여부, DB 100GB 또는 Git 400GB 초과 규모와 Geo 라이선스 보유 여부, 인스턴스 간 HTTPS 연결 여부, 폐쇄망 이슈·MR 메타 필요 여부에 따라 GitLab Geo 승격, 전체 백업·복원, Direct Transfer, 파일 Export·Import, git push --mirror 5가지 전략을 선택하는 결정 흐름도",
    lead="전체 이전(시크릿·계정 보존)과 부분 이관을 먼저 가른 뒤 규모·네트워크·메타 요구에 따라 방식을 선택합니다",
)

# ── 좌표 상수 (모든 좌표 4의 배수, 모든 마름모 분기가 바깥쪽 L자 직각으로 꺾임, 교차 0건) ──
START_CX, START_CY, START_W, START_H = 480, 108, 256, 36
D1_CX, D1_CY, D1_HW, D1_HH = 480, 196, 108, 36
D2_CX, D2_CY, D2_HW, D2_HH = 216, 296, 112, 44   # tips: 104, 328 (OR 조건 텍스트 여유 확보)
D3_CX, D3_CY, D3_HW, D3_HH = 720, 296, 100, 36   # tips: 620, 820

O_H = 76
O1_CX, O1_Y, O1_W = 84, 384, 144                 # x=12..156 (좌측 20px 바깥 L자)
O2_CX, O2_Y, O2_W = 352, 384, 176                # x=264..440 (우측 24px 바깥 L자)
D4_CX, D4_CY, D4_HW, D4_HH = 588, 412, 92, 36    # tips: 496, 680 (좌측 32px 바깥 L자)
O3_CX, O3_Y, O3_W = 856, 384, 168                # x=772..940 (우측 36px 바깥 L자)

O4_CX, O4_Y, O4_W = 472, 500, 172                # x=386..558 (좌측 24px 바깥 L자)
O5_CX, O5_Y, O5_W = 704, 500, 180                # x=614..794 (우측 24px 바깥 L자)

# ── 1. 직각 화살표 (노드보다 먼저 그려 z-order 유지) ──
# Start -> D1
d.arrow([(START_CX, START_CY + START_H // 2), (D1_CX, D1_CY - D1_HH - 2)], INFO, "info", 1.5)

# D1 -> D2 (예: 전체 이전)
d.arrow([(D1_CX - D1_HW, D1_CY), (D2_CX, D1_CY), (D2_CX, D2_CY - D2_HH - 2)], ACC, "acc", 1.6)
d.t(296, D1_CY - 10, "예 · 전체 이전", 13, ACC, KR, "middle", 600)

# D1 -> D3 (아니오: 부분 이관)
d.arrow([(D1_CX + D1_HW, D1_CY), (D3_CX, D1_CY), (D3_CX, D3_CY - D3_HH - 2)], OK, "ok", 1.5)
d.t(656, D1_CY - 10, "아니오 · 부분 이관", 13, OK, KR, "middle", 600)

# D2 -> O1 (예: 대규모 + Geo)
d.arrow([(D2_CX - D2_HW, D2_CY), (O1_CX, D2_CY), (O1_CX, O1_Y - 2)], INFO, "info", 1.5)
d.t(O1_CX - 10, D2_CY + 52, "예", 13, INFO, KR, "end", 600)

# D2 -> O2 (아니오: 전체 백업·복원 focal)
d.arrow([(D2_CX + D2_HW, D2_CY), (O2_CX, D2_CY), (O2_CX, O2_Y - 2)], ACC, "acc", 1.7)
d.t(O2_CX + 12, D2_CY + 52, "아니오", 13, ACC, KR, "start", 600)

# D3 -> O3 (예: HTTPS 가능)
d.arrow([(D3_CX + D3_HW, D3_CY), (O3_CX, D3_CY), (O3_CX, O3_Y - 2)], OK, "ok", 1.5)
d.t(O3_CX + 12, D3_CY + 52, "예", 13, OK, KR, "start", 600)

# D3 -> D4 (아니오: 폐쇄망)
d.arrow([(D3_CX - D3_HW, D3_CY), (D4_CX, D3_CY), (D4_CX, D4_CY - D4_HH - 2)], WARN, "warn", 1.5)
d.t(D4_CX - 12, D3_CY + 44, "아니오 · 폐쇄망", 13, WARN, KR, "end", 600)

# D4 -> O4 (예: 이슈·MR 필요)
d.arrow([(D4_CX - D4_HW, D4_CY), (O4_CX, D4_CY), (O4_CX, O4_Y - 2)], WARN, "warn", 1.5)
d.t(O4_CX - 12, D4_CY + 64, "예", 13, WARN, KR, "end", 600)

# D4 -> O5 (아니오: 코드만)
d.arrow([(D4_CX + D4_HW, D4_CY), (O5_CX, D4_CY), (O5_CX, O5_Y - 2)], WARN, "warn", 1.5)
d.t(O5_CX + 12, 482, "아니오", 13, WARN, KR, "start", 600)

# ── 2. 노드 배치 ──
draw_oval(d, START_CX, START_CY, START_W, START_H, "시작: 이관 범위·조건 판별", INFO)

draw_diamond(d, D1_CX, D1_CY, D1_HW, D1_HH, "인스턴스 전체 이전?", "시크릿·계정 보존", INFO)
draw_diamond(d, D2_CX, D2_CY, D2_HW, D2_HH, "DB>100G 또는 Git>400G?", "Geo 라이선스 보유", INFO, l1_size=12, l1_dy=0, l2_dy=19)
draw_diamond(d, D3_CX, D3_CY, D3_HW, D3_HH, "HTTPS 직접 연결?", "인스턴스 간 통신", INFO)
draw_diamond(d, D4_CX, D4_CY, D4_HW, D4_HH, "이슈·MR 필요?", "메타데이터 보존", WARN)

# 결과 전략 5종
draw_outcome(d, O1_CX, O1_Y, O1_W, O_H, "GitLab Geo 승격", "Premium·Ultimate", "보조 복제 → promote", INFO)
draw_outcome(d, O2_CX, O2_Y, O2_W, O_H, "전체 백업·복원", "동일 버전 · 키 선배치", "gitlab-backup · Helm", ACC, focal=True, sub2_mono=True)
draw_outcome(d, O3_CX, O3_Y, O3_W, O_H, "Direct Transfer", "HTTPS API 스트리밍", "16.8+ 권장 · 2마이너", OK)
draw_outcome(d, O4_CX, O4_Y, O4_W, O_H, "파일 Export·Import", ".tar.gz (NDJSON)", "2마이너 · Owner 강등", WARN, sub1_mono=True)
draw_outcome(d, O5_CX, O5_Y, O5_W, O_H, "git push --mirror", "코드·브랜치·태그만", "내부 refs 6종 제거", WARN, title_mono=True)

# ── 3. 범례 (dd.py 고정 11px 유지) ──
d.legend(
    LEG_Y,
    [
        ("판단 조건 · Geo", INFO),
        ("전체 백업(핵심)", ACC),
        ("Direct Transfer", OK),
        ("폐쇄망 · 제약", WARN),
    ],
)

out_path = ASSETS / "04-03.migration-strategy-flowchart.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

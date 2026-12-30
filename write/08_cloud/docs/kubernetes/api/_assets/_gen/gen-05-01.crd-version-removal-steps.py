#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-steps
"""CRD 구버전 안전 제거를 위한 4단계 순서와 삭제 잠금 해제 조건.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 424
LEG_Y = 372
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def draw_legend(d, y, items):
    d.line(48, y, d.w - 48, y, RULE, 0.8)
    d.t(48, y + 24, "LEGEND", 10, SOFT, MONO, "start", 600)
    x = 128
    for lab, c in items:
        d.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        d.t(x + 22, y + 23, lab, 12, MUTED, KR, "start")
        x += 48 + sum(13 if '가' <= ch <= '힣' else 8 for ch in lab)

d = D(
    W,
    H,
    "STEPS · CRD STORAGE VERSION CLEANUP",
    "CRD 구버전 안전 제거 4단계",
    "CRD 구버전은 바로 spec.versions에서 지울 수 없습니다. "
    "1단계 저장 버전 전환, 2단계 호출 0 확인 후 served: false 차단, "
    "3단계 기존 etcd 객체 전체 재기록(핵심 단계), "
    "4단계 status.storedVersions 정리 뒤 spec.versions와 Conversion Webhook 제거 순서를 지킵니다.",
    lead="3단계 기존 객체 재기록을 마치기 전에 4단계 storedVersions를 지우면 조회 시 디코딩 장애가 납니다",
)

# §2 Layout grammar (4단계 균등 레일, 4의 배수)
n = 4
stage_w = 216
start_x = (W - n * stage_w) // 2  # 48 (48..912)
rail_y = 148
rail_h = 40
med_cy = rail_y + rail_h // 2  # 168
med_r = 28

steps = [
    (
        "01",
        "저장 버전 전환",
        "신: storage: true",
        "구: served · deprecated",
        "신규 쓰기만 전환",
        False,
    ),
    (
        "02",
        "서빙 차단 검증",
        "요청 증분·Audit 0",
        "구: served: false",
        "잔여 클라이언트 검출",
        False,
    ),
    (
        "03",
        "기존 객체 재기록",
        "StorageVersionMigration",
        "또는 전 객체 재저장",
        "etcd 구버전 바이트 소거",
        True,
    ),
    (
        "04",
        "메타·스키마 제거",
        "storedVersions 패치",
        "spec.versions 삭제",
        "Webhook 구버전 제거",
        False,
    ),
]

# 1. 번호와 수직 가이드 + 연속 레일 (data-* bindings)
d.o.append('<g aria-hidden="true">')
for i, (num, title, l1, l2, guard, focal) in enumerate(steps):
    sx = start_x + i * stage_w
    if focal:
        fill = f"{ACC}1f"
    else:
        fill = f"{INK}" if i % 2 == 0 else f"{INK}"
    fill_op = "0.14" if focal else ("0.06" if i % 2 == 0 else "0.10")
    raw_fill = ACC if focal else INK
    d.o.append(
        f'<rect x="{sx}" y="{rail_y}" width="{stage_w}" height="{rail_h}" '
        f'fill="{raw_fill}" fill-opacity="{fill_op}" '
        f'data-role="rail" data-step="s{num}" data-index="{i + 1}"'
        + (' data-focal="true"' if focal else '')
        + '/>'
    )
    if focal:
        d.line(sx, rail_y, sx + stage_w, rail_y, ACC, 1.4)
        d.line(sx, rail_y + rail_h, sx + stage_w, rail_y + rail_h, ACC, 1.4)
d.o.append('</g>')

for i, (num, title, l1, l2, guard, focal) in enumerate(steps):
    cx = start_x + i * stage_w + stage_w // 2
    col = ACC if focal else MUTED
    # 수직 가이드
    d.line(cx, 114, cx, 136, ACC if focal else RULE, 1.2)
    # 원형 메달리온 (opaque paper 마스크 → 외곽선)
    d.o.append(f'<circle cx="{cx}" cy="{med_cy}" r="{med_r}" fill="{PAPER}" stroke="none"/>')
    d.o.append(
        f'<circle cx="{cx}" cy="{med_cy}" r="{med_r}" '
        f'fill="{ACC + "1f" if focal else PAPER2}" '
        f'stroke="{ACC if focal else MUTED}" stroke-width="{1.6 if focal else 1.2}" '
        f'data-role="medallion" data-step="s{num}"'
        + (' data-focal="true"' if focal else '')
        + '/>'
    )
    # 단계 번호 (원 안 + 상단)
    d.o.append(
        f'<text x="{cx}" y="108" text-anchor="middle" font-family="{MONO}" '
        f'font-size="11" font-weight="600" fill="{col}" '
        f'data-role="number" data-step="s{num}">{num}</text>'
    )
    d.t(cx, med_cy + 5, num, 14, ACC if focal else INK, MONO, "middle", 600)

    # 제목 + 상태 변경 2줄 + 가드 칩 박스
    d.t(cx, 228, title, 14, ACC if focal else INK, KR, "middle", 600)
    f1 = MONO if not any('가' <= ch <= '힣' for ch in l1) else KR
    f2 = MONO if not any('가' <= ch <= '힣' for ch in l2) else KR
    d.t(cx, 256, l1, 11 if f1 == MONO else 12, INK if focal else MUTED, f1, "middle")
    d.t(cx, 276, l2, 11 if f2 == MONO else 12, MUTED, f2, "middle")

    # 완료/잠금 해제 가드 박스 (하단 정렬)
    bx = start_x + i * stage_w + 16
    bw = stage_w - 32
    d.tone(bx, 300, bw, 36, ACC if focal else INFO, r=6, op="14" if focal else "10", sw=1.0)
    d.t(cx, 322, guard, 12, ACC if focal else INFO, KR, "middle", 600)

# 하단 안내(등간격 레일은 시간 길이가 아니라 순서)
d.t(W // 2, 356, "등간격 레일: 소요 시간이 아닌 필수 실행 순서", 12, MUTED, KR, "middle")

draw_legend(
    d,
    LEG_Y,
    [
        ("순서 단계", MUTED),
        ("핵심 재기록 단계 (미이행 시 장애)", ACC),
        ("다음 단계 해제 조건", INFO),
    ],
)

out = ASSETS / "05-01.crd-version-removal-steps.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")

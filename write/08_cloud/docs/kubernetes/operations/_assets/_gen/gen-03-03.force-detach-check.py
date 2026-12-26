#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""RWO 볼륨 강제 Detach·파드 삭제 전 데이터 무결성 확인 분기 흐름도.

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
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class D13(D):
    """공용 dd.py 를 건드리지 않고 범례 한글을 13px 로 올린 로컬 서브클래스."""

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 40 + int(text_w(lab, 13))


# 좌표 (4의 배수, W=920, H=720, 100% 직각 화살표, 교차 0건)
W = 920
H = 720
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "KUBERNETES · RWO FORCE DETACH SAFETY CHECK",
    "RWO 강제 Detach 전 데이터 무결성 확인 분기",
    "NotReady 노드에 RWO 볼륨이 묶였을 때 이전 노드의 전원 차단(shutdown·power off) 또는 펜싱 확인을 필수 전제로 두고, 미확인 시 전원 차단 후 1번으로 돌아가거나 확인 불가 시 즉시 중단하며, 확인된 경우에만 일시 장애는 out-of-service taint 로, 영구 폐기는 kubectl delete node 로 안전하게 Detach 하는 흐름을 보인다.",
    lead=None,
)
d.t(
    12,
    74,
    "전원 차단(shutdown·power off) 또는 펜싱이 확인된 경우에만 taint 나 노드 삭제로 Detach 합니다",
    13,
    MUTED,
    KR,
    "start",
)


def oval(x, y, w, h, line1, line2, c, op="14", sw=1.4):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    if line2:
        f1 = KR if has_kr(line1) else MONO
        f2 = KR if has_kr(line2) else MONO
        s1 = 13 if f1 == KR else 12
        s2 = 12 if f2 == KR else 11
        d.t(x + w / 2, y + 24, line1, s1, INK, f1, "middle", 600)
        d.t(x + w / 2, y + 44, line2, s2, c, f2, "middle", 600)
    else:
        f1 = KR if has_kr(line1) else MONO
        d.t(x + w / 2, y + h / 2 + 5, line1, 13 if f1 == KR else 12, INK, f1, "middle", 600)


def action(x, y, w, h, line1, line2, c, op="14", sw=1.3):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
        f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
    )
    f1 = KR if has_kr(line1) else MONO
    f2 = KR if has_kr(line2) else MONO
    s1 = 13 if f1 == KR else 12
    s2 = 12 if f2 == KR else 11
    d.t(x + w / 2, y + 24, line1, s1, INK, f1, "middle", 600)
    d.t(x + w / 2, y + 44, line2, s2, c, f2, "middle", 600)


def diamond(cx, cy, rx, ry, line1, line2=None, c=MUTED, fill=PAPER2, sw=1.2):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')
    if line2:
        f1 = KR if has_kr(line1) else MONO
        f2 = KR if has_kr(line2) else MONO
        d.t(cx, cy - 3, line1, 13 if f1 == KR else 12, INK, f1, "middle", 600)
        d.t(cx, cy + 16, line2, 12 if f2 == KR else 11, MUTED, f2, "middle", 400)
    else:
        f1 = KR if has_kr(line1) else MONO
        d.t(cx, cy + 5, line1, 13 if f1 == KR else 12, INK, f1, "middle", 600)


def alabel(x, y, txt, c=MUTED, anchor="middle"):
    f = KR if has_kr(txt) else MONO
    d.t(x, y, txt, 13 if f == KR else 12, c, f, anchor, 600)


CX = 276   # 주 안전 판정 축
RX = 708   # 미확인·선행 차단·중단 분기 축

# 시작 타원 (y=92..136)
SW, SH = 292, 44
SX, SY = CX - SW // 2, 92

# 1번 재진입 합류점 M0 (y=172)
M0Y = 172

# 선행 전원 차단·펜싱 액션 상자 2a (우측 열 상단, y=144..200, 중심 y=172)
FENCE_W, FENCE_H = 244, 56
FENCE_X, FENCE_Y = RX - FENCE_W // 2, M0Y - FENCE_H // 2

# 결정 다이아몬드 3개 (전원 미확인 우회 없음: D2 -> 2a -> M0 -> D1 순환)
D1Y, D1RX, D1RY = 276, 124, 36   # focal: 1 전원 차단·펜싱 확인?
D2Y, D2RX, D2RY = 276, 148, 40   # 2 전원 차단·펜싱 가능?
D3Y, D3RX, D3RY = 404, 108, 32   # 3 노드 영구 폐기?

# 중단 타원 (우측 열, y=380..440)
STOP_W, STOP_H = 264, 60
STOP_X, STOP_Y = RX - STOP_W // 2, 380

# 복구 조치 상자 4a / 4b (y=496..556)
ACT_W, ACT_H = 232, 60
A4AX, A4AY = 24, 496      # cx = 140
A4BX, A4BY = 296, 496     # cx = 412
A4ACX = A4AX + ACT_W // 2
A4BCX = A4BX + ACT_W // 2
M2Y = 580                 # 4a/4b 합류점

# 종료 타원 (y=604..656)
END_W, END_H = 360, 52
END_X, END_Y = CX - END_W // 2, 604
LEGEND_Y = 676

# 1. 화살표·연결선 (노드보다 먼저 그림 — z-order 규칙)
# 시작 -> M0 -> D1
d.line(CX, SY + SH, CX, M0Y, INFO, 1.5)
d.arrow([(CX, M0Y), (CX, D1Y - D1RY - 2)], INFO, "info", 1.5)

# D1 우 (아니오 · 미확인) -> D2 좌
d.arrow([(CX + D1RX, D1Y), (RX - D2RX - 2, D2Y)], WARN, "warn", 1.5)

# D2 상 (예 · 차단 가능) -> 2a 선행 전원 차단·펜싱
d.arrow([(RX, D2Y - D2RY), (RX, FENCE_Y + FENCE_H + 2)], WARN, "warn", 1.5)

# 2a 좌 -> M0 (1번 재확인)
d.arrow([(FENCE_X, M0Y), (CX + 6, M0Y)], WARN, "warn", 1.5)

# D2 하 (아니오 · 확인 불가) -> 중단 타원
d.arrow([(RX, D2Y + D2RY), (RX, STOP_Y - 2)], BAD, "bad", 1.5)

# D1 하 (예 · 전원 차단) -> D3
d.arrow([(CX, D1Y + D1RY), (CX, D3Y - D3RY - 2)], OK, "ok", 1.5)

# D3 좌 (아니오 · 일시 장애) -> 4a
d.arrow([(CX - D3RX, D3Y), (A4ACX, D3Y), (A4ACX, A4AY - 2)], WARN, "warn", 1.5)

# D3 우 (예 · 영구 폐기) -> 4b
d.arrow([(CX + D3RX, D3Y), (A4BCX, D3Y), (A4BCX, A4BY - 2)], OK, "ok", 1.5)

# 4a·4b -> 합류점 M2 -> 종료 타원
d.line(A4ACX, A4AY + ACT_H, A4ACX, M2Y, OK, 1.4)
d.line(A4BCX, A4BY + ACT_H, A4BCX, M2Y, OK, 1.4)
d.line(A4ACX, M2Y, A4BCX, M2Y, OK, 1.4)
d.arrow([(CX, M2Y), (CX, END_Y - 2)], OK, "ok", 1.5)

# 2. 도형
oval(SX, SY, SW, SH, "시작: NotReady 노드 RWO 정체", None, INFO, "14", 1.4)

action(FENCE_X, FENCE_Y, FENCE_W, FENCE_H, "2a 전원 차단·펜싱 실행", "완료 후 1번 재확인", WARN, "14", 1.3)

diamond(CX, D1Y, D1RX, D1RY, "1 전원 차단·펜싱 확인?", "콘솔 · IPMI", ACC, f"{ACC}18", 1.5)
diamond(RX, D2Y, D2RX, D2RY, "2 전원 차단·펜싱 가능?", "마운트 확인 대체 불가", WARN, PAPER2, 1.2)
diamond(CX, D3Y, D3RX, D3RY, "3 노드 영구 폐기?", None, INFO, PAPER2, 1.2)

oval(STOP_X, STOP_Y, STOP_W, STOP_H, "강제 삭제·Detach 중단", "확인 불가 · 이중 쓰기 방지", BAD, "16", 1.5)
action(A4AX, A4AY, ACT_W, ACT_H, "4a out-of-service taint", "nodeshutdown:NoExecute", WARN, "14", 1.3)
action(A4BX, A4BY, ACT_W, ACT_H, "4b kubectl delete node", "강제 파드 삭제보다 우선", OK, "14", 1.3)
oval(END_X, END_Y, END_W, END_H, "안전 Detach · 새 노드 마운트", "4a 는 복구 후 taint 수동 제거", OK, "16", 1.5)

# 합류 점 (merge dot r=4)
d.o.append(f'<circle cx="{CX}" cy="{M0Y}" r="4" fill="{WARN}"/>')
d.o.append(f'<circle cx="{CX}" cy="{M2Y}" r="4" fill="{OK}"/>')

# 3. 분기 라벨 (선·상자에서 충분히 이격)
alabel((CX + D1RX + RX - D2RX) // 2, D1Y - 12, "아니오 · 미확인", WARN, "middle")
alabel(RX + 12, (D2Y - D2RY + FENCE_Y + FENCE_H) // 2 + 4, "예 · 제어 가능", WARN, "start")
alabel((CX + FENCE_X) // 2, M0Y - 12, "차단 완료 → 1번", WARN, "middle")
alabel(RX + 12, (D2Y + D2RY + STOP_Y) // 2 + 4, "아니오 · 확인 불가", BAD, "start")
alabel(CX - 12, (D1Y + D1RY + D3Y - D3RY) // 2 + 4, "예 · Stopped", OK, "end")
alabel(A4ACX + 12, 476, "아니오 · 일시 장애", WARN, "start")
alabel(A4BCX + 12, 476, "예 · 영구 폐기", OK, "start")

# 4. 범례 (y=676, 하단 여유 720 - (676 + 24) = 20px >= 16px)
d.legend(
    LEGEND_Y,
    [
        ("핵심 안전 분기", ACC),
        ("점검·판정", INFO),
        ("임시 조치·확인", WARN),
        ("강제 중단", BAD),
        ("안전 복구", OK),
    ],
)

out = ASSETS / "03-03.force-detach-check.svg"
d.save(str(out))
print(f"wrote {out.name}  viewBox={W}x{H}")

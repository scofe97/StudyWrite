#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
# 04-01 §6 업그레이드 중·직후 장애 시 롤백 가능 경계와 forward-fix 분기 판단 흐름
"""04-01 DB 비가역성과 롤백·forward-fix 판단 흐름 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-01.rollback-boundary.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


W = 960
CX = 224
DW, DH = 344, 72  # 마름모 x: 52..396
RX, RW, RH = 492, 440, 56  # 결과 카드 x: 492..932 (우측 여백 28)
START_Y = 104
START_H = 44
STRIDE = 112
Q_Y = [220, 332, 444, 556]
END_Y = 632
END_H = 56
LEG_Y = 716
H = LEG_Y + 48  # 764 (하단 여유 24px >= 16px)
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def draw_diamond(d, cx, cy, label, focal=False):
    pts = f"{cx},{cy - DH // 2} {cx + DW // 2},{cy} {cx},{cy + DH // 2} {cx - DW // 2},{cy}"
    stroke = ACC if focal else RULE
    sw = 1.4 if focal else 1.0
    fill = f"{ACC}14" if focal else PAPER2
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    d.t(cx, cy + 5, label, 13, ACC if focal else INK, KR, "middle", 600)


def draw_action(d, y, title, sub, color, focal=False):
    d.o.append(f'<rect x="{RX}" y="{y - RH // 2}" width="{RW}" height="{RH}" rx="6" fill="{PAPER}"/>')
    d.tone(RX, y - RH // 2, RW, RH, color, 6, "1C" if focal else "14", 1.5 if focal else 1.1)
    d.t(RX + 16, y - 4, title, 14, color, KR if is_kr(title) else MONO, "start", 600)
    d.t(RX + 16, y + 17, sub, 13, MUTED, KR if is_kr(sub) else MONO, "start", 400)


d = D13(
    W,
    H,
    "GITLAB · UPGRADE ROLLBACK BOUNDARY",
    "업그레이드 장애 시 롤백과 forward-fix 판단 흐름",
    "업그레이드 중 또는 직후 장애가 발생했을 때 설치·기동 전 DB·PG 미변경 여부, 컷오버 이후 신규 쓰기 발생과 보존 필요 여부(쓰기 없음 또는 직후 포기 합의 시 하위 분기), "
    "서비스 정지 Cold 스냅샷(Support 범위 밖) 보유 여부, 복귀 버전·에디션 백업과 gitlab-secrets.json·gitlab-rails-secret 보유 여부에 따라 "
    "단순 재기동·스냅샷 복원·공식 downgrade 복원·forward-fix 및 Support(gitlabsos/kubesos)로 분기하는 결정 흐름도",
    lead="예는 오른쪽 조치로, 아니오는 아래 갈림길로 내려갑니다",
)

# 1. 시작 타원 (rx=20)
d.o.append(
    f'<rect x="{CX - 136}" y="{START_Y}" width="272" height="{START_H}" rx="20" '
    f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(CX, START_Y + 27, "시작: 업그레이드 장애 발생", 14, INK, KR, "middle", 600)
d.arrow([(CX, START_Y + START_H), (CX, Q_Y[0] - DH // 2 - 2)], SOFT, "soft", 1.3)

# 2. 네 갈림길 (마름모 -> 오른쪽 '예' / 아래 '아니오')
questions = [
    ("1 DB 스키마·BBM 변경 전?", False),
    ("2 신규 쓰기 발생 · 보존 필요?", True),
    ("3 Cold(정지) 스냅샷 보유?", False),
    ("4 복귀 버전·에디션 백업·키?", False),
]
outcomes = [
    ("1a 이전 패키지·이미지 재기동", "설치·기동 전 · DB·PG 미변경 시만", OK, "ok", False),
    ("2a forward-fix 패치 진행", "롤백 시 신규 유실 · 현 버전 유지·패치", ACC, "acc", True),
    ("3a 서비스 정지(Cold) 스냅샷 복원", "VM·볼륨 일괄 복구 · Support 범위 밖", WARN, "warn", False),
    ("4a downgrade · 동일 버전 복원", "복귀 버전·에디션 백업 · secrets.json / rails-secret", INFO, "info", False),
]

for i, (q_txt, is_focal) in enumerate(questions):
    y = Q_Y[i]
    title, sub, o_col, o_mk, o_focal = outcomes[i]
    # 화살표 먼저 (z-order), '예' 화살표 색을 도착 조치 박스 색과 통일
    d.arrow([(CX + DW // 2, y), (RX - 2, y)], o_col, o_mk, 1.5 if is_focal else 1.3)
    d.t(CX + DW // 2 + 48, y - 10, "예", 13, o_col, KR, "middle", 600 if is_focal else 500)

    nxt_y = Q_Y[i + 1] - DH // 2 - 2 if i < 3 else END_Y - 2
    d_col, d_mk = (BAD, "bad") if i == 3 else (SOFT, "soft")
    d.arrow([(CX, y + DH // 2), (CX, nxt_y)], d_col, d_mk, 1.4 if i == 3 else 1.3)
    no_lab = "아니오 (없음·포기 합의)" if i == 1 else "아니오"
    d.t(CX + 14, y + DH // 2 + 24, no_lab, 13, BAD if i == 3 else MUTED, KR, "start", 600 if i == 3 else 400)

    draw_diamond(d, CX, y, q_txt, focal=is_focal)
    draw_action(d, y, title, sub, o_col, focal=o_focal)

# 3. 최하단 종결 타원 (4b 롤백 불가)
d.o.append(
    f'<rect x="{CX - 184}" y="{END_Y}" width="368" height="{END_H}" rx="20" '
    f'fill="{BAD}14" stroke="{BAD}" stroke-width="1.3"/>'
)
d.t(CX, END_Y + 24, "4b 롤백 불가 · 긴급 복구", 14, BAD, KR, "middle", 600)
d.t(CX, END_Y + 44, "forward-fix · Support(gitlabsos/kubesos)", 12, MUTED, MONO, "middle")

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("안전 롤백", OK),
        ("Support 밖 스냅샷", WARN),
        ("동일 버전 복원", INFO),
        ("forward-fix 전환", ACC),
        ("롤백 불가", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "04-01.rollback-boundary.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

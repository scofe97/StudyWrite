#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 신규 PVC 생성 요청에서 API 서버의 dataSourceRef 형식·apiGroup 검증(실패 시 생성 거부)을 거쳐 volumeBindingMode(WaitForFirstConsumer 지연 대기 후 파드 배정 vs Immediate)로 분기하고, 프로비저너가 dataSourceRef.kind(VolumeSnapshot vs PersistentVolumeClaim)별 조건(readyToUse, restoreSize 하한, 동일 네임스페이스·CSI 드라이버·volumeMode, CLONE_VOLUME)을 검증해 실패(Pending·ProvisioningFailed) 또는 Bound 복원·복제로 완료되는 흐름도. focal 은 소스 유형 판별 마름모 1곳.
"""스냅샷 복원 및 PVC 복제 검증 분기 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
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

    def diamond(self, cx, cy, hw, hh, label, col, op="12", sw=1.2, is_mono=False):
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        self.o.append(f'<polygon points="{pts}" fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>')
        self.t(cx, cy + 5, label, 12 if is_mono else 13, INK, MONO if is_mono else KR, "middle", 600)

    def oval(self, x, y, w, h, col, op="14", sw=1.2):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
            f'fill="{col}{op}" stroke="{col}" stroke-width="{sw}"/>'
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
            x += 36 + tw


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 868
assert W % 4 == 0 and H % 4 == 0

CX = 480
LX, RX = 216, 744
BW, BH = 384, 84

d = D13(
    W,
    H,
    "FLOWCHART · 01-04 §3",
    "dataSourceRef 스냅샷 복원·PVC 복제 검증 분기",
    "신규 PVC 생성 시 API 서버가 dataSourceRef 형식과 apiGroup 을 먼저 검증하고(누락 시 생성 거부), volumeBindingMode 가 WaitForFirstConsumer 면 첫 파드 배정까지 프로비저닝과 검증을 보류한 뒤, dataSourceRef.kind 에 따라 스냅샷 복원(readyToUse·restoreSize 하한·동일 CSI·volumeMode 보호) 또는 PVC 복제(동일 NS·Bound·용량·동일 CSI·동일 volumeMode·CLONE_VOLUME)를 검증해 실패(Pending·ProvisioningFailed) 또는 Bound 로 끝나는 흐름도.",
    lead="시작: 신규 PVC 제출 → API 검증 → 바인딩 모드 대기 → 소스별 프로비저너 검증 순으로 진행됩니다",
)

# ── 1. 시작 타원 (Oval, rx=20) ─────────────────────────────────────────────
d.oval(CX - 184, 88, 368, 36, INFO, op="18", sw=1.2)
d.t(CX, 111, "시작: 신규 PVC 생성 (dataSourceRef)", 13, INK, KR, "middle", 600)

# ── 2. API 서버 검증 마름모 1 ──────────────────────────────────────────────
d.arrow([(CX, 124), (CX, 150)], INFO, "info", 1.5)
d.t(CX + 12, 142, "1 API 서버 검증", 13, INFO, KR, "start", 600)

D1_CY, D1_HW, D1_HH = 184, 124, 32
d.diamond(CX, D1_CY, D1_HW, D1_HH, "apiGroup 등 형식 유효?", INFO, op="12", sw=1.2)

# 1a 실패 → API 생성 거부 (BAD Oval)
REJ_X, REJ_W, REJ_H = 696, 248, 64
d.arrow([(CX + D1_HW, D1_CY), (REJ_X - 4, D1_CY)], BAD, "bad", 1.5)
d.t((CX + D1_HW + REJ_X) // 2, D1_CY - 12, "1a 아니오", 13, BAD, KR, "middle", 600)

d.oval(REJ_X, D1_CY - REJ_H // 2, REJ_W, REJ_H, BAD, op="14", sw=1.2)
d.t(REJ_X + REJ_W // 2, D1_CY - 6, "API 생성 거부", 14, BAD, KR, "middle", 700)
d.t(REJ_X + REJ_W // 2, D1_CY + 16, "PVC 미생성 (apiGroup 누락)", 13, MUTED, KR, "middle", 400)

# ── 3. volumeBindingMode 분기 마름모 2 ─────────────────────────────────────
D2_CY, D2_HW, D2_HH = 280, 128, 32
d.arrow([(CX, D1_CY + D1_HH), (CX, D2_CY - D2_HH - 2)], INFO, "info", 1.5)
d.t(CX + 12, 236, "1b 예", 13, INFO, KR, "start", 600)

d.diamond(CX, D2_CY, D2_HW, D2_HH, "volumeBindingMode?", INFO, op="12", sw=1.2, is_mono=True)

# 2a 우측: WaitForFirstConsumer 대기 (WARN Rect)
WAIT_X, WAIT_W, WAIT_H = 696, 248, 64
WAIT_CX = WAIT_X + WAIT_W // 2  # 820
d.arrow([(CX + D2_HW, D2_CY), (WAIT_X - 4, D2_CY)], WARN, "warn", 1.5)
d.t((CX + D2_HW + WAIT_X) // 2, D2_CY - 12, "2a 지연", 13, WARN, KR, "middle", 600)

d.tone(WAIT_X, D2_CY - WAIT_H // 2, WAIT_W, WAIT_H, WARN, r=6, op="12", sw=1.2)
d.t(WAIT_CX, D2_CY - 6, "WaitForFirstConsumer", 12, WARN, MONO, "middle", 700)
d.t(WAIT_CX, D2_CY + 16, "파드 배정까지 검증·보호 보류", 13, MUTED, KR, "middle", 400)

# 합류점 1 (Immediate + 파드 배정 완료)
MY1 = 352
d.path(f"M {CX} {D2_CY + D2_HH} L {CX} {MY1 - 6}", INFO, 1.5)
d.t(CX - 12, 336, "2c Immediate", 13, INFO, KR, "end", 600)
d.arrow([(WAIT_CX, D2_CY + WAIT_H // 2), (WAIT_CX, MY1), (CX + 8, MY1)], WARN, "warn", 1.5, dash="4 3")
d.t((CX + WAIT_CX) // 2, MY1 - 12, "2b 파드 배정", 13, WARN, KR, "middle", 600)
d.o.append(f'<circle cx="{CX}" cy="{MY1}" r="4" fill="{INK}"/>')

# ── 4. 핵심 분기 마름모 3 (Focal 1곳: ACC) ─────────────────────────────────
D3_CY, D3_HW, D3_HH = 420, 148, 32
d.arrow([(CX, MY1 + 4), (CX, D3_CY - D3_HH - 2)], INFO, "info", 1.5)
d.t(CX + 12, 376, "3 소스 유형 판별", 13, INFO, KR, "start", 600)

d.diamond(CX, D3_CY, D3_HW, D3_HH, "dataSourceRef.kind?", ACC, op="16", sw=1.5, is_mono=True)

# 3a 좌측: VolumeSnapshot 복원 검증
d.arrow([(CX - D3_HW, D3_CY), (LX, D3_CY), (LX, 480)], INFO, "info", 1.5)
d.t(LX - 12, 460, "3a VolumeSnapshot", 13, INFO, KR, "end", 600)

d.tone(LX - BW // 2, 484, BW, BH, INFO, r=6, op="12", sw=1.2)
d.t(LX, 508, "스냅샷 복원 검증", 14, INFO, KR, "middle", 700)
d.t(LX, 532, "readyToUse · 크기 ≥ restoreSize", 13, INK, KR, "middle", 500)
d.t(LX, 554, "동일 CSI · volumeMode 보호", 13, MUTED, KR, "middle", 400)

# 3b 우측: PVC 직접 복제 검증
d.arrow([(CX + D3_HW, D3_CY), (RX, D3_CY), (RX, 480)], INFO, "info", 1.5)
d.t(RX + 12, 460, "3b PersistentVolumeClaim", 13, INFO, KR, "start", 600)

d.tone(RX - BW // 2, 484, BW, BH, INFO, r=6, op="12", sw=1.2)
d.t(RX, 508, "PVC 복제 검증 (CLONE_VOLUME)", 14, INFO, KR, "middle", 700)
d.t(RX, 532, "동일 NS · Bound · 크기 ≥ 원본", 13, INK, KR, "middle", 500)
d.t(RX, 554, "동일 CSI · 동일 volumeMode", 13, MUTED, KR, "middle", 400)

# ── 5. 합류점 2 → 프로비저너 검증 통과 분기 마름모 4 ───────────────────────
MY2 = 600
d.path(f"M {LX} 568 L {LX} {MY2} L {CX - 6} {MY2}", INFO, 1.4)
d.path(f"M {RX} 568 L {RX} {MY2} L {CX + 6} {MY2}", INFO, 1.4)
d.o.append(f'<circle cx="{CX}" cy="{MY2}" r="4" fill="{INK}"/>')

D4_CY, D4_HW, D4_HH = 668, 128, 32
d.arrow([(CX, MY2 + 4), (CX, D4_CY - D4_HH - 2)], INFO, "info", 1.5)
d.t(CX + 12, 624, "4 프로비저너 검증", 13, INFO, KR, "start", 600)

d.diamond(CX, D4_CY, D4_HW, D4_HH, "검증 조건 모두 통과?", INFO, op="12", sw=1.2)

# 4a 실패 → Pending (조건 미충족) · ProvisioningFailed (BAD Oval)
FAIL_X, FAIL_W, FAIL_H = 696, 248, 64
d.arrow([(CX + D4_HW, D4_CY), (FAIL_X - 4, D4_CY)], BAD, "bad", 1.5)
d.t((CX + D4_HW + FAIL_X) // 2, D4_CY - 12, "4a 아니오", 13, BAD, KR, "middle", 600)

d.oval(FAIL_X, D4_CY - FAIL_H // 2, FAIL_W, FAIL_H, BAD, op="14", sw=1.2)
d.t(FAIL_X + FAIL_W // 2, D4_CY - 6, "Pending (조건 미충족)", 14, BAD, KR, "middle", 700)
d.t(FAIL_X + FAIL_W // 2, D4_CY + 16, "ProvisioningFailed", 12, MUTED, MONO, "middle", 400)

# ── 6. 최종 Bound 완료 타원 (OK Oval) ──────────────────────────────────────
END_X, END_Y, END_W, END_H = 304, 740, 352, 64
d.arrow([(CX, D4_CY + D4_HH), (CX, END_Y - 2)], OK, "ok", 1.5)
d.t(CX + 12, 722, "4b 예", 13, OK, KR, "start", 600)

d.oval(END_X, END_Y, END_W, END_H, OK, op="14", sw=1.3)
d.t(CX, END_Y + 26, "신규 PV 생성 · PVC Bound", 14, OK, KR, "middle", 700)
d.t(CX, END_Y + 48, "원본과 독립된 복원·복제 완료", 13, MUTED, KR, "middle", 400)

# ── 범례 (하단 여유 20px >= 16px) ──────────────────────────────────────────
LEG_Y = 824
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("진입 · 조건 검증", INFO),
        ("소스 유형 분기 (강조)", ACC),
        ("지연 바인딩 대기", WARN),
        ("신규 PVC Bound", OK),
        ("거부 · 검증 실패", BAD),
    ],
)

out = d.save("01-04.restore-and-clone-flow.svg")
print("saved:", out)

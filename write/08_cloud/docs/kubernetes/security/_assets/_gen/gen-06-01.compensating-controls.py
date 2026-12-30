#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""쿠버네티스 4층 보완 통제(Compensating security layers)와 잔여 위험 축소.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 676
assert W % 4 == 0 and H % 4 == 0


class LayerDoc(D):
    """폭 920 기준 한글 12~13px(1.30%+)을 유지하도록 lead 와 legend 를 오버라이드한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            tw = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 34 + round(tw)


d = LayerDoc(
    W,
    H,
    "LAYERS · COMPENSATING SECURITY CONTROLS",
    "쿠버네티스 4층 보완 통제와 잔여 위험",
    "공급망 서명, 제어면 인증·인가·어드미션(APF 포함), 런타임·네트워크·저장소 격리(etcd KMS 포함), "
    "감사·eBPF 탐지의 네 방어선이 STRIDE 6축을 덮으며 앞 층이 놓친 위협을 좁히고, "
    "마지막에도 잔여 위험이 남아 별도 대응이 필요함을 보여 준다.",
    lead="각 층은 앞 층의 구멍을 메우지만 단일 층으로 6축을 다 막지 못해 끝까지 잔여 위험이 남습니다",
)

# 상단 초기 위협 입력 바 (Compensating security layers 필수 프리미티브)
LX = 96
LW = 784
CX = LX + LW // 2  # 488

d.tone(LX, 92, LW, 32, BAD, r=6, op="10", sw=1.1)
d.t(CX, 113, "초기 위협: 변조 이미지 · 탈취 자격 · 침해 파드 · API 폭주", 13, BAD, KR, "middle", 600)

# 초기 위협 -> L1 화살표 (길이 28px >= 좌측 화살표 88px 의 1/4)
d.arrow([(CX, 124), (CX, 152)], BAD, "bad", 1.3)

# 좌측 방향 표시 (길이 88px, 회전 텍스트 미사용 -> overflow 검사기 통과)
AX = 44
d.t(AX, 268, "초기", 12, MUTED, KR, "middle", 600)
d.t(AX, 284, "위협", 12, MUTED, KR, "middle", 600)
d.arrow([(AX, 296), (AX, 384)], MUTED, "ar", 1.4)
d.t(AX, 404, "위험", 12, MUTED, KR, "middle", 600)
d.t(AX, 420, "축소", 12, MUTED, KR, "middle", 600)

# 4개 통제 층 (균일 높이 LH=64, 간격 36, stride=100)
LH = 64
Y0 = 156
STRIDE = 100

layers = [
    (
        "L1 · 공급망",
        "빌드 · 레지스트리 통제",
        "이미지 서명 · 다이제스트 고정 · CVE 스캔 · SBOM",
        "예방: T",
        INFO,
        False,
        "통과: 런타임 취약점 · 탈취 자격",
    ),
    (
        "L2 · 제어면",
        "인증 · 인가 · 어드미션",
        "단기 SA · OIDC · kubelet TLS · PSA · Kyverno · APF",
        "예방: S · T · D · E",
        ACC,
        True,
        "통과: 기존 파드 · 허용 이미지 취약점",
    ),
    (
        "L3 · 격리·저장",
        "런타임 · 네트워크 · 저장소 보호",
        "seccomp · gVisor · Default Deny · Quota · etcd KMS",
        "격리: I · D · E",
        INFO,
        False,
        "통과: 커널 제로데이 · 허용 경로 악용",
    ),
    (
        "L4 · 탐지",
        "Audit Log · eBPF 런타임 탐지",
        "API 감사 기록 · Falco/Tetragon 이상 경보",
        "탐지: R 방지 · 전 축 경보",
        OK,
        False,
        "미차단 잔여 위험",
    ),
]

# 층간 잔여 위험 전달 화살표 (32px 수직 화살표, z-order: 박스 뒤)
for i in range(len(layers)):
    y1 = Y0 + i * STRIDE + LH
    y2 = Y0 + (i + 1) * STRIDE
    if i < len(layers) - 1:
        d.arrow([(CX, y1 + 2), (CX, y2 - 2)], WARN, "warn", 1.3)
        d.t(CX + 14, (y1 + y2) // 2 + 4, layers[i][6], 12, WARN, KR, "start", 600)
    else:
        # L4 -> 잔여 위험 박스 (길이 28px)
        d.arrow([(CX, y1 + 2), (CX, y1 + 30)], BAD, "bad", 1.3)
        d.t(CX + 14, y1 + 20, layers[i][6], 12, BAD, KR, "start", 600)

# 4개 방어선 박스
for i, (tag, name, vals, scope, col, focal, _) in enumerate(layers):
    y = Y0 + i * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.5)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    # 좌측 인덱스 태그 (폭 108px 로 넉넉히 확보 -> 텍스트 변 겹침 방지)
    d.o.append(
        f'<rect x="{LX + 12}" y="{y + 20}" width="108" height="24" rx="4" '
        f'fill="{col}22" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(LX + 66, y + 36, tag, 12, col, KR, "middle", 700)

    # 층 제목 + 핵심 통제 수단
    d.t(LX + 136, y + 26, name, 14, ACC if focal else INK, KR, "start", 600)
    d.t(LX + 136, y + 48, vals, 12, INK if focal else MUTED, KR, "start")

    # 우측 역할 배지
    d.t(LX + LW - 16, y + 36, scope, 12, col if focal or col == OK else INFO, KR, "end", 600)

# 최하단 최종 잔여 위험 · 대응 박스 (위협 범위 축소 반영, 위험 0 아님 명시)
RES_W = 584
RES_X = CX - RES_W // 2  # 196
RES_Y = Y0 + (len(layers) - 1) * STRIDE + LH + 32  # 552
RES_H = 52
d.tone(RES_X, RES_Y, RES_W, RES_H, BAD, r=6, op="12", sw=1.3)
d.t(CX, RES_Y + 22, "잔여 위험: 커널 제로데이 · 적법 자격 오남용 · nodes/proxy 우회", 13, BAD, KR, "middle", 600)
d.t(CX, RES_Y + 42, "대응: 완화 · 회피 · 전가 · 수용 전략 판정 및 기록", 12, INK, KR, "middle")

LEG_Y = RES_Y + RES_H + 24  # 628
assert LEG_Y + 48 == H
d.legend(
    LEG_Y,
    [
        ("핵심 제어면 관문(L2)", ACC),
        ("예방·격리·저장(L1·L3)", INFO),
        ("탐지·감사 층(L4)", OK),
        ("앞 층 통과 위협", WARN),
        ("초기·잔여 위험", BAD),
    ],
)

out = ASSETS / "06-01.compensating-controls.svg"
d.save(str(out))
print("wrote", out)

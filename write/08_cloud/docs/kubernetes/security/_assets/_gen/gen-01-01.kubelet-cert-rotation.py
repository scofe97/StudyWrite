#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart
"""kubelet 인증서 로테이션 두 갈래 — 클라이언트 자동 CSR 승인(A1~A3) vs 서빙 수동 검토·승인·거부 및 매 갱신 재승인(B1~B5).

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 740
assert W % 4 == 0 and H % 4 == 0


class FlowDoc(D):
    """폭 960 기준 한글 13px(1.35%) 이상을 유지하도록 lead 와 legend 를 오버라이드한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


d = FlowDoc(
    W,
    H,
    "FLOWCHART · KUBELET CERTIFICATE ROTATION",
    "kubelet 클라이언트 자동 로테이션 vs 서빙 수동 승인",
    "kubelet 인증서 갱신에서 클라이언트 인증서(rotateCertificates)는 kube-controller-manager 내장 승인기가 CSR 을 자동 승인하지만, "
    "10250 포트 서빙 인증서(serverTLSBootstrap)는 Pending 대기 후 CSR spec 검토 결과에 따라 approve 또는 deny 로 갈리며 "
    "승인 뒤에도 매 갱신마다 재승인을 반복해야 함을 비교한다.",
    lead="클라이언트 CSR 은 자동 승인되지만, 서빙 CSR 은 검토 뒤 승인(approve) 또는 거부(deny)를 매 갱신마다 수행합니다",
)


def diamond(cx, cy, hw, hh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


# 시작 타원 (rx=20, 상단 중앙)
d.box(224, 92, 512, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(480, 117, "시작: kubelet 인증서 갱신 (kubeadm 목록 제외)", 13, INK, KR, "middle", 600)

# 좌·우 두 갈래 존
d.zone(16, 168, 328, 504, "클라이언트 인증서", 13, MUTED)
d.zone(368, 168, 576, 504, "서빙 인증서", 13, MUTED)

CXL = 180
CXR = 608

# 상단 직교 분기 화살표
d.line(480, 132, 480, 148, MUTED, 1.4)
d.arrow([(480, 148), (CXL, 148), (CXL, 196)], INFO, "info", 1.4)
d.arrow([(480, 148), (CXR, 148), (CXR, 196)], WARN, "warn", 1.4)

# ── 좌측 경로 (A1~A3): 클라이언트 자동 로테이션 ─────────────────────────────
d.box(32, 200, 296, 56, PAPER2, INFO, sw=1.1, r=6)
d.t(CXL, 223, "A1  rotateCertificates: true", 12, INFO, MONO, "middle", 600)
d.t(CXL, 244, "잔여 10%~30% 시 CSR 발행", 13, MUTED, KR)

d.arrow([(CXL, 256), (CXL, 296)], INFO, "info", 1.4)

# A2: 단일 처리 단계이므로 사각형 사용 (승인기 소속 명시)
d.box(32, 300, 296, 64, PAPER2, OK, sw=1.2, r=6)
d.t(CXL, 326, "A2  kube-controller-manager", 12, OK, MONO, "middle", 600)
d.t(CXL, 348, "내장 승인기 자동 승인·서명", 13, INK, KR)

d.arrow([(CXL, 364), (CXL, 424)], OK, "ok", 1.4)
d.t(CXL + 12, 398, "자동 승인", 13, OK, KR, "start", 600)

d.tone(32, 428, 296, 60, OK, r=20, op="14", sw=1.2)
d.t(CXL, 452, "A3  /var/lib/kubelet/pki/ 교체", 13, OK, KR, "middle", 600)
d.t(CXL, 474, "무중단 자동 순환 완료", 13, MUTED, KR)

# ── 우측 경로 (B1~B5): 서빙 인증서 검토·승인/거부 + 매 갱신 재승인 고리 ────
d.box(464, 200, 288, 56, PAPER2, WARN, sw=1.1, r=6)
d.t(CXR, 223, "B1  serverTLSBootstrap: true", 12, WARN, MONO, "middle", 600)
d.t(CXR, 244, "10250 kubelet-serving CSR", 13, MUTED, KR)

d.arrow([(CXR, 256), (CXR, 296)], WARN, "warn", 1.4)

# B2: 단일 상태 단계이므로 사각형 사용 (Focal 1곳: ACC, 승인기 소속 명시)
d.tone(464, 300, 288, 64, ACC, r=6, op="14", sw=1.5)
d.t(CXR, 326, "B2  kube-controller-manager", 12, ACC, MONO, "middle", 700)
d.t(CXR, 348, "내장 승인기 미승인 · Pending", 13, INK, KR)

d.arrow([(CXR, 364), (CXR, 404)], ACC, "acc", 1.4)
d.t(CXR + 12, 388, "수동 개입", 13, ACC, KR, "start", 600)

# B3: 분기 판단 마름모 (일치 -> B4 approve / 불일치 -> B5 deny)
diamond(CXR, 456, 144, 48, PAPER2, WARN, sw=1.2)
d.t(CXR, 450, "B3 CSR spec 검토", 13, WARN, KR, "middle", 600)
d.t(CXR, 472, "요청자·Usages·SAN 일치?", 13, INK, KR)

# 일치 분기 -> B4 approve
d.arrow([(CXR, 504), (CXR, 560)], WARN, "warn", 1.4)
d.t(CXR + 12, 536, "일치", 13, WARN, KR, "start", 600)

d.tone(464, 564, 288, 64, WARN, r=20, op="14", sw=1.2)
d.t(CXR, 590, "B4  kubectl certificate approve", 11, WARN, MONO, "middle", 600)
d.t(CXR, 612, "kubelet-server-current.pem 생성", 13, MUTED, KR)

# 불일치 분기 -> B5 deny
d.arrow([(752, 456), (850, 456), (850, 560)], BAD, "bad", 1.4)
d.t(800, 444, "불일치", 13, BAD, KR, "middle", 600)

d.tone(772, 564, 156, 64, BAD, r=20, op="14", sw=1.2)
d.t(850, 590, "B5  certificate deny", 11, BAD, MONO, "middle", 600)
d.t(850, 612, "거부 · 발급 중단", 13, MUTED, KR)

# 매 갱신 주기 재승인 순환 고리 (B4 좌측 -> B1 좌측, x=440 통로)
d.arrow([(464, 596), (440, 596), (440, 228), (460, 228)], WARN, "warn", 1.3, dash="4 3")
d.t(430, 396, "만료 임박", 13, WARN, KR, "end", 600)
d.t(430, 416, "매 갱신", 13, WARN, KR, "end", 600)
d.t(430, 436, "재승인", 13, WARN, KR, "end", 600)

LEG_Y = 692
assert LEG_Y + 48 == H
d.legend(
    LEG_Y,
    [
        ("클라이언트 CSR", INFO),
        ("자동 승인", OK),
        ("미승인 대기(핵심)", ACC),
        ("검토·승인·재승인", WARN),
        ("불일치 거부", BAD),
    ],
)

out = ASSETS / "01-01.kubelet-cert-rotation.svg"
d.save(str(out))
print("wrote", out)

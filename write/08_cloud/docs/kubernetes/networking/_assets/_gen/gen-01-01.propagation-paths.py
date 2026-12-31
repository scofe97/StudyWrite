#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""Kubernetes TLS Secret 갱신 전파 경로: API Watch·볼륨·환경변수 세 경로 비교."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 492
d = D(
    W, H,
    "KUBERNETES · TLS SECRET PROPAGATION",
    "TLS Secret 갱신 전파 경로 — API Watch·볼륨·환경변수",
    "kubernetes.io/tls Secret 을 kubectl apply 로 갱신했을 때 API Watch 기반 진입 컨트롤러와 볼륨 마운트·환경변수 파드의 반영 차이를 비교한다.",
    "같은 kubectl apply 여도 소비 방식에 따라 무중단 자동 반영·주기적 파일 교체·파드 재기동 필수로 갈린다",
)

# Left source box: Secret update
sx, sy, sw, sh = 24, 164, 220, 148
d.tone(sx, sy, sw, sh, ACC, r=8, op="18", sw=1.4)
d.t(sx + sw / 2, sy + 28, "Secret 갱신 (제자리 apply)", 13, ACC, KR, weight=600)
d.t(sx + sw / 2, sy + 52, "type: kubernetes.io/tls", 11, INK, MONO)
d.line(sx + 16, sy + 64, sx + sw - 16, sy + 64, RULE, 0.8)
d.t(sx + sw / 2, sy + 84, "tls.crt (리프 + 중간 CA)", 11.5, MUTED, KR)
d.t(sx + sw / 2, sy + 104, "tls.key (개인키)", 11.5, MUTED, KR)
d.t(sx + sw / 2, sy + 128, "--dry-run=client | apply -f -", 11, MUTED, MONO)

# Branch 1 (Top): API Watch Path
b1y, b1h = 100, 124
d.tone(296, b1y, 260, b1h, INFO, r=8, op="14", sw=1.2)
d.t(426, b1y + 28, "경로 1 · API Watch (Informer)", 12.5, INFO, KR, weight=600)
d.t(426, b1y + 52, "Ingress / Gateway 컨트롤러", 12, INK, KR, weight=500)
d.t(426, b1y + 76, "secretName · certificateRefs 참조 확인", 11.5, MUTED, KR)
d.t(426, b1y + 100, "변경 이벤트 즉시 수신", 11.5, MUTED, KR)

d.tone(616, b1y, 320, b1h, OK, r=8, op="14", sw=1.2)
d.t(776, b1y + 24, "진입 프록시 무중단 재적재", 12.5, OK, KR, weight=600)
d.t(776, b1y + 46, "NGINX · Envoy · HAProxy(OpenShift)", 11, INK, MONO)
d.t(776, b1y + 68, "OpenShift Route 복사 · Cilium 사본 경유", 11, MUTED, KR)
d.t(776, b1y + 88, "프록시 메모리·설정 자동 갱신", 11.5, MUTED, KR)
d.t(776, b1y + 108, "백엔드 앱 파드 재기동 불필요", 11.5, OK, KR, weight=500)

# Branch 2 (Middle): Whole Volume Mount
b2y, b2h = 240, 92
d.tone(296, b2y, 260, b2h, WARN, r=8, op="14", sw=1.2)
d.t(426, b2y + 24, "경로 2 · 전체 볼륨 마운트", 12.5, WARN, KR, weight=600)
d.t(426, b2y + 48, "kubelet 주기적 동기화", 12, INK, KR)
d.t(426, b2y + 72, "심볼릭 링크 원자 교체 (최종 일관성)", 11.5, MUTED, KR)

d.tone(616, b2y, 320, b2h, WARN, r=8, op="12", sw=1.1)
d.t(776, b2y + 24, "파일 자동 갱신 · 앱 감지는 별개", 12.5, WARN, KR, weight=600)
d.t(776, b2y + 48, "디스크 파일은 자동 교체됨", 11.5, INK, KR)
d.t(776, b2y + 72, "기동 시 1회 로드 앱(JVM 등)은 재기동 필요", 11.5, MUTED, KR)

# Branch 3 (Bottom): subPath / env
b3y, b3h = 348, 76
d.tone(296, b3y, 260, b3h, BAD, r=8, op="14", sw=1.2)
d.t(426, b3y + 28, "경로 3 · subPath · env / envFrom", 12, BAD, KR, weight=600)
d.t(426, b3y + 52, "kubelet 자동 갱신 예외 대상", 11.5, MUTED, KR)

d.tone(616, b3y, 320, b3h, BAD, r=8, op="12", sw=1.1)
d.t(776, b3y + 28, "실행 중 자동 반영 불가", 12.5, BAD, KR, weight=600)
d.t(776, b3y + 52, "파드 재생성(rollout restart) 필수", 11.5, INK, KR)

# Arrows from source to 3 branches (staggered bus x to avoid segment overlap)
src_rx = sx + sw
d.arrow([(src_rx, sy + 36), (264, sy + 36), (264, b1y + b1h / 2), (294, b1y + b1h / 2)], INFO, "info")
d.arrow([(src_rx, sy + 76), (276, sy + 76), (276, b2y + b2h / 2), (294, b2y + b2h / 2)], WARN, "warn")
d.arrow([(src_rx, sy + 116), (264, sy + 116), (264, b3y + b3h / 2), (294, b3y + b3h / 2)], BAD, "bad")

# Arrows from middle to right
d.arrow([(556, b1y + b1h / 2), (614, b1y + b1h / 2)], OK, "ok")
d.arrow([(556, b2y + b2h / 2), (614, b2y + b2h / 2)], WARN, "warn")
d.arrow([(556, b3y + b3h / 2), (614, b3y + b3h / 2)], BAD, "bad", dash="5,4")

d.legend(440, [
    ("API Watch 감시", INFO),
    ("무중단 자동 반영", OK),
    ("파일 갱신 (앱 재적재 별도)", WARN),
    ("파드 재기동 필수", BAD),
])

out = os.path.join(ASSETS, "01-01.propagation-paths.svg")
d.save(out)
print("wrote", out)

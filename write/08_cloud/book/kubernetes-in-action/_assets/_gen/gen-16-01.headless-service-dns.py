# 16-01 §3 — Service 유형별 DNS 이름-IP 대응표
# 본문이 ClusterIP → headless → StatefulSet 결합 3단계로 DNS 대응표 줄이 늘어나는 구조를 보인다.
# 타입 스펙: type-dp-security-matrix — 행은 조회 도메인 이름, 열은 반환 IP. 3단계 비교 격자.
import sys
sys.path.insert(0, ".")
from dd import D, ACC, INFO, MUTED, SOFT, PAPER2, RULE, KR, MONO

W, H = 920, 560
d = D(
    W, H,
    "KUBERNETES IN ACTION · 16-01",
    "Service 유형별 DNS 이름-IP 대응표",
    "일반 ClusterIP는 가상 IP 1줄, headless는 소속 파드 IP 목록, StatefulSet 결합은 파드별 개별 DNS 레코드를 추가한다.",
    "기본값은 Ready 파드만 등록 · quiz-pods는 publishNotReadyAddresses: true로 미준비 파드 포함",
)


def stage(y0, bh, title, rows, col, focal, note=None):
    d.box(24, y0, 872, bh, PAPER2, RULE, 0.9, 8)
    if focal:
        d.o.append(f'<rect x="24" y="{y0}" width="4" height="{bh}" rx="2" fill="{ACC}"/>')
    d.t(40, y0 + 24, title, 13, ACC if focal else SOFT, KR, "start", 600)
    if note:
        d.t(880, y0 + 24, note, 12, MUTED, KR, "end")
    for i, (name, val, is_kr) in enumerate(rows):
        yy = y0 + 54 + i * 26
        if name:
            d.t(48, yy, name, 11, col if (i == 0 or focal) else MUTED, MONO, "start")
        d.t(418, yy, "→", 12, SOFT, MONO, "middle")
        d.t(446, yy, val, 12 if is_kr else 11, MUTED, KR if is_kr else MONO, "start")


stage(
    96, 80,
    "1. ClusterIP Service · 가상 IP 1줄",
    [("quiz-pods.kiada.svc.cluster.local", "10.96.0.42  (가상 IP)", True)],
    INFO, False,
)

stage(
    192, 128,
    "2. headless Service (clusterIP: None) · 소속 파드 IP 목록",
    [
        ("quiz-pods.kiada.svc.cluster.local", "10.244.1.5", False),
        ("", "10.244.2.7", False),
        ("", "10.244.3.9", False),
    ],
    INFO, False,
    note="기본 Ready 파드 · 옵션 시 미준비 포함",
)

stage(
    336, 160,
    "3. StatefulSet 결합 · 파드별 레코드 추가",
    [
        ("quiz-0.quiz-pods.kiada.svc.cluster.local", "10.244.1.5", False),
        ("quiz-1.quiz-pods.kiada.svc.cluster.local", "10.244.2.7", False),
        ("quiz-2.quiz-pods.kiada.svc.cluster.local", "10.244.3.9", False),
        ("quiz-pods.kiada.svc.cluster.local", "세 IP 전체 (2단계 유지)", True),
    ],
    ACC, True,
)

d.legend(516, [("기존 레코드", INFO), ("파드별 추가 레코드", ACC)])
d.save("16-01-headless-service-dns.svg")
print("ok")

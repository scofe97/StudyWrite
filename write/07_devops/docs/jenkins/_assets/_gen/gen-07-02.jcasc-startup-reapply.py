# 타입 스펙: type-architecture
# 07-02 §2 공식 Jenkins Helm 차트에서 Pod 재기동 시 JCasC 재적용과 덮어쓰기 경계
"""07-02 Pod 재기동 시 JCasC 재적용 구조 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-02.jcasc-startup-reapply.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 560
d = D(
    W,
    H,
    "JENKINS · JCASC STARTUP REAPPLY",
    "Pod 재기동 시 JCasC 참조와 덮어쓰기 구조",
    "StatefulSet 교체로 Pod 가 다시 뜰 때 Secret 과 ConfigMap 두 갈래가 JCasC 치환을 거쳐 PVC 의 선언 항목만 덮어쓰고 미선언 항목은 보존하는 구조",
    lead="Secret 과 ConfigMap 이 기동 시 합쳐져 선언 항목만 덮어쓰며, UI 변경은 선언·미선언 여부에 따라 갈립니다",
)


def zone(x, y, w, h, label, size=12, c=MUTED):
    """점선 영역 경계와 상단 내부 12px 라벨 (테두리 겹침 회피)."""
    stroke = c if c != MUTED else f"{INK}33"
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{stroke}" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    d.t(x + 14, y + 20, label, size, c, KR if kr else MONO, "start", 600)


# ── Zones (z-order: zones → arrows → boxes) ──────────────────────────────────
zone(16, 100, 228, 244, "K8S RESOURCES", 12, MUTED)
zone(296, 100, 364, 244, "CONTROLLER POD", 12, MUTED)
zone(752, 100, 192, 384, "PVC · /var/jenkins_home", 12, OK)

# ── Arrows (orthogonal only, drawn before boxes) ─────────────────────────────
# 1: Secret -> Projected Secret
d.arrow([(232, 176), (308, 176)], INFO, "info", 1.4)
d.t(270, 164, "1 items", 11, INFO, MONO, weight=600)

# 2: ConfigMap -> config-reload-init (y=292 avoids text baseline y=282)
d.arrow([(232, 292), (308, 292)], INFO, "info", 1.4)
d.t(270, 280, "2 sync", 11, INFO, MONO, weight=600)

# 3: Projected Secret & init -> jenkins 기동
d.arrow([(484, 176), (496, 176), (496, 196), (508, 196)], INFO, "info", 1.4)
d.arrow([(484, 292), (496, 292), (496, 252), (508, 252)], INFO, "info", 1.4)

# 4a (Focal): jenkins 기동 -> PVC 선언 항목 (덮어씀)
d.arrow([(648, 192), (764, 192)], ACC, "acc", 1.8)
d.t(706, 180, "4a 덮어씀", 13, ACC, KR, weight=600)

# UI 변경 -> 두 갈래 (선언 항목 덮임 WARN vs 미선언 항목 유지 OK)
d.arrow([(648, 404), (692, 404), (692, 244), (764, 244)], WARN, "warn", 1.4, dash="4 3")
d.t(684, 368, "선언(덮임)", 13, WARN, KR, "end", 600)

d.arrow([(648, 444), (764, 444)], OK, "ok", 1.4, dash="4 3")
d.t(706, 432, "4b 유지", 13, OK, KR, weight=600)

# 시작 트리거: StatefulSet 교체 -> CONTROLLER POD 외곽 하단 연결
d.arrow([(232, 424), (356, 424), (356, 344)], MUTED, "ar", 1.4, dash="4 3")
d.t(294, 412, "Pod 재기동", 13, MUTED, KR, weight=600)

# ── Boxes: Zone 1 (K8S Resources) ────────────────────────────────────────────
d.box(28, 136, 204, 88, PAPER2, INFO, 1.2)
d.t(130, 160, "Secret (<fullname>)", 11.5, INK, MONO, weight=600)
d.t(130, 182, "key: jenkins-admin-user", 10.5, MUTED, MONO)
d.t(130, 202, "key: jenkins-admin-password", 10.5, INFO, MONO)

d.box(28, 240, 204, 88, PAPER2, INFO, 1.2)
d.t(130, 264, "ConfigMap (JCasC)", 12, INK, MONO, weight=600)
d.t(130, 286, "jcasc-default-config.yaml", 10.5, MUTED, MONO)
d.t(130, 306, "${chart-admin-password}", 10.5, INFO, MONO)

# Trigger box (outside Zone 1)
d.box(28, 384, 204, 84, PAPER2, MUTED, 1.1)
d.t(130, 408, "시작: StatefulSet 교체", 13, INK, KR, weight=600)
d.t(130, 430, "set env · rollout restart", 10.5, MUTED, MONO)
d.t(130, 452, "spec.template 변경", 13, MUTED, KR)

# ── Boxes: Zone 2 (Controller Pod) ───────────────────────────────────────────
d.box(308, 136, 176, 88, PAPER2, INFO, 1.2)
d.t(396, 160, "Projected Secret", 11.5, INK, MONO, weight=600)
d.t(396, 182, "/run/secrets/additional", 10.5, MUTED, MONO)
d.t(396, 202, "chart-admin-password", 10.5, INFO, MONO)

d.box(308, 240, 176, 88, PAPER2, INFO, 1.2)
d.t(396, 262, "config-reload-init (1회)", 11, INK, MONO, weight=600)
d.t(396, 282, "initContainer", 11, MUTED, MONO)
d.t(396, 306, "casc_configs/*.yaml", 10.5, INFO, MONO)

# Focal: 3 jenkins 기동 · JCasC 치환
d.tone(508, 160, 140, 128, ACC, r=6, op="14", sw=1.4)
d.t(578, 188, "3 jenkins 기동", 13, INK, KR, weight=600)
d.t(578, 212, "JCasC 치환", 13, ACC, KR, weight=600)
d.t(578, 240, "SECRETS", 11, MUTED, MONO)
d.t(578, 260, "CASC_JENKINS_CONFIG", 10, MUTED, MONO)

# UI 변경 box (outside Zone 2)
d.box(456, 384, 192, 84, PAPER2, WARN, 1.2)
d.t(552, 408, "Jenkins UI 변경", 13, INK, KR, weight=600)
d.t(552, 430, "PVC 파일만 갱신", 13, WARN, KR)
d.t(552, 452, "YAML·Secret 미변경", 13, MUTED, KR)

# ── Boxes: Zone 3 (PVC /var/jenkins_home) ────────────────────────────────────
d.box(764, 136, 168, 128, PAPER2, WARN, 1.2)
d.t(848, 160, "선언 항목 (덮어씀)", 13, INK, KR, weight=600)
d.t(848, 184, "users/admin_*/config.xml", 10, MUTED, MONO)
d.t(848, 206, "config.xml · PodTemplate", 10, ACC, MONO, weight=600)
d.t(848, 236, "YAML·Secret 복귀", 13, WARN, KR)

d.box(764, 368, 168, 100, PAPER2, OK, 1.2)
d.t(848, 394, "미선언 항목 (유지)", 13, INK, KR, weight=600)
d.t(848, 418, "users/*/config.xml", 10.5, MUTED, MONO)
d.t(848, 444, "PVC 값 유지", 13, OK, KR, weight=600)

# ── Legend ───────────────────────────────────────────────────────────────────
d.legend(
    512,
    [
        ("선언 · 마운트", INFO),
        ("기동 시 덮어쓰기", ACC),
        ("UI 변경 (덮임)", WARN),
        ("PVC 미선언 유지", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-02.jcasc-startup-reapply.svg"
d.save(str(out_path))
print("saved", out_path)

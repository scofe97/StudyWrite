# 타입 스펙: type-deployment
# 07-01 §2 Helm 차트와 JCasC 의 역할 경계 및 중첩 지점(defaultConfig · agent.*)
# 값 출처: jenkinsci/helm-charts 태그 jenkins-5.14.10 (values.yaml, templates/jcasc-config.yaml, templates/rbac.yaml, templates/jenkins-controller-statefulset.yaml)
"""07-01 Helm 차트와 JCasC 경계 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.helm-jcasc-boundary.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 960, 536
d = D(
    W,
    H,
    "JENKINS · HELM & JCASC BOUNDARY",
    "Helm 차트와 JCasC 의 역할 경계",
    "Helm 차트가 배포하는 Kubernetes 오브젝트(StatefulSet·PVC·Service·RBAC)와 라벨로 수집되는 두 JCasC ConfigMap, 그리고 Controller 기동 적용 순서",
    lead="Helm 은 K8s 오브젝트를 배포하고, agent.* 값은 기본 JCasC ConfigMap 으로 번역되어 configScripts ConfigMap 과 함께 수집됩니다",
)


def zone(x, y, w, h, label, size=12, c=MUTED, stroke=None):
    st = stroke or f"{INK}33"
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{st}" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    kr = any("가" <= ch <= "힣" for ch in str(label))
    tw = len(str(label)) * (size * 1.0 if kr else size * 0.64) + 16
    d.o.append(
        f'<rect x="{x + 12}" y="{y - size * 0.75:.1f}" width="{tw:.1f}" height="{size * 1.5:.1f}" fill="{PAPER}"/>'
    )
    d.t(x + 20, round(y + size * 0.35, 1), label, size, c, KR if kr else MONO, "start", 600)


# ── 1. Zones (z-order: zones → arrows → boxes) ───────────────────────────────
zone(24, 108, 248, 352, "HELM VALUES · INPUT")
zone(332, 108, 604, 352, "KUBERNETES CLUSTER · JENKINS NS")

# 상단 K8s 오브젝트 묶음 프레임 (배포 화살표의 도착 대상)
d.o.append(
    f'<rect x="348" y="132" width="572" height="96" rx="6" '
    f'fill="{INFO}08" stroke="{INFO}" stroke-width="0.9" stroke-dasharray="4 3"/>'
)
d.t(360, 148, "HELM OBJECTS", 8, INFO, MONO, "start", 600)

# 하단 ConfigMap 라벨 그룹 프레임
d.o.append(
    f'<rect x="348" y="248" width="284" height="200" rx="6" '
    f'fill="{INK}05" stroke="{MUTED}" stroke-width="0.9" stroke-dasharray="4 3"/>'
)
d.t(360, 266, 'label: *-jenkins-config: "true"', 11, MUTED, MONO, "start", 600)

# ── 2. Arrows (orthogonal only) ──────────────────────────────────────────────
d.arrow([(260, 180), (346, 180)], INFO, "info", 1.5)
d.t(303, 170, "배포", 13, INFO, KR, weight=600)

d.arrow([(260, 316), (358, 316)], ACC, "acc", 1.6)
d.t(303, 306, "번역", 13, ACC, KR, weight=600)

d.arrow([(260, 404), (358, 404)], OK, "ok", 1.5)
d.t(303, 394, "추가", 13, OK, KR, weight=600)

d.arrow([(632, 348), (682, 348)], MUTED, "ar", 1.5)
d.t(657, 338, "수집", 13, MUTED, KR, weight=600)

# ── 3. Zone 1 Boxes: Helm Values Input ───────────────────────────────────────
d.box(36, 140, 224, 80, PAPER2, INFO, 1.1, 6)
d.t(148, 168, "오브젝트 설정 값", 14, INK, KR, weight=600)
d.t(148, 194, "persistence · rbac · service", 11, MUTED, MONO)

# Focal: 중첩 지점 (agent.* → defaultConfig)
d.tone(36, 272, 224, 88, ACC, r=6, op="14", sw=1.4)
d.t(148, 300, "defaultConfig · agent.*", 13, ACC, MONO, weight=600)
d.t(148, 322, "containerCap · jenkinsTunnel", 11, INK, MONO)
d.t(148, 344, "차트와 JCasC 중첩 지점", 13, MUTED, KR)

d.box(36, 372, 224, 76, PAPER2, OK, 1.1, 6)
d.t(148, 400, "JCasC.configScripts", 13, OK, MONO, weight=600)
d.t(148, 426, "차트 밖 전역 YAML 선언", 13, MUTED, KR)

# ── 4. Zone 2 Boxes: Kubernetes Objects (top row, 4 separated objects) ───────
d.box(360, 156, 128, 60, PAPER2, INFO, 1.0, 6)
d.t(368, 170, "STS", 8, INFO, MONO, "start", 600)
d.t(480, 170, "x1", 8, MUTED, MONO, "end", 600)
d.t(424, 190, "Controller Pod", 12, INK, KR, weight=600)
d.t(424, 208, "numExecutors: 0", 11, MUTED, MONO)

d.box(500, 156, 128, 60, PAPER2, INFO, 1.0, 6)
d.t(508, 170, "PVC", 8, INFO, MONO, "start", 600)
d.t(564, 190, "JENKINS_HOME", 12, INK, MONO, weight=600)
d.t(564, 208, "이력 · 영속 파일", 13, MUTED, KR)

d.box(640, 156, 128, 60, PAPER2, INFO, 1.0, 6)
d.t(648, 170, "SVC", 8, INFO, MONO, "start", 600)
d.t(704, 190, "Agent 리스너", 13, INK, KR, weight=600)
d.t(704, 208, "TCP 50000", 11, MUTED, MONO)

d.box(780, 156, 128, 60, PAPER2, INFO, 1.0, 6)
d.t(788, 170, "RBAC", 8, INFO, MONO, "start", 600)
d.t(844, 190, "schedule-agents", 11, INK, MONO, weight=600)
d.t(844, 208, "pods · exec Role", 11, MUTED, MONO)

# ── 5. Zone 2 Boxes: 2 Separate ConfigMaps & Startup Apply (bottom row) ──────
d.box(360, 280, 260, 72, PAPER2, ACC, 1.1, 6)
d.t(372, 296, "CONFIGMAP · DEFAULT", 8, ACC, MONO, "start", 600)
d.t(490, 318, "*-jcasc-config", 12, ACC, MONO, weight=600)
d.t(490, 338, "jcasc-default-config.yaml", 11, INK, MONO)

d.box(360, 364, 260, 72, PAPER2, OK, 1.1, 6)
d.t(372, 380, "CONFIGMAP · SCRIPTS", 8, OK, MONO, "start", 600)
d.t(490, 402, "*-config-<key>", 12, OK, MONO, weight=600)
d.t(490, 422, "<key>.yaml", 11, INK, MONO)

# Controller 기동 적용 (중립 테두리 + 내부 순서 화살표 28px)
d.box(684, 248, 236, 200, PAPER2, RULE, 1.1, 6)
d.t(696, 266, "POD STARTUP", 8, MUTED, MONO, "start", 600)
d.t(802, 286, "Controller 기동 적용", 14, INK, KR, weight=600)

d.box(700, 298, 204, 52, PAPER, RULE, 0.9, 4)
d.t(802, 318, "config-reload-init", 12, INK, MONO, weight=600)
d.t(802, 338, "initContainer · YAML 복사", 13, MUTED, KR)

# 내부 순서 화살표 (기동 전 복사 → 기동 시 주입, 28px)
d.arrow([(802, 350), (802, 378)], MUTED, "ar", 1.3)

d.box(700, 380, 204, 52, PAPER, RULE, 0.9, 4)
d.t(802, 400, "JCasC 플러그인", 13, INK, KR, weight=600)
d.t(802, 420, "설정 객체 주입 · 재적용", 13, MUTED, KR)

# ── 6. Legend ────────────────────────────────────────────────────────────────
d.legend(
    484,
    [
        ("Helm 오브젝트 계층", INFO),
        ("Helm → 기본 JCasC 중첩", ACC),
        ("사용자 configScripts 선언", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.helm-jcasc-boundary.svg"
d.save(str(out_path))
print("saved", out_path)

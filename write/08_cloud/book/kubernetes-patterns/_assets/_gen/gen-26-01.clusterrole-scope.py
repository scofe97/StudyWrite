# 타입 스펙: type-architecture
# 26-01 ClusterRole 재사용과 바인딩별 권한 유효 경계 비교 (원서 Fig 26-4 · Fig 26-5 대조)
# 본문: 하나의 공통 ClusterRole(view-pod)을 test/test-sa에 부여할 때,
#   경로 A(네임스페이스별 RoleBinding)는 지정된 dev-1·dev-2만 허용하고 kube-system을 차단하며,
#   경로 B(ClusterRoleBinding test-sa-crb)는 kube-system과 신규 네임스페이스까지 전 NS pods를 연다.
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 556

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 26-01",
    "ClusterRole 바인딩 방식별 권한 유효 경계",
    "공통 ClusterRole(view-pod)과 test/test-sa 주체를 네임스페이스별 RoleBinding 2개(dev-1·dev-2 각 1개)로 묶었을 때와 "
    "ClusterRoleBinding으로 묶었을 때(전 NS 및 신규 네임스페이스 pods 허용)의 유효 경계를 비교합니다.",
    lead="같은 ClusterRole도 RoleBinding이면 지정 NS에 갇히고, ClusterRoleBinding이면 전 NS에 열립니다",
)

# ── 존 3개 (좌측 공통 입력 + 우측 상하 비교 트랙 2개) ──────────────────────────
d.box(24, 96, 192, 388, PAPER2, RULE, 1.0, 8)
d.t(36, 120, "공통 정의 · 요청 주체", 13, MUTED, KR, "start", 600)

d.box(296, 96, 640, 196, PAPER2, RULE, 1.0, 8)
d.t(308, 120, "경로 A · 네임스페이스별 RoleBinding (권장 · 범위 격리)", 13, OK, KR, "start", 600)

d.box(296, 308, 640, 176, PAPER2, RULE, 1.0, 8)
d.t(308, 332, "경로 B · ClusterRoleBinding (전역 개방 · 관리 전용)", 13, BAD, KR, "start", 600)

# ── 직각 화살표 (노드보다 먼저 그린다) ────────────────────────────────────────
# 실선: 역할 참조 (ClusterRole view-pod) → RB(dev-1), RB(dev-2), CRB
d.arrow([(204, 152), (306, 152)], INFO, "info", 1.5)
d.t(256, 142, "A1", 12, INFO, MONO, "middle", 600)
d.arrow([(228, 152), (228, 232), (306, 232)], INFO, "info", 1.4)
d.arrow([(228, 232), (228, 376), (306, 376)], INFO, "info", 1.4)
d.t(278, 366, "B1", 12, INFO, MONO, "middle", 600)

# 점선: 요청 주체 (SA test/test-sa) → CRB 및 RB(dev-1)·RB(dev-2) (실선 교차부에 호 브리지)
d.arrow([(204, 420), (306, 420)], INFO, "info", 1.4, dash="4 3")
d.t(256, 438, "subjects", 11, INFO, MONO, "middle", 600)
d.path(
    "M 248 420 L 248 384 a 8,8 0 0,0 0,-16 L 248 240 a 8,8 0 0,0 0,-16 L 248 180 L 306 180",
    INFO, 1.3, m="info", dash="4 3",
)
d.arrow([(248, 260), (306, 260)], INFO, "info", 1.3, dash="4 3")

# 경로 A: RB(dev-1) → NS dev-1(y=164), RB(dev-2) → NS dev-2(y=244, dev-1 아래 직행)
d.arrow([(472, 164), (530, 164)], OK, "ok", 1.5)
d.t(501, 152, "A2", 12, OK, MONO, "middle", 600)
d.arrow([(472, 244), (662, 244)], OK, "ok", 1.5)
d.t(501, 232, "A2", 12, OK, MONO, "middle", 600)

# 경로 B: ClusterRoleBinding(x=308..472, cy=400) → dev-1, dev-2, kube-system·신규 NS pods 허용
d.arrow([(472, 400), (530, 400)], BAD, "bad", 1.5)
d.t(501, 388, "B2", 12, BAD, MONO, "middle", 600)
d.arrow([(500, 400), (500, 464), (724, 464), (724, 450)], BAD, "bad", 1.5)
d.arrow([(724, 464), (858, 464), (858, 450)], BAD, "bad", 1.5)


# ── 카드 헬퍼 ────────────────────────────────────────────────────────────────
def card(x, y, w, h, line1, line2, line3, c, focal=False, neutral=False):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.5)
        c1, c2, c3 = ACC, INK, ACC
    elif neutral:
        d.box(x, y, w, h, PAPER, RULE, 1.0, 6)
        c1, c2, c3 = MUTED, MUTED, SOFT
    else:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        c1, c2, c3 = c, INK, MUTED
    cx = x + w // 2
    for idx, (txt, col, dy) in enumerate(((line1, c1, 28), (line2, c2, 54), (line3, c3, 78))):
        is_mono = all(ord(ch) < 128 or ch in '· -/:"[]' for ch in txt)
        if is_mono:
            sz = 11.5 if idx > 0 else 12
        else:
            sz = 13
        wt = 600 if idx == 0 else (600 if (idx == 1 and focal) else 400)
        d.t(cx, y + dy, ddx.fit(txt, sz, w - 12, txt), sz, col, MONO if is_mono else KR, "middle", wt)


def compact_card(x, y, w, h, line1, line2, c, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.5)
        c1, c2 = ACC, INK
    else:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        c1, c2 = c, INK
    cx = x + w // 2
    is_m1 = all(ord(ch) < 128 or ch in '· -/:"[]()' for ch in line1)
    is_m2 = all(ord(ch) < 128 or ch in '· -/:"[]()' for ch in line2)
    s1 = 11.5 if is_m1 else 13
    s2 = 11.5 if is_m2 else 13
    d.t(cx, y + 25, ddx.fit(line1, s1, w - 12, line1), s1, c1, MONO if is_m1 else KR, "middle", 600)
    d.t(cx, y + 48, ddx.fit(line2, s2, w - 12, line2), s2, c2, MONO if is_m2 else KR, "middle", 400)


# 좌측 공통 정의·주체 카드
card(36, 132, 168, 88, "ClusterRole", "view-pod", "pods: get · list", INFO)
card(36, 356, 168, 88, "시작: Pod 조회", "SA: test/test-sa", "list pods 호출", INFO)

# 경로 A 카드 (RoleBinding 2개 분리: dev-1·dev-2)
compact_card(308, 132, 164, 64, "RoleBinding (dev-1)", "roleRef: view-pod", ACC, focal=True)
compact_card(308, 212, 164, 64, "RoleBinding (dev-2)", "roleRef: view-pod", ACC, focal=True)
compact_card(532, 132, 120, 64, "NS: dev-1", "Pods 허용", OK)
compact_card(664, 212, 120, 64, "NS: dev-2", "Pods 허용", OK)
d.box(796, 132, 124, 144, PAPER, RULE, 1.0, 6)
d.t(858, 180, ddx.fit("kube-system", 12, 112, "ks1"), 12, MUTED, MONO, "middle", 600)
d.t(858, 208, ddx.fit("403 차단", 13, 112, "ks2"), 13, MUTED, KR, "middle", 400)
d.t(858, 232, ddx.fit("바인딩 없음", 13, 112, "ks3"), 13, SOFT, KR, "middle", 400)

# 경로 B 카드 (y=352..448)
card(308, 352, 164, 96, "ClusterRoleBinding", "test-sa-crb", "metadata.ns 무시", BAD)
card(532, 352, 120, 96, "NS: dev-1", "Pods 허용", "전역 적용", BAD)
card(664, 352, 120, 96, "NS: dev-2", "Pods 허용", "전역 적용", BAD)
card(796, 352, 124, 96, "kube-system 등", "전 NS pods 허용", "신규 NS 포함", BAD)

# ── 범례 (색상 4종 + 선종류 2종) ──────────────────────────────────────────────
LEG_Y = 508
d.legend(
    LEG_Y,
    [
        ("공통 정의·주체", INFO),
        ("범위 격리", ACC),
        ("지정 NS 허용", OK),
        ("전역 개방 위험", BAD),
    ],
)
# 선 종류 범례 (실선 = 역할 참조, 점선 = 요청 주체)
d.line(638, LEG_Y + 18, 666, LEG_Y + 18, INFO, 1.5)
d.t(674, LEG_Y + 22, "실선: 역할 참조", 13, MUTED, KR, "start")
d.line(782, LEG_Y + 18, 810, LEG_Y + 18, INFO, 1.4, "4 3")
d.t(818, LEG_Y + 22, "점선: 요청 주체", 13, MUTED, KR, "start")

d.save("26-01.clusterrole-scope.svg")
print("ok gen-26-01.clusterrole-scope", W, H)

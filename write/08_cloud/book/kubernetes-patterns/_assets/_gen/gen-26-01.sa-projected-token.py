# 타입 스펙: type-architecture
# 26-01 ServiceAccount 투사 토큰 주입과 자동 마운트 차단 (원서 Ex 26-2~26-4 기반)
# 본문: 컨트롤 플레인의 SA 어드미션 검사와 TokenRequest API를 거쳐, API 호출 Pod에는 kubelet이 만료·audience
#   바인딩 JWT를 kube-api-access-* projected volume으로 마운트하고, 일반 앱 Pod는 automountServiceAccountToken: false로
#   토큰 볼륨 주입과 탈취 경로를 차단한다.
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 544

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 26-01",
    "ServiceAccount 투사 토큰 주입과 자동 마운트 차단",
    "컨트롤 플레인(SA 어드미션 검사·TokenRequest API)과 워커 노드(kubelet·Pod) 사이에서 "
    "투사 볼륨 마운트 경로(A, kubelet이 TokenRequest를 호출·수신)와 automountServiceAccountToken: false 차단 경로(B)를 비교합니다.",
    lead="경로 A는 kubelet이 만료·대상 제한 JWT를 받아 투사하고, 경로 B는 일반 앱에서 토큰 마운트를 차단합니다",
)

# ── 신뢰 경계 존 2개 (z-order: zones → arrows → nodes) ────────────────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 96, 364, 376
Z2_X, Z2_Y, Z2_W, Z2_H = 468, 96, 468, 376

d.box(Z1_X, Z1_Y, Z1_W, Z1_H, PAPER2, RULE, 1.0, 8)
d.t(Z1_X + 12, Z1_Y + 24, "컨트롤 플레인 · API·어드미션", 13, MUTED, KR, "start", 600)

d.box(Z2_X, Z2_Y, Z2_W, Z2_H, PAPER2, RULE, 1.0, 8)
d.t(Z2_X + 12, Z2_Y + 24, "워커 노드 · Pod 런타임 비교", 13, MUTED, KR, "start", 600)

# 공통 시작 트리거 헤더 (경로 A·B 공통)
d.o.append(
    f'<rect x="52" y="128" width="324" height="28" rx="4" '
    f'fill="{INFO}14" stroke="{INFO}" stroke-width="0.9"/>'
)
d.t(214, 147, "시작: Pod 기동 요청 (경로 A · B 공통)", 13, INFO, KR, "middle", 600)

# 트랙 헤더 및 중앙 점선 구분선
d.t(52, 178, "경로 A · API 호출 Pod", 13, INFO, KR, "start", 600)
d.t(480, 178, "투사 볼륨 마운트", 13, INFO, KR, "start", 600)
d.line(36, 316, 376, 316, RULE, 0.9, "6 4")
d.line(480, 316, 924, 316, RULE, 0.9, "6 4")
d.t(52, 340, "경로 B · 일반 앱 Pod", 13, WARN, KR, "start", 600)
d.t(480, 340, "automountServiceAccountToken: false", 12, OK, MONO, "start", 600)

# ── 직각 화살표 (노드보다 먼저 그린다) ────────────────────────────────────────
AY = 240
BY = 404

# 공통 시작 → 경로 A / 경로 B 분기 버스 (x=36 수직 트렁크)
d.line(52, 142, 36, 142, INFO, 1.4)
d.line(36, 142, 36, BY, INFO, 1.4)
d.arrow([(36, AY), (50, AY)], INFO, "info", 1.4)
d.arrow([(36, BY), (50, BY)], WARN, "warn", 1.4)

# Track A: A1(어드미션 → apiserver) · A2(kubelet → apiserver TokenRequest pull / JWT 응답) · A3 · A4
d.arrow([(196, AY), (222, AY)], INFO, "info", 1.5)
d.t(209, AY - 12, "A1", 12, INFO, MONO, "middle", 600)

# A2: kubelet이 kube-apiserver의 TokenRequest API를 직접 호출(좌향)하고 JWT를 수신(우향)
d.arrow([(478, 224), (378, 224)], INFO, "info", 1.5)
d.t(428, 198, "A2", 11, INFO, MONO, "middle", 600)
d.t(428, 214, "TokenRequest", 11, INFO, MONO, "middle", 600)
d.arrow([(378, 258), (478, 258)], INFO, "info", 1.5, dash="4 3")
d.t(428, 276, "JWT 발급 응답", 11, INFO, KR, "middle", 600)

d.arrow([(592, AY), (614, AY)], ACC, "acc", 1.5)
d.t(603, AY - 12, "A3", 12, ACC, MONO, "middle", 600)

d.arrow([(778, AY), (800, AY)], ACC, "acc", 1.5)
d.t(789, AY - 12, "A4", 12, ACC, MONO, "middle", 600)

# Track B: B1(SA → 컨트롤 플레인 SA 어드미션) · B2(어드미션 → 워커 Pod) · B3(Pod → 격리 결과)
d.arrow([(196, BY), (222, BY)], WARN, "warn", 1.5)
d.t(209, BY - 12, "B1", 12, WARN, MONO, "middle", 600)

d.arrow([(376, BY), (478, BY)], OK, "ok", 1.5)
d.t(428, BY - 12, "B2 주입 생략", 11, OK, KR, "middle", 600)

d.arrow([(680, BY), (722, BY)], OK, "ok", 1.5)
d.t(701, BY - 12, "B3", 12, OK, MONO, "middle", 600)


# ── 카드 헬퍼 ────────────────────────────────────────────────────────────────
def card(x, y, w, h, title, sub1, sub2, c, focal=False, neutral=False):
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.5)
        tc, s1c, s2c = ACC, INK, ACC
    elif neutral:
        d.box(x, y, w, h, PAPER, RULE, 1.0, 6)
        tc, s1c, s2c = INK, MUTED, MUTED
    else:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        tc, s1c, s2c = c, INK, MUTED
    cx = x + w // 2
    tfam = MONO if all(ord(ch) < 128 or ch in "· -*" for ch in title) else KR
    tsz = 11 if (tfam == MONO and len(title) > 15) else (12 if tfam == MONO else 13)
    d.t(cx, y + 28, ddx.fit(title, tsz, w - 10, title), tsz, tc, tfam, "middle", 600)

    fam1 = MONO if all(ord(ch) < 128 or ch in "· -./:*()" for ch in sub1) else KR
    sz1 = 10.5 if (fam1 == MONO and len(sub1) > 21) else (11 if fam1 == MONO else 13)
    d.t(cx, y + 54, ddx.fit(sub1, sz1, w - 10, sub1), sz1, s1c, fam1, "middle")

    fam2 = MONO if all(ord(ch) < 128 or ch in "· -./:*" for ch in sub2) else KR
    sz2 = 11 if fam2 == MONO else (12 if len(sub2) > 10 else 13)
    d.t(cx, y + 78, ddx.fit(sub2, sz2, w - 10, sub2), sz2, s2c, fam2, "middle")


# Zone 1 Track A (컨트롤 플레인 · y=192..288)
card(52, 192, 144, 96, "SA 어드미션 검사", "기본값 true", "투사 볼륨 명세 주입", INFO)
card(224, 192, 152, 96, "kube-apiserver", "TokenRequest API", "만료·aud 바인딩 JWT", INFO)

# Zone 2 Track A (워커 노드 · y=192..288)
card(480, 192, 112, 96, "kubelet", "토큰 발급·갱신", "80%·24h 회전", INFO)
card(616, 192, 162, 96, "kube-api-access-*", "token·ca.crt·namespace", "기본 3607s · 최대 1년", ACC, focal=True)
card(802, 192, 122, 96, "Pod (전용 SA)", "controller", "readOnly 마운트", INFO, neutral=True)

# Zone 1 Track B (컨트롤 플레인 · y=356..452)
card(52, 356, 144, 96, "ServiceAccount", "random-sa (default)", "automount: false", WARN)
card(224, 356, 152, 96, "SA 어드미션 검사", "Pod 우선 > SA 설정", "볼륨 주입 생략", WARN)

# Zone 2 Track B (워커 노드 · y=356..452)
card(480, 356, 200, 96, "Pod · random", "토큰 볼륨 미생성", "serviceaccount/ 부재", OK)
card(724, 356, 200, 96, "침해 격리", "SA 토큰 인증 차단", "API 권한 탈취 방지", OK)

# ── 범례 ─────────────────────────────────────────────────────────────────────
LEG_Y = 496
d.legend(
    LEG_Y,
    [
        ("토큰 발급·갱신", INFO),
        ("투사 볼륨", ACC),
        ("자동 마운트 차단", WARN),
        ("탈취 경로 차단", OK),
    ],
)

d.save("26-01.sa-projected-token.svg")
print("ok gen-26-01.sa-projected-token", W, H)

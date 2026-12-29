# 타입 스펙: type-architecture
# 25-01 평문 시크릿이 남는 자리를 지우는 길 — 신뢰 경계와 두 해법 축 비교
# 본문: Git 저장소·외부 KMS/SMS·Kubernetes 클러스터(API/etcd·Pod 런타임) 경계 위에서
#   외부 암호화·동기화 계열(K8s Secret 생성)과 중앙 SMS 직접 주입 계열(K8s Secret 우회·tmpfs 직결)의
#   평문 잔존 구간과 신뢰 경계를 대조한다.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 532

d = D(W, H, "KUBERNETES PATTERNS · 25-01",
      "시크릿 평문 잔존 경계와 두 해법 축",
      "클러스터 외부(Git·CI/CLI·KMS/SMS)와 Kubernetes 클러스터 경계 위에서 K8s Secret 생성 계열과 CSI·사이드카 우회 계열의 평문 존재 구간을 대조합니다.",
      lead="경로 A는 클러스터에 K8s Secret을 남기고, 경로 B는 외부 SMS에서 Pod tmpfs로 직접 주입합니다")

# ── 신뢰 경계 존 (2 flat zones — z-order: zones → arrows → nodes) ────────────
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 92, 212, 368
Z2_X, Z2_Y, Z2_W, Z2_H = 316, 92, 620, 368

d.box(Z1_X, Z1_Y, Z1_W, Z1_H, PAPER2, RULE, 1.0, 8)
d.t(Z1_X + 12, Z1_Y + 22, "외부 · Git / CI / SMS", 13, MUTED, KR, "start", 600)

d.box(Z2_X, Z2_Y, Z2_W, Z2_H, PAPER2, RULE, 1.0, 8)
d.t(Z2_X + 14, Z2_Y + 22, "Kubernetes 클러스터 (API · etcd · Pod 런타임)", 13, MUTED, KR, "start", 600)

# 트랙 구분선 및 트랙 라벨 (Zone 2 내부)
d.line(Z2_X + 16, 324, Z2_X + Z2_W - 16, 324, RULE, 0.9, "6 4")
d.t(332, 134, "경로 A · 외부 암호화·동기화 (K8s Secret 생성)", 13, BAD, KR, "start", 600)
d.t(332, 348, "경로 B · 중앙 SMS 직접 주입 (K8s Secret 우회)", 13, OK, KR, "start", 600)

# 시작 트리거 (Zone 1 Git 카드 위, S1 화살표 오른쪽 여백)
d.t(224, 236, "시작: Git 선언", 13, INFO, KR, "end", 600)

# ── 직각 화살표 (노드보다 먼저 그린다) ────────────────────────────────────────
# A1: Git 저장소 → 복호화·동기화 (Sealed Secrets · ESO)
d.path("M 224 276 H 268 Q 272 276 272 272 V 230 Q 272 226 276 226 H 330",
       INFO, 1.5, m="info")
d.t(300, 216, "A1", 12, INFO, MONO, "middle", 600)

# A2: 외부 KMS·SMS → 복호화·동기화 (ESO 조회, 점선 직각 엘보)
d.path("M 224 384 H 288 Q 292 384 292 380 V 268 Q 292 264 296 264 H 330",
       INFO, 1.3, m="info", dash="4 3")
d.t(276, 372, "A2 ESO 조회", 13, INFO, KR, "middle", 600)

# A3: 복호화·동기화 → etcd·K8s Secret
d.arrow([(496, 242), (550, 242)], BAD, "bad", 1.5)
d.t(523, 230, "A3", 12, BAD, MONO, "middle", 600)

# A4: etcd·K8s Secret → Pod 파일 볼륨
d.arrow([(716, 242), (762, 242)], MUTED, "ar", 1.4)
d.t(739, 230, "A4", 12, MUTED, MONO, "middle", 600)

# S1: Git 저장소 → CI·CLI 복호화 (클러스터 외부 SOPS 분기)
d.arrow([(68, 248), (68, 206)], INFO, "info", 1.4)
d.t(78, 232, "S1", 12, INFO, MONO, "start", 600)

# S2: CI·CLI 복호화 → etcd·K8s Secret (클러스터 외부에서 API 적용)
d.path("M 224 162 H 630 Q 634 162 634 166 V 194", INFO, 1.5, m="info")
d.t(440, 154, "S2  sops --decrypt API 적용", 13, INFO, KR, "middle", 600)

# B1: 외부 KMS·SMS → CSI Driver·Agent
d.arrow([(224, 416), (330, 416)], OK, "ok", 1.5)
d.t(276, 404, "B1", 12, OK, MONO, "middle", 600)

# B2: CSI Driver·Agent → Pod tmpfs 볼륨 (etcd·K8s Secret 우회)
d.arrow([(496, 408), (762, 408)], ACC, "acc", 1.6)
d.t(629, 394, "B2  etcd · K8s Secret 우회", 13, ACC, KR, "middle", 600)
d.t(629, 428, "클러스터 영속 저장 없음", 13, MUTED, KR, "middle")

# ── 노드 카드 ────────────────────────────────────────────────────────────────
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
    t_sz = 13 if all(ord(ch) < 128 or ch in "· " for ch in title) else 14
    y_t = y + 24 if h <= 80 else y + 28
    y_s1 = y + 46 if h <= 80 else y + 52
    y_s2 = y + 66 if h <= 80 else y + 74
    d.t(cx, y_t, ddx.fit(title, t_sz, w - 12, title), t_sz, tc, KR, "middle", 600)
    fam1 = MONO if all(ord(ch) < 128 or ch in "· " for ch in sub1) else KR
    sz1 = 11 if fam1 == MONO else 13
    d.t(cx, y_s1, ddx.fit(sub1, sz1, w - 12, sub1), sz1, s1c, fam1, "middle")
    fam2 = MONO if all(ord(ch) < 128 or ch in "· -/" for ch in sub2) else KR
    sz2 = 11 if fam2 == MONO else 13
    d.t(cx, y_s2, ddx.fit(sub2, sz2, w - 12, sub2), sz2, s2c, fam2, "middle")

# Zone 1 노드 (클러스터 외부: CI·CLI/로컬 age 와 외부 KMS·SMS 분리)
card(36, 128, 188, 76, "CI · CLI 복호화", "sops --decrypt", "로컬 age · KMS 호출", INFO)
card(36, 248, 188, 76, "Git 저장소", "암호문 · 참조 YAML", "Sealed · ESO · SOPS", INFO)
card(36, 364, 188, 80, "외부 KMS · SMS", "원본 · 키 래핑 API", "Vault · AWS SM · KMS", OK)

# Zone 2 Track A 노드 (y=196..288)
card(332, 196, 164, 92, "복호화 · 동기화", "Controller · ESO", "Sealed · ESO 전용", INFO)
card(552, 196, 164, 92, "etcd · K8s Secret", "Base64 객체 생성", "RBAC · etcd 통제", BAD)
card(764, 196, 156, 92, "Pod 파일 볼륨", "Secret 볼륨 마운트", "파일 경로로 소비", MUTED, neutral=True)

# Zone 2 Track B 노드 (y=368..448)
card(332, 368, 164, 80, "CSI Driver · Agent", "SA JWT 인증 조회", "온디맨드 · 주기 회전", OK)
card(764, 368, 156, 80, "Pod tmpfs 볼륨", "메모리 직접 마운트", "secretObjects 제외", ACC, focal=True)

# ── 범례 ────────────────────────────────────────────────────────────────────
LEG_Y = 480
d.legend(LEG_Y, [
    ("외부 선언·복호화", INFO),
    ("K8s Secret 잔존", BAD),
    ("중앙 SMS 직결", OK),
    ("tmpfs 우회 주입", ACC),
])

d.save("25-01.secure-configuration.svg")
print("ok gen-25-01.secure-configuration")

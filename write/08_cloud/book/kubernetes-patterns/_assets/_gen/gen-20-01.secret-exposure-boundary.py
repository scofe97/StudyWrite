# 타입 스펙: type-architecture
# 20-01 §3 Secret 보안 경계 — Git 평문 위험, API Server/etcd 저장 암호화, 노드 tmpfs 격리,
#   동일 네임스페이스 pods create 권한 우회 탈취 경로(직접 마운트·고권한 SA 지정)와 외부 시크릿 대안.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 524
d = D(W, H, "KUBERNETES PATTERNS · 20-01",
      "Secret 전달 경로와 노출 경계",
      "Git 매니페스트의 Base64 평문 위험, Control Plane의 API Server와 etcd 저장 암호화 경계, "
      "Worker Node kubelet의 tmpfs 마운트, 동일 Namespace의 pods create 권한 우회(직접 마운트·SA 지정)와 Secure Configuration 대안 도식.",
      lead="Base64는 평문과 같으며, tmpfs·etcd 암호화 뒤에도 pods create 권한 우회가 잔여 위험으로 남습니다")

# ── 시작 트리거 ──────────────────────────────────────────────────────────────
d.t(24, 100, "시작: Secret 매니페스트 적용", 13, BAD, KR, "start", 600)

# ── 신뢰 구획 분리 (z-order: zones -> arrows -> nodes) ────────────────────────
# 좌측: 클러스터 외부 · Git (x=24..232)
# 중앙 상단: Control Plane (x=320..548, y=112..252)
# 중앙 하단: Namespace RBAC 경계 (x=320..548, y=304..448) — 52px 간격으로 경계 분리
# 우측: Worker Node · kubelet (x=660..936, 중앙 복도 112px 확보)
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 112, 208, 336
Z2A_X, Z2A_Y, Z2A_W, Z2A_H = 320, 112, 228, 140
Z2B_X, Z2B_Y, Z2B_W, Z2B_H = 320, 304, 228, 144
Z3_X, Z3_Y, Z3_W, Z3_H = 660, 112, 276, 336

for zx, zy, zw, zh, zlab in (
    (Z1_X, Z1_Y, Z1_W, Z1_H, "클러스터 외부 · Git"),
    (Z2A_X, Z2A_Y, Z2A_W, Z2A_H, "Control Plane"),
    (Z2B_X, Z2B_Y, Z2B_W, Z2B_H, "Namespace RBAC 경계"),
    (Z3_X, Z3_Y, Z3_W, Z3_H, "Worker Node · kubelet"),
):
    d.box(zx, zy, zw, zh, PAPER2, RULE, 0.9, 8)
    d.t(zx + 12, zy + 22, zlab, 13, MUTED, KR, "start", 600)

# ── 노드 좌표 (4의 배수) ─────────────────────────────────────────────────────
G_X, G_Y, G_W, G_H = 36, 148, 184, 92
C25_X, C25_Y, C25_W, C25_H = 36, 340, 184, 92

API_X, API_Y, API_W, API_H = 332, 148, 204, 92
ATK_X, ATK_Y, ATK_W, ATK_H = 332, 340, 204, 92

KBL_X, KBL_Y, KBL_W, KBL_H = 672, 148, 252, 92
POD_X, POD_Y, POD_W, POD_H = 672, 340, 252, 92

# ── 직각 번호 화살표 ─────────────────────────────────────────────────────────
TOP_CY = G_Y + G_H // 2                # 194
BOT_CY = C25_Y + C25_H // 2            # 386
MID_Y = (Z2A_Y + Z2A_H + Z2B_Y) // 2 + 4  # 282

# 1: Git -> API Server / etcd (복도 x=232..320, 중심 276)
d.arrow([(G_X + G_W, TOP_CY), (API_X - 4, TOP_CY)], BAD, "bad", 1.5)
d.t(276, TOP_CY - 26, "1 Base64", 12, BAD, KR, "middle", 600)
d.t(276, TOP_CY - 10, "평문 적용", 12, BAD, KR, "middle", 600)

# 2: API Server -> kubelet (복도 x=548..660, 중심 604)
d.arrow([(API_X + API_W, TOP_CY), (KBL_X - 4, TOP_CY)], OK, "ok", 1.5)
d.t(604, TOP_CY - 12, "2 필요 노드", 13, OK, KR, "middle", 600)

# 3: kubelet -> 대상 Pod
V3_X = KBL_X + 76
d.arrow([(V3_X, KBL_Y + KBL_H), (V3_X, POD_Y - 4)], OK, "ok", 1.5)
d.t(V3_X + 12, 294, "3 tmpfs 디코딩", 13, OK, KR, "start", 600)

# 4 (위협): pods create 권한자 -> API Server (경계 통과 요청, 52px 오픈 갭 중앙에 라벨 배치)
V4_X = API_X + 44
d.arrow([(V4_X, ATK_Y), (V4_X, API_Y + API_H + 4)], ACC, "acc", 1.6)
d.t(V4_X + 12, MID_Y, "4 위협: 마운트 · SA 지정", 12, ACC, KR, "start", 600)

# 4 결과 (점선): 새 Pod 마운트로 Secret 노출되는 귀결 (복도 x=548..660, 중심 604)
d.arrow([(ATK_X + ATK_W, BOT_CY), (POD_X - 4, BOT_CY)], ACC, "acc", 1.4, dash="4 3")
d.t(604, BOT_CY - 12, "새 Pod 노출", 12, ACC, KR, "middle", 600)

# 대안 (점선): Git -> 외부 시크릿 (Secure Configuration)
V5_X = G_X + 44
d.arrow([(V5_X, G_Y + G_H), (V5_X, C25_Y - 4)], INFO, "info", 1.4, dash="4 3")
d.t(V5_X + 12, 294, "대안: 외부 시크릿", 12, INFO, KR, "start", 600)

# ── 노드 렌더링 ──────────────────────────────────────────────────────────────
G_CX = G_X + G_W // 2
API_CX = API_X + API_W // 2
KBL_CX = KBL_X + KBL_W // 2

# Git · 매니페스트
d.tone(G_X, G_Y, G_W, G_H, BAD, 6, "12", 1.2)
d.t(G_CX, G_Y + 26, "Git · 매니페스트", 13, BAD, KR, "middle", 600)
d.t(G_CX, G_Y + 48, "cm9sYW5k (= roland)", 11, INK, MONO, "middle")
d.t(G_CX, G_Y + 72, "Base64 = 평문 노출", 13, MUTED, KR, "middle")

# 외부 시크릿 대안 (Secure Configuration)
d.tone(C25_X, C25_Y, C25_W, C25_H, INFO, 6, "10", 1.1)
d.t(G_CX, C25_Y + 26, "Secure Configuration", 13, INFO, KR, "middle", 600)
d.t(G_CX, C25_Y + 48, "ESO · Sealed · CSI", 11, INK, MONO, "middle")
d.t(G_CX, C25_Y + 72, "Git 평문 저장 차단", 13, MUTED, KR, "middle")

# API Server · etcd
d.tone(API_X, API_Y, API_W, API_H, WARN, 6, "12", 1.2)
d.t(API_CX, API_Y + 26, "API Server · etcd", 13, WARN, KR, "middle", 600)
d.t(API_CX, API_Y + 48, "EncryptionConfiguration", 11, INK, MONO, "middle")
d.t(API_CX, API_Y + 72, "미설정 시 etcd 평문 저장", 13, MUTED, KR, "middle")

# pods create 권한자 (강조 지점)
d.tone(ATK_X, ATK_Y, ATK_W, ATK_H, ACC, 6, "14", 1.4)
d.t(API_CX, ATK_Y + 26, "pods create 권한자", 13, ACC, KR, "middle", 600)
d.t(API_CX, ATK_Y + 48, "직접 마운트 · SA 지정", 12, INK, KR, "middle")
d.t(API_CX, ATK_Y + 72, "secrets 조회 차단 우회", 13, MUTED, KR, "middle")

# kubelet
d.tone(KBL_X, KBL_Y, KBL_W, KBL_H, OK, 6, "12", 1.2)
d.t(KBL_CX, KBL_Y + 26, "kubelet · tmpfs", 13, OK, KR, "middle", 600)
d.t(KBL_CX, KBL_Y + 48, "볼륨 마운트: 디스크 미기록", 12, INK, KR, "middle")
d.t(KBL_CX, KBL_Y + 72, "Pod 삭제 시 제거", 13, MUTED, KR, "middle")

# 대상 Pod · 새 Pod
d.tone(POD_X, POD_Y, POD_W, POD_H, OK, 6, "10", 1.1)
d.t(KBL_CX, POD_Y + 26, "Secret 볼륨 · 새 Pod 포함", 13, INK, KR, "middle", 600)
d.t(KBL_CX, POD_Y + 48, "tmpfs · mode: 0400", 11, OK, MONO, "middle")
d.t(KBL_CX, POD_Y + 72, "마운트 시 평문 노출", 13, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────────
LEG_Y = 472
d.legend(LEG_Y, [
    ("평문 위험", BAD),
    ("저장 경계", WARN),
    ("tmpfs 격리", OK),
    ("권한 우회", ACC),
    ("외부 위임", INFO),
])

d.save("20-01.secret-exposure-boundary.svg")
print("ok gen-20-01.secret-exposure-boundary")

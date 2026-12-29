# 타입 스펙: type-data-flow
# 20-01 흐름 뼈대 — ConfigMap·Secret 설정 키가 환경변수와 볼륨 두 경로로 Pod에 전달·갱신되는 흐름
# 본문: random-generator-config(ConfigMap)와 random-config(Secret, 가변 리소스 전제)의 값이
#   1) env(configMapKeyRef · secretKeyRef)와 envFrom(configMapRef · prefix: CONFIG_)으로 프로세스 기동 시 고정되거나
#   2) volumes(items · mode: 0400)와 volumeMounts(/config, Secret은 tmpfs)로 투영되어 kubelet 주기 동기화로
#      ..data 심볼릭 링크가 원자적으로 교체된다(단, subPath 마운트는 inode 고정으로 자동 갱신에서 제외).
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 488
d = D(W, H, "KUBERNETES PATTERNS · 20-01",
      "ConfigMap·Secret 설정이 Pod에 닿는 두 경로",
      "ConfigMap(random-generator-config)과 Secret(random-config)이 환경변수 기동 고정 경로와 "
      "볼륨 마운트 주기 동기화 경로로 Pod에 전달되는 데이터 흐름도. subPath는 inode 고정으로 자동 갱신에서 제외된다.",
      lead="환경변수는 프로세스 기동 시 고정되고, 볼륨 마운트는 kubelet이 심볼릭 링크를 교체해 주기 동기화합니다")

# ── 시작 트리거 ──────────────────────────────────────────────────────────────
d.t(24, 100, "시작: ConfigMap · Secret 등록", 13, INFO, KR, "start", 600)

# ── 실행 계층 구획 (z-order: zones -> arrows -> nodes) ───────────────────────
# 구획 1: API Server · etcd (x=24..244)
Z1_X, Z1_Y, Z1_W, Z1_H = 24, 112, 220, 304
d.box(Z1_X, Z1_Y, Z1_W, Z1_H, PAPER2, RULE, 0.9, 8)
d.t(Z1_X + 12, Z1_Y + 22, "API Server · etcd", 13, MUTED, KR, "start", 600)

# 구획 2: Pod 런타임 경계 (x=320..936, 구획 사이 복도 76px 확보)
Z2_X, Z2_Y, Z2_W, Z2_H = 320, 112, 616, 304
d.box(Z2_X, Z2_Y, Z2_W, Z2_H, PAPER2, RULE, 0.9, 8)
d.t(Z2_X + 12, Z2_Y + 22, "Pod · random-generator (노드 kubelet 주입)", 13, MUTED, KR, "start", 600)

# ── 노드 좌표 산출 (4의 배수) ────────────────────────────────────────────────
# 좌측 저장소 노드
CM_X, CM_Y, CM_W, CM_H = 36, 148, 196, 96
SC_X, SC_Y, SC_W, SC_H = 36, 280, 196, 96

# 우측 상단 트랙 (환경변수 경로, 중앙 복도 x=572..684 = 112px)
A1_X, A1_Y, A1_W, A1_H = 332, 148, 240, 88
A2_X, A2_Y, A2_W, A2_H = 684, 148, 240, 88

# 우측 하단 트랙 (볼륨 마운트 경로)
B1_X, B1_Y, B1_W, B1_H = 332, 268, 240, 96
B2_X, B2_Y, B2_W, B2_H = 684, 256, 240, 76
B3_X, B3_Y, B3_W, B3_H = 684, 348, 240, 52

# ── 화살표 (직각 분배 버스, 대각선 없음) ─────────────────────────────────────
BUS_X = 256
A_CY = A1_Y + A1_H // 2        # 192
B1_CY = B1_Y + B1_H // 2       # 316

# 저장소 -> 중앙 분배 버스
d.path(f"M {CM_X + CM_W} {A_CY} L {BUS_X} {A_CY}", INFO, 1.4)
d.path(f"M {SC_X + SC_W} {B1_CY} L {BUS_X} {B1_CY}", WARN, 1.4)
d.line(BUS_X, A_CY, BUS_X, B1_CY, MUTED, 1.4)

# 1: 버스 -> env/envFrom (라벨은 Z1..Z2 사이 복도 x=292에 배치해 구획 변 비접촉)
d.arrow([(BUS_X, A_CY), (A1_X - 4, A_CY)], MUTED, "ar", 1.5)
d.t(292, A_CY - 12, "1 env", 13, MUTED, KR, "middle", 600)

# 2: env/envFrom -> 프로세스 환경 블록 (복도 x=572..684, 중심 628)
d.arrow([(A1_X + A1_W, A_CY), (A2_X - 4, A_CY)], MUTED, "ar", 1.5)
d.t(628, A_CY - 12, "2 기동 고정", 13, MUTED, KR, "middle", 600)

# 3: 버스 -> volumes/volumeMounts (라벨은 복도 x=288에 배치)
d.arrow([(BUS_X, B1_CY), (B1_X - 4, B1_CY)], OK, "ok", 1.5)
d.t(288, B1_CY - 12, "3 볼륨", 13, OK, KR, "middle", 600)

# 4a: volumes/volumeMounts -> 심볼릭 링크 주기 동기화 (focal, 복도 중심 628)
B2_CY = B2_Y + B2_H // 2       # 294
d.arrow([(B1_X + B1_W, B2_CY), (B2_X - 4, B2_CY)], ACC, "acc", 1.6)
d.t(628, B2_CY - 12, "4a 주기 동기화", 13, ACC, KR, "middle", 600)

# 4b: volumes/volumeMounts -> subPath 제외 (직각 하강, 라벨은 수평선 아래 배치)
B3_CY = B3_Y + B3_H // 2       # 374
TURN_X = 600
d.arrow([(B1_X + B1_W, 344), (TURN_X, 344), (TURN_X, B3_CY), (B3_X - 4, B3_CY)], BAD, "bad", 1.4, dash="4 3")
d.t(628, B3_CY + 18, "4b subPath", 12, BAD, MONO, "middle", 600)

# ── 노드 렌더링 ──────────────────────────────────────────────────────────────
# ConfigMap
d.tone(CM_X, CM_Y, CM_W, CM_H, INFO, 6, "12", 1.2)
d.t(CM_X + CM_W // 2, CM_Y + 28, "ConfigMap", 14, INFO, MONO, "middle", 600)
d.t(CM_X + CM_W // 2, CM_Y + 52, "random-generator-config", 11, INK, MONO, "middle")
d.t(CM_X + CM_W // 2, CM_Y + 76, "PATTERN · SEED · properties", 11, MUTED, MONO, "middle")

# Secret (Base64 평문 인코딩 — 가변 리소스 전제는 4a 동기화 노드로 이동)
d.tone(SC_X, SC_Y, SC_W, SC_H, WARN, 6, "12", 1.2)
d.t(SC_X + SC_W // 2, SC_Y + 28, "Secret", 14, WARN, MONO, "middle", 600)
d.t(SC_X + SC_W // 2, SC_Y + 52, "random-config", 11, INK, MONO, "middle")
d.t(SC_X + SC_W // 2, SC_Y + 76, "Base64 평문 인코딩", 12, MUTED, KR, "middle")

# Track A-1: env / envFrom
d.tone(A1_X, A1_Y, A1_W, A1_H, MUTED, 6, "10", 1.1)
d.t(A1_X + A1_W // 2, A1_Y + 26, "env · envFrom 주입", 13, INK, KR, "middle", 600)
d.t(A1_X + A1_W // 2, A1_Y + 48, "configMapKeyRef · secretKeyRef", 11, INK, MONO, "middle")
d.t(A1_X + A1_W // 2, A1_Y + 68, "envFrom: prefix: CONFIG_", 11, MUTED, MONO, "middle")

# Track A-2: 프로세스 환경 블록
d.tone(A2_X, A2_Y, A2_W, A2_H, MUTED, 6, "10", 1.1)
d.t(A2_X + A2_W // 2, A2_Y + 26, "프로세스 환경 블록", 13, INK, KR, "middle", 600)
d.t(A2_X + A2_W // 2, A2_Y + 48, "CONFIG_PATTERN · CONFIG_SEED", 11, INK, MONO, "middle")
d.t(A2_X + A2_W // 2, A2_Y + 68, "ConfigMap 예시 · 재기동 필요", 12, MUTED, KR, "middle")

# Track B-1: volumes / volumeMounts
d.tone(B1_X, B1_Y, B1_W, B1_H, OK, 6, "10", 1.1)
d.t(B1_X + B1_W // 2, B1_Y + 26, "volumes · volumeMounts", 13, OK, KR, "middle", 600)
d.t(B1_X + B1_W // 2, B1_Y + 50, "items · mode: 0400", 11, INK, MONO, "middle")
d.t(B1_X + B1_W // 2, B1_Y + 74, "/config · Secret은 tmpfs", 12, MUTED, KR, "middle")

# Track B-2: ..data 심볼릭 링크 교체 (강조 지점)
d.tone(B2_X, B2_Y, B2_W, B2_H, ACC, 6, "14", 1.4)
d.t(B2_X + B2_W // 2, B2_Y + 24, "..data 심볼릭 링크 교체", 13, ACC, KR, "middle", 600)
d.t(B2_X + B2_W // 2, B2_Y + 44, "spring/myapp.properties", 11, INK, MONO, "middle")
d.t(B2_X + B2_W // 2, B2_Y + 64, "가변 리소스 전제 · 원자적 갱신", 12, MUTED, KR, "middle")

# Track B-3: subPath 제외
d.tone(B3_X, B3_Y, B3_W, B3_H, BAD, 6, "10", 1.1)
d.t(B3_X + B3_W // 2, B3_Y + 22, "subPath 단일 파일 마운트", 13, BAD, KR, "middle", 600)
d.t(B3_X + B3_W // 2, B3_Y + 42, "inode 고정 · 재기동 필요", 12, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────────
LEG_Y = 440
d.legend(LEG_Y, [
    ("ConfigMap", INFO),
    ("Secret", WARN),
    ("env 고정", MUTED),
    ("볼륨 마운트", OK),
    ("자동 갱신", ACC),
    ("subPath 고정", BAD),
])

d.save("20-01.configuration-resource.svg")
print("ok gen-20-01.configuration-resource")

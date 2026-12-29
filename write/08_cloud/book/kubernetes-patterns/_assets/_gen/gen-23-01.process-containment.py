# 타입 스펙: type-layers
# 23-01 배포 입구 PSA 관문과 4겹 프로세스 격리 방어선 — Compensating security layers
# 본문: 배포 입구(API 서버)에서 PSA 가 위반·누락 Pod 를 사전 차단하고,
#   실행 중 침해된 web-app 컨테이너 프로세스가 호스트 커널에 닿기 전에
#   UID/GID 격리, 권한 상승·capability 차단, 불변 루트 파일시스템,
#   시스템 콜·MAC 필터 4개 층이 차례로 탈출 경로를 막는다.
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER2, KR, MONO
from ddx import fit

W, H = 960, 636

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 23-01",
    "Process Containment — PSA 관문과 4겹 격리 방어선",
    "API 서버 배포 입구의 Pod Security Admission 관문(enforce 차단·warn 경고·audit 감사)과 침해된 web-app 컨테이너 프로세스를 호스트 커널 앞에서 차례로 가두는 4겹 런타임 방어층 구조",
    lead="배포 입구 PSA 관문이 요청을 평가하고, 런타임 4개 방어층이 호스트 탈출을 막습니다",
)

L_X = 96
L_W = 840

# 상단 배포 입구 관문 바 (API 서버 어드미션 계층 — 호스트 커널과 분리)
PSA_Y, PSA_H = 96, 40
d.tone(L_X, PSA_Y, L_W, PSA_H, ACC, 6, "14", 1.4)
d.t(L_X + 20, PSA_Y + 25, "배포 입구", 13, ACC, KR, "start", 600)
d.t(L_X + 104, PSA_Y + 25, fit("Pod Security Admission", 12.5, 320, "psa"), 12.5, INK, MONO, "start", 600)
d.t(L_X + L_W - 20, PSA_Y + 25, fit("enforce 차단 · warn 경고 · audit 감사", 13, 380, "psa-modes"), 13, ACC, KR, "end")

# 배포 시점 / 런타임 실행 경계 구분선
d.o.append(
    f'<line x1="{L_X}" y1="156" x2="{L_X + L_W}" y2="156" '
    f'stroke="{RULE}" stroke-width="1.0" stroke-dasharray="6 4"/>'
)
d.o.append(f'<rect x="{L_X + L_W // 2 - 124}" y="145" width="248" height="22" fill="#0D1117"/>')
d.t(L_X + L_W // 2, 160, "배포 시점 (API 서버) ↑  ·  런타임 실행 ↓", 12.5, MUTED, KR, "middle")

# 좌측 방어 층위 지시자 (회전 텍스트 없이 가로 두 줄 + 수직 화살표)
d.t(36, 334, "방어", 13, SOFT, KR, "middle", 600)
d.t(36, 354, "층위", 13, SOFT, KR, "middle", 600)
d.arrow([(72, 176), (72, 508)], MUTED, "ar", 1.4)

# 위협 기점 바 (런타임 시작)
THREAT_Y, THREAT_H = 176, 40
d.tone(L_X, THREAT_Y, L_W, THREAT_H, BAD, 6, "14", 1.2)
d.t(L_X + 20, THREAT_Y + 25, "위협 기점", 13, BAD, KR, "start", 600)
d.t(L_X + 104, THREAT_Y + 25, fit("침해된 web-app 컨테이너 프로세스 (RCE · 취약 의존성)", 13, 460, "threat"), 13, INK, KR, "start", 600)
d.t(L_X + L_W - 20, THREAT_Y + 25, "런타임 · 호스트 탈출 시도", 13, BAD, KR, "end")

# 4겹 런타임 방어선 (stride = 72, 높이 64, 간격 8 — L1~L4 동일 OK 톤)
LAYERS = [
    (
        "L1",
        "UID · GID 격리",
        "runAsNonRoot: true · UID 1000 : GID 2000 · fsGroup",
        "호스트 root(UID 0) 동일 권한 차단",
    ),
    (
        "L2",
        "권한 상승 · capability 차단",
        "allowPrivilegeEscalation: false · drop: ALL",
        "setuid 재획득 · 특권 커널 호출 차단",
    ),
    (
        "L3",
        "불변 루트 파일시스템",
        "readOnlyRootFilesystem: true + emptyDir",
        "악성 바이너리 설치 · 설정 변조 차단",
    ),
    (
        "L4",
        "시스템 콜 · MAC 커널 필터",
        "seccompProfile: RuntimeDefault · SELinux · AppArmor",
        "위험 syscall · 파일 경계 이탈 차단",
    ),
]

BASE_Y = 228
LAYER_H = 64
STRIDE = 72

for i, (tag, name, cfg, block) in enumerate(LAYERS):
    y = BASE_Y + i * STRIDE
    d.box(L_X, y, L_W, LAYER_H, PAPER2, OK, 1.0, 6)
    idx_c = OK
    name_c = INK
    cfg_c = MUTED
    blk_c = MUTED

    # 인덱스 태그
    d.t(L_X + 24, y + 37, tag, 13, idx_c, MONO, "start", 600)
    # 세로 구분선 (인덱스 / 설정 / 차단 대상)
    d.line(L_X + 60, y + 12, L_X + 60, y + LAYER_H - 12, RULE, 0.8)
    # 층 이름 + 설정 키
    d.t(L_X + 76, y + 26, fit(name, 14, 380, name), 14, name_c, KR, "start", 600)
    d.t(L_X + 76, y + 48, fit(cfg, 12, 480, cfg), 12, cfg_c, MONO, "start")
    # 우측 차단 대상
    d.line(L_X + 572, y + 12, L_X + 572, y + LAYER_H - 12, RULE, 0.8)
    d.t(L_X + L_W - 20, y + 37, fit(block, 13, 248, block), 13, blk_c, KR, "end", 500)

# 하단 보호 대상 바 (호스트 커널)
HOST_Y, HOST_H = 524, 40
d.tone(L_X, HOST_Y, L_W, HOST_H, INFO, 6, "14", 1.2)
d.t(L_X + 20, HOST_Y + 25, "보호 대상", 13, INFO, KR, "start", 600)
d.t(L_X + 104, HOST_Y + 25, "호스트 커널 · 워커 노드 자원", 13, INK, KR, "start", 600)
d.t(L_X + L_W - 20, HOST_Y + 25, "최종 보호 경계", 13, INFO, KR, "end")

# 범례 (여유 24px 확보: 636 - (588 + 24) = 24 >= 16)
LEG_Y = 588
d.legend(
    LEG_Y,
    [
        ("배포 입구 (PSA)", ACC),
        ("위협 기점", BAD),
        ("런타임 방어층", OK),
        ("보호 대상 (커널)", INFO),
    ],
)

d.save("23-01.process-containment.svg")
print("ok gen-23-01.process-containment")

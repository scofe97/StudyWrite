# 타입 스펙: type-steps
# 07-05 §4 Jenkins Cold 복원 6단계 실행 순서와 핵심 확인 값
"""07-05 Jenkins Cold 복원 6단계 실행 순서 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.restore-sequence.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    INK,
    MUTED,
    RULE,
    ACC,
    INFO,
    KR,
    MONO,
)

W = 984
OUTER_X = 12
N = 6
STAGE_W = (W - 2 * OUTER_X) // N  # 160 (4의 배수)

START_Y = 104
NUM_Y = 144
GUIDE_Y0 = 156
GUIDE_Y1 = 180
RAIL_Y = 184
RAIL_H = 48
MED_CY = RAIL_Y + RAIL_H // 2  # 208
MED_R = 22

TITLE_Y = 264
CMD1_Y = 292
CMD2_Y = 314
CMD3_Y = 336
NOTE_Y = 364

LEG_Y = 396
H = LEG_Y + 48  # 444 (하단 여유 24px >= 16px)

# (num2, num1, title, (l1, s1, kr1), (l2, s2, kr2), (l3, s3, kr3), (note, sn, krn), focal)
STEPS = [
    (
        "01",
        "1",
        "중지·경로 준비",
        ("stop / replicas=0", 10, False),
        ("mkdir JENKINS_HOME", 10, False),
        ("트래픽 선차단", 13, True),
        ("쓰기 충돌 차단", 13, True),
        False,
    ),
    (
        "02",
        "2",
        "홈·권한 복원",
        ("jenkins-home-<ts>.tar.gz", 9.5, False),
        ("tar -xzf", 10, False),
        ("chown 1000:1000", 10, False),
        ("실행 계정 정합", 13, True),
        False,
    ),
    (
        "03",
        "3",
        "분리 키 배치",
        ("secrets/master.key", 9.5, False),
        ("secrets/hudson.util.Secret", 9.0, False),
        ("SecretBytes.KEY", 9.5, False),
        ("chown 1000 · chmod 600", 9.5, False),
        True,
    ),
    (
        "04",
        "4",
        "LTS·플러그인",
        ("same / newer LTS", 10, False),
        ("plugins/<이름>/", 13, True),
        ("rm 전개본만", 13, True),
        ("/ref/plugins 충돌", 13, True),
        False,
    ),
    (
        "05",
        "5",
        "기동·1~3축 검증",
        ("start / replicas=1", 9.5, False),
        ("+quietDown 재적용", 13, True),
        ("Secret·Plugin·JCasC", 9.5, False),
        ("핵심 오류 0건", 13, True),
        False,
    ),
    (
        "06",
        "6",
        "해제·4축·재개",
        ("cancelQuietDown", 10, False),
        ("Agent · 샘플 빌드", 13, True),
        ("4축 통과 뒤 개방", 13, True),
        ("Webhook · UI", 10, False),
        False,
    ),
]

d = D(
    W,
    H,
    "JENKINS · COLD RESTORE EXECUTION SEQUENCE",
    "Jenkins Cold 복원 6단계 실행 순서와 핵심 확인 값",
    "Controller 중지·PVC 준비, jenkins-home-<ts>.tar.gz 복원·1000:1000 권한 정합, 분리 보관 secrets/master.key·"
    "secrets/hudson.util.Secret·SecretBytes.KEY 배치 및 chown 1000·chmod 600, 동일·호환 LTS 및 plugins/<이름>/ 전개본 정리·"
    "/ref/plugins 충돌 해소, start·replicas=1(+quietDown) 기동 후 1~3축 검증(핵심 오류 0건), 트리거 차단 상태 cancelQuietDown 뒤 4축 샘플 빌드·트래픽 개방 순서",
    lead="quietDown 을 다시 건 채 1~3축을 검증하고, 트리거 차단 상태로 해제해 4축 샘플 빌드를 마친 뒤 트래픽을 엽니다",
)

# 시작 트리거 표시 (01 번호와 40px 이격)
d.t(OUTER_X, START_Y, "시작: Controller 중지 상태 · 동일 또는 호환 상위 LTS 환경", 13, INFO, KR, "start", 600)

# 1. 연속 수평 레일
for i, step in enumerate(STEPS):
    focal = step[7]
    sx = OUTER_X + i * STAGE_W
    if focal:
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}1C"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        tint = "#F5F5F30A" if i % 2 == 0 else "#F5F5F314"
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{tint}"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 1.0)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 1.0)

# 1b. 단계 간 방향 화살표 (메달리온보다 먼저 그려 z-order 유지)
for i in range(N - 1):
    cx1 = OUTER_X + i * STAGE_W + STAGE_W // 2
    cx2 = OUTER_X + (i + 1) * STAGE_W + STAGE_W // 2
    arr_col = ACC if STEPS[i + 1][7] else INFO
    arr_mk = "acc" if STEPS[i + 1][7] else "info"
    d.arrow([(cx1 + MED_R + 4, MED_CY), (cx2 - MED_R - 6, MED_CY)], arr_col, arr_mk, 1.4)

# 2. 번호·가이드선·메달리온·설명 블록
for i, (num2, num1, title, l1, l2, l3, note, focal) in enumerate(STEPS):
    cx = OUTER_X + i * STAGE_W + STAGE_W // 2
    col_c = ACC if focal else INFO

    # 단계 번호 + 가이드선
    d.t(cx, NUM_Y, num2, 11, col_c if focal else MUTED, MONO, "middle", 600)
    d.line(cx, GUIDE_Y0, cx, GUIDE_Y1, ACC if focal else RULE, 1.2 if focal else 1.0)

    # 불투명 배경 원 + 테두리 원 + 단계 숫자
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}"/>')
    if focal:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}1C" stroke="{ACC}" stroke-width="1.8"/>'
        )
    else:
        d.o.append(
            f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{INFO}14" stroke="{INFO}" stroke-width="1.4"/>'
        )
    d.t(cx, MED_CY + 5, num1, 15, col_c, MONO, "middle", 600)

    # 하단 텍스트 블록 (제목 · 값 3줄 · 확인 값)
    d.t(cx, TITLE_Y, title, 13, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, CMD1_Y, l1[0], l1[1], ACC if focal else INFO, KR if l1[2] else MONO, "middle", 600)
    d.t(cx, CMD2_Y, l2[0], l2[1], INK if focal else MUTED, KR if l2[2] else MONO, "middle", 400)
    d.t(cx, CMD3_Y, l3[0], l3[1], MUTED, KR if l3[2] else MONO, "middle", 400)
    d.t(cx, NOTE_Y, note[0], note[1], ACC if focal else MUTED, KR if note[2] else MONO, "middle", 600 if focal else 400)

# 3. 범례
d.legend(
    LEG_Y,
    [
        ("순차 복원 단계", INFO),
        ("핵심 암호화 키 복원", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.restore-sequence.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

# 타입 스펙: type-data-flow
# 07-05 §2 Jenkins 일반 백업(tar·rsync vs VolumeSnapshot)·암호화 키 금고·Git 선언 저장소·제외 대상의 병렬 분기 경로
"""07-05 Jenkins 백업 산출물 구성과 분리 보관 경계 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-05.backup-artifacts.py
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
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)

W = 960

# 좌측 레인 라벨 영역과 3단계 열 배치 (모두 4의 배수)
LABEL_X0 = 16
LABEL_X1 = 140
LABEL_CX = 78

COLS = [
    (156, 236, "01 SOURCE DATA"),
    (448, 208, "02 BACKUP METHOD"),
    (704, 240, "03 ARCHIVE / STORE"),
]

HDR_Y = 108
Y_L0 = 124
H_L0 = 204
Y_L1 = Y_L0 + H_L0  # 328
H_L1 = 96
Y_L2 = Y_L1 + H_L1  # 424
H_L2 = 84
Y_L3 = Y_L2 + H_L2  # 508
H_L3 = 96
Y_BOT = Y_L3 + H_L3  # 604

LEG_Y = Y_BOT + 24  # 628
H = LEG_Y + 52  # 680 (하단 여유 28px >= 16px)

BOX_H = 52


def col_box(idx):
    x, w, _ = COLS[idx]
    return x, w, x + w // 2


def draw_node(
    d,
    col_idx,
    y,
    lines,
    color,
    h=BOX_H,
    focal=False,
    dashed=False,
):
    """lines: [(text, size, is_kr, weight, is_title), ...]"""
    x, w, cx = col_box(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.5)
    elif dashed:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
            f'fill="{color}12" stroke="{color}" stroke-width="1.2" stroke-dasharray="5 3"/>'
        )
    else:
        d.tone(x, y, w, h, color, 6, "12", 1.1)

    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else INK))
    n = len(lines)
    if n == 2:
        ys = [y + h // 2 - 6, y + h // 2 + 15]
    else:
        ys = [y + 20, y + 40, y + 58]

    for (txt, sz, is_kr, wt, is_title), ly in zip(lines, ys):
        fam = KR if is_kr else MONO
        col = t_col if is_title else MUTED
        d.t(cx, ly, txt, sz, col, fam, "middle", wt)


d = D(
    W,
    H,
    "JENKINS · BACKUP ARTIFACTS & SEPARATION BOUNDARY",
    "Jenkins 백업 산출물 구성과 암호화 키·JCasC 분리 보관 경계",
    "JENKINS_HOME 설정·잡·사용자·플러그인 일반 백업(tar·rsync 키 제외와 VolumeSnapshot 키 포함 금고급 통제 분리), "
    "secrets/master.key·hudson.util.Secret·SecretBytes.KEY 별도 금고, JCasC·plugins.txt Git 선언 저장소, "
    "workspace·cache·caches·war·tools·plugins/*/ 전개본 제외(저장 안 함)와 logs/ 조건부 제외의 네 병렬 경계",
    lead="일반 파일 백업(tar·rsync)과 블록 스냅샷(키 포함·금고급 통제)을 구분하고 키·선언 코드·제외 경로를 네 갈래로 나눕니다",
)

# 1. 배경 레인 띠와 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리)
for yt, lh, tint in [
    (Y_L0, H_L0, True),
    (Y_L1, H_L1, False),
    (Y_L2, H_L2, True),
    (Y_L3, H_L3, False),
]:
    if tint:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{lh}" fill="#F5F5F305"/>')
    d.line(16, yt, W - 16, yt, RULE, 1.0)
d.line(16, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 열 단계 헤더 (03 열이 focal)
for i, (_, _, label) in enumerate(COLS):
    _, _, cx = col_box(i)
    col_c = ACC if i == 2 else MUTED
    d.t(cx, HDR_Y, label, 11, col_c, MONO, "middle", 600)

# 3. 좌측 레인 라벨 (병렬 분류 A~D)
d.t(LABEL_CX, Y_L0 + 80, "A 일반 백업", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 102, "시작: quietDown", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L0 + 122, "JENKINS_HOME", 10.5, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 40, "B 키 분리", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 62, "tar 제외", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L2 + 36, "C 선언 코드", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L2 + 58, "Git 관리", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L3 + 40, "D 백업 제외", 13, BAD, KR, "middle", 600)
d.t(LABEL_CX, Y_L3 + 62, "재생성 대상", 13, MUTED, KR, "middle")

# 좌표 계산 (모두 4의 배수)
x0, w0, _ = col_box(0)
x1, w1, _ = col_box(1)
x2, w2, _ = col_box(2)

# Lane 0: 3개 원본 -> 버스 합류 -> tar/rsync(키 제외) vs VolumeSnapshot(키 포함) 분기
y0_a = Y_L0 + 12  # 136
y0_b = Y_L0 + 76  # 200
y0_c = Y_L0 + 140  # 264
m0_a = y0_a + BOX_H // 2  # 162
m0_b = y0_b + BOX_H // 2  # 226
m0_c = y0_c + BOX_H // 2  # 290

y0_tar = Y_L0 + 20  # 144 (h=68 -> mid 178)
m0_tar = y0_tar + 34  # 178
y0_snap = Y_L0 + 116  # 240 (h=68 -> mid 274)
m0_snap = y0_snap + 34  # 274
bus_x = x0 + w0 + 28  # 420

# Lane 1~3 단일 행 y 좌표
y1_a = Y_L1 + 14  # 342 (h=68 -> mid 376)
m1_a = y1_a + 34  # 376
y2_a = Y_L2 + 14  # 438 (h=56 -> mid 466)
m2_a = y2_a + 28  # 466
y3_a = Y_L3 + 14  # 522 (h=68 -> mid 556)
m3_a = y3_a + 34  # 556

# 4. 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각 · 병렬 분기)
# Lane 0: 3 원본 -> 버스 -> tar/rsync (실선) & VolumeSnapshot (점선 경고)
d.line(x0 + w0, m0_a, bus_x, m0_a, INFO, 1.5)
d.line(x0 + w0, m0_b, bus_x, m0_b, INFO, 1.5)
d.line(x0 + w0, m0_c, bus_x, m0_c, INFO, 1.5)
d.line(bus_x, m0_a, bus_x, m0_c, INFO, 1.5)

d.arrow([(bus_x, m0_tar), (x1 - 2, m0_tar)], INFO, "info", 1.5)
d.arrow([(x1 + w1, m0_tar), (x2 - 2, m0_tar)], ACC, "acc", 1.8)

d.arrow([(bus_x, m0_snap), (x1 - 2, m0_snap)], WARN, "warn", 1.4, dash="4 3")
d.arrow([(x1 + w1, m0_snap), (x2 - 2, m0_snap)], WARN, "warn", 1.4, dash="4 3")

# Lane 1: 키 분리 보관
d.arrow([(x0 + w0, m1_a), (x1 - 2, m1_a)], WARN, "warn", 1.5)
d.arrow([(x1 + w1, m1_a), (x2 - 2, m1_a)], WARN, "warn", 1.5)

# Lane 2: Git 선언 코드
d.arrow([(x0 + w0, m2_a), (x1 - 2, m2_a)], OK, "ok", 1.5)
d.arrow([(x1 + w1, m2_a), (x2 - 2, m2_a)], OK, "ok", 1.5)

# Lane 3: 백업 제외 점선
d.arrow([(x0 + w0, m3_a), (x1 - 2, m3_a)], BAD, "bad", 1.4, dash="4 3")
d.arrow([(x1 + w1, m3_a), (x2 - 2, m3_a)], BAD, "bad", 1.4, dash="4 3")

# 5. 노드 배치
# Lane 0 원본 3종
draw_node(
    d,
    0,
    y0_a,
    [
        ("config.xml · credentials.xml", 10.5, False, 600, True),
        ("전역·자격증명", 13, True, 400, False),
    ],
    INFO,
)
draw_node(
    d,
    0,
    y0_b,
    [
        ("jobs/*/config.xml · builds/", 10.5, False, 600, True),
        ("잡·nextBuildNumber", 13, True, 400, False),
    ],
    INFO,
)
draw_node(
    d,
    0,
    y0_c,
    [
        ("users/ · nodes/ · *.jpi", 11, False, 600, True),
        ("사용자·노드·플러그인", 13, True, 400, False),
    ],
    INFO,
)

# Lane 0 경로 1: 파일 단위 tar·rsync (키 제외) -> focal 아카이브
draw_node(
    d,
    1,
    y0_tar,
    [
        ("tar·rsync", 12, False, 600, True),
        ("키 제외", 13, True, 400, False),
    ],
    INFO,
    h=68,
)
draw_node(
    d,
    2,
    y0_tar,
    [
        ("jenkins-home-<ts>.tar.gz", 11, False, 600, True),
        ("키 제외 아카이브", 13, True, 400, False),
    ],
    ACC,
    h=68,
    focal=True,
)

# Lane 0 경로 2: 블록 VolumeSnapshot (키 포함 · 금고급 통제 점선)
draw_node(
    d,
    1,
    y0_snap,
    [
        ("VolumeSnapshot", 11.5, False, 600, True),
        ("블록 복제", 13, True, 400, False),
    ],
    WARN,
    h=68,
    dashed=True,
)
draw_node(
    d,
    2,
    y0_snap,
    [
        ("PVC VolumeSnapshot", 11.5, False, 600, True),
        ("키 포함·금고 통제", 13, True, 400, False),
    ],
    WARN,
    h=68,
    dashed=True,
)

# Lane 1: 키 분리 보관
draw_node(
    d,
    0,
    y1_a,
    [
        ("secrets/master.key", 11, False, 600, True),
        ("secrets/hudson.util.Secret", 10, False, 400, False),
        ("SecretBytes.KEY", 10.5, False, 400, False),
    ],
    WARN,
    h=68,
)
draw_node(
    d,
    1,
    y1_a,
    [
        ("별도 추출", 13, True, 600, True),
        ("chmod 600", 11, False, 400, False),
    ],
    WARN,
    h=68,
)
draw_node(
    d,
    2,
    y1_a,
    [
        ("Vault·KMS 금고", 13, True, 600, True),
        ("분리 보관", 13, True, 400, False),
    ],
    WARN,
    h=68,
)

# Lane 2: Git 선언 코드
draw_node(
    d,
    0,
    y2_a,
    [
        ("jenkins.yaml · plugins.txt", 10.5, False, 600, True),
        ("values.yaml · Jenkinsfile", 10.5, False, 400, False),
    ],
    OK,
    h=56,
)
draw_node(
    d,
    1,
    y2_a,
    [
        ("Git 태그", 13, True, 600, True),
        ("JCasC · Helm", 11, False, 400, False),
    ],
    OK,
    h=56,
)
draw_node(
    d,
    2,
    y2_a,
    [
        ("Git 저장소", 13, True, 600, True),
        ("구성 재현", 13, True, 400, False),
    ],
    OK,
    h=56,
)

# Lane 3: 백업 제외 -> 저장 안 함
draw_node(
    d,
    0,
    y3_a,
    [
        ("workspace/ · cache/ · caches/", 10, False, 600, True),
        ("war/ · tools/ · plugins/*/", 10, False, 400, False),
        ("logs/ 조건부 제외", 12, True, 400, False),
    ],
    BAD,
    h=68,
)
draw_node(
    d,
    1,
    y3_a,
    [
        ("--exclude", 11.5, False, 600, True),
        ("재생성·전개본", 13, True, 400, False),
    ],
    BAD,
    h=68,
)
draw_node(
    d,
    2,
    y3_a,
    [
        ("저장 안 함", 13, True, 600, True),
        ("재생성 · logs 조건부", 12, True, 400, False),
    ],
    BAD,
    h=68,
    dashed=True,
)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("일반 백업", INFO),
        ("파일 아카이브", ACC),
        ("키 분리 · 금고 통제", WARN),
        ("Git 선언 코드", OK),
        ("백업 제외", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-05.backup-artifacts.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

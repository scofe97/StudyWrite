# 타입 스펙: type-data-flow
# 07-06 §3 artifact-manager-s3 도입 전후(PV 디스크 영속 vs S3/MinIO 분리) 저장·삭제 책임 상하 대조 흐름
"""07-06 S3 아티팩트 분리 도입 전후 저장·삭제 경계 — 도식 생성기.

실행: cd write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-06.s3-artifact-split.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    PAPER2,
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

# 스펙 §2 기반 상하 비교 트랙 좌표 산출 (2레인 × 4단계, 모든 좌표 4의 배수)
W = 960
LABEL_X0 = 16
LABEL_COL_W = 116
LABEL_X1 = LABEL_X0 + LABEL_COL_W  # 132
LABEL_CX = LABEL_X0 + LABEL_COL_W // 2  # 74

COL_X0 = 152
NODE_W = 168
COL_GAP = 40
N_STEPS = 4
COLS = [COL_X0 + i * (NODE_W + COL_GAP) for i in range(N_STEPS)]  # 152, 360, 568, 776 -> right=944

START_Y = 104
HDR_Y = 120
HDR_H = 44
Y_L0 = 172
H_L0 = 116
Y_SEP = Y_L0 + H_L0  # 288
SEP_H = 28
Y_L1 = Y_SEP + SEP_H  # 316
H_L1 = 116
Y_BOT = Y_L1 + H_L1  # 432

LEG_Y = Y_BOT + 24  # 456
H = LEG_Y + 48  # 504

NODE_H = 76
BOX_L0_Y = Y_L0 + 20  # 192
BOX_L1_Y = Y_L1 + 20  # 336

STEPS = [
    ("01", "빌드 완료", False),
    ("02", "저장 위치", True),   # 단일 focal step
    ("03", "반출·삭제", False),
    ("04", "장기 정리", False),
]


def col_cx(idx):
    return COLS[idx] + NODE_W // 2


def draw_step_header(d, idx, num, label, focal):
    cx = col_cx(idx)
    chip_w, chip_h = 36, 18
    chip_x = cx - chip_w // 2
    chip_y = HDR_Y + 4
    if focal:
        d.o.append(f'<rect x="{chip_x}" y="{chip_y}" width="{chip_w}" height="{chip_h}" rx="9" fill="{ACC}28" stroke="{ACC}" stroke-width="1.2"/>')
        d.t(cx, chip_y + 13, num, 11, ACC, MONO, "middle", 600)
        d.t(cx, HDR_Y + 39, label, 13, ACC, KR, "middle", 600)
    else:
        d.o.append(f'<rect x="{chip_x}" y="{chip_y}" width="{chip_w}" height="{chip_h}" rx="9" fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0"/>')
        d.t(cx, chip_y + 13, num, 11, INK, MONO, "middle", 600)
        d.t(cx, HDR_Y + 39, label, 13, MUTED, KR, "middle", 600)


def draw_node(d, col_idx, y, title, sub1, sub2, color, focal=False, sub1_kr=False, sub2_kr=False):
    x = COLS[col_idx]
    cx = col_cx(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{NODE_W}" height="{NODE_H}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, NODE_W, NODE_H, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, NODE_W, NODE_H, color, 6, "12", 1.1)
    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else (OK if color == OK else INK)))
    s1_size = 13 if sub1_kr else 11
    s2_size = 13 if sub2_kr else 11
    d.t(cx, y + 24, title, 13, t_col, KR, "middle", 600)
    d.t(cx, y + 45, sub1, s1_size, MUTED, KR if sub1_kr else MONO, "middle", 400)
    d.t(cx, y + 63, sub2, s2_size, MUTED, KR if sub2_kr else MONO, "middle", 400)


d = D(
    W,
    H,
    "JENKINS · ARTIFACT MANAGER S3 SPLIT & RETENTION FLOW",
    "S3 아티팩트 분리 도입 전후 저장과 삭제 경계",
    "artifact-manager-s3 도입 전 기존 빌드(상단 트랙 A1~A3: build.xml 디스크 매니저 기록, Controller PV builds/*/archive/ 영속 저장, 감사 archive/ 콜드 버킷 반출·확인 및 UI 링크 단절, logRotator 빌드 종료·1시간 주기 백그라운드 절단)와 도입 후 신규 빌드(하단 트랙 B1~B3: build.xml S3 매니저 기록, artifact-manager-s3 로 S3·MinIO 업로드, Jenkins 빌드 삭제 시 기본 S3 잔존, S3 버킷 Lifecycle 정책 만료 정리)를 상하 대조한 데이터 흐름",
    lead="ArtifactManager 는 빌드마다 영속 기록되므로 도입 뒤 신규 빌드만 S3 에 쌓이고, 삭제는 버킷 Lifecycle 로 분리합니다",
)

# 시작 트리거
d.t(LABEL_X0, START_Y, "시작: 빌드 완료 · 아티팩트 생성 및 보관 기간 만료", 13, INFO, KR, "start", 600)

# 1. 단계 헤더
for i, (num, label, focal) in enumerate(STEPS):
    draw_step_header(d, i, num, label, focal)

# 2. 레인 배경과 구분선
d.o.append(f'<rect x="{LABEL_X0}" y="{Y_L0}" width="{W - 32}" height="{H_L0}" fill="#F5F5F305"/>')
d.line(LABEL_X0, Y_L0, W - 16, Y_L0, RULE, 1.0)
d.line(LABEL_X0, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 도입 경계 구분띠 (노드 그리드 좌우 대칭, 선과 글자 겹침 방지를 위해 좌우 분할 점선)
sep_mid_y = Y_SEP + SEP_H // 2  # 302
d.line(COL_X0, sep_mid_y, 352, sep_mid_y, ACC, 1.0, dash="5 4")
d.t(548, sep_mid_y + 4, "도입 경계 · 기존 빌드 자동 이관 없음 (신규 빌드만 S3)", 13, ACC, KR, "middle", 600)
d.line(744, sep_mid_y, 944, sep_mid_y, ACC, 1.0, dash="5 4")

# 3. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 44, "도입 전", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 64, "기존 빌드", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L0 + 82, "A1 ~ A3", 11, WARN, MONO, "middle", 600)

d.t(LABEL_CX, Y_L1 + 44, "도입 후", 13, OK, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 64, "신규 빌드", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L1 + 82, "B1 ~ B3", 11, OK, MONO, "middle", 600)

# 4. 화살표 및 경로 번호 (직선·직각만 사용, 노드 앞 배치)
y0_mid = BOX_L0_Y + NODE_H // 2  # 230
y1_mid = BOX_L1_Y + NODE_H // 2  # 374

# Track A (도입 전)
for idx, (tag, col, mk) in enumerate([("A1", WARN, "warn"), ("A2", WARN, "warn"), ("A3", INFO, "info")]):
    x1 = COLS[idx] + NODE_W
    x2 = COLS[idx + 1]
    mx = (x1 + x2) // 2
    d.arrow([(x1, y0_mid), (x2, y0_mid)], col, mk, 1.5)
    d.t(mx, y0_mid - 14, tag, 11, col, MONO, "middle", 600)

# Track B (도입 후 — B1 이 단일 focal 화살표)
for idx, (tag, col, mk, sw) in enumerate([
    ("B1", ACC, "acc", 1.8),
    ("B2", BAD, "bad", 1.5),
    ("B3", OK, "ok", 1.5),
]):
    x1 = COLS[idx] + NODE_W
    x2 = COLS[idx + 1]
    mx = (x1 + x2) // 2
    d.arrow([(x1, y1_mid), (x2, y1_mid)], col, mk, sw)
    d.t(mx, y1_mid - 14, tag, 11, col, MONO, "middle", 600)

# 5. 노드 배치
# Track A (도입 전 · 기존 빌드)
draw_node(d, 0, BOX_L0_Y, "과거 빌드 완료", "build.xml 기록", "디스크 매니저 고정", INFO, sub1_kr=True, sub2_kr=True)
draw_node(d, 1, BOX_L0_Y, "Controller PV 저장", "builds/*/archive/", "PV 용량 지속 증가", WARN, sub1_kr=False, sub2_kr=True)
draw_node(d, 2, BOX_L0_Y, "콜드 버킷 반출", "감사 archive/ 확인", "반출 선행·UI 단절", WARN, sub1_kr=True, sub2_kr=True)
draw_node(d, 3, BOX_L0_Y, "logRotator 절단", "개수·일수 상한", "빌드 종료·1시간 주기 삭제", INFO, sub1_kr=True, sub2_kr=True)

# Track B (도입 후 · 신규 빌드 — Col 1 단일 focal)
draw_node(d, 0, BOX_L1_Y, "신규 빌드 완료", "build.xml 기록", "S3 매니저 고정", INFO, sub1_kr=True, sub2_kr=True)
draw_node(d, 1, BOX_L1_Y, "S3 · MinIO 업로드", "artifact-manager-s3", "아티팩트 · stash 분리", ACC, focal=True, sub1_kr=False, sub2_kr=True)
draw_node(d, 2, BOX_L1_Y, "Jenkins 삭제·잔존", "deleteArtifacts 꺼짐", "S3 객체 그대로 유지", BAD, sub1_kr=True, sub2_kr=True)
draw_node(d, 3, BOX_L1_Y, "S3 Lifecycle 만료", "버킷 수명주기 정책", "만료 객체 자동 정리", OK, sub1_kr=True, sub2_kr=True)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("빌드·절단", INFO),
        ("PV·반출 주의", WARN),
        ("S3 분리 (핵심)", ACC),
        ("S3 잔존", BAD),
        ("Lifecycle 정리", OK),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-06.s3-artifact-split.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

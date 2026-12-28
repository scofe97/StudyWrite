# 타입 스펙: type-data-flow
# 04-02 §2 GitLab 기본 백업 tar 포함 경로와 설정·키·앱 블롭 객체 저장소·Redis 분리 보관 경계
"""04-02 GitLab 백업 산출물 구조와 분리 보관 경계 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-02.backup-artifacts.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)과 전체 폭 범례 구분선을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 16, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


W = 960

# 좌측 레인 라벨 영역과 3단계 열 배치 (모두 4의 배수)
LABEL_X1 = 136
LABEL_CX = 76

COLS = [
    (152, 248, "01 SOURCE DATA"),
    (468, 188, "02 BACKUP METHOD"),
    (704, 240, "03 ARCHIVE / STORE"),
]

HDR_Y = 108
Y_L0 = 124
H_L0 = 204
Y_L1 = Y_L0 + H_L0  # 328
H_L1 = 148
Y_L2 = Y_L1 + H_L1  # 476
H_L2 = 88
Y_BOT = Y_L2 + H_L2  # 564

LEG_Y = Y_BOT + 24  # 588
H = LEG_Y + 48  # 636

BOX_H = 52


def col_box(idx):
    x, w, _ = COLS[idx]
    return x, w, x + w // 2


def draw_node(
    d,
    col_idx,
    y,
    title,
    sub,
    color,
    h=BOX_H,
    focal=False,
    title_kr=False,
    sub_kr=False,
    title_size=13,
    sub_size=11,
):
    x, w, cx = col_box(col_idx)
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.5)
    else:
        d.tone(x, y, w, h, color, 6, "12", 1.1)
    t_fam = KR if title_kr else MONO
    s_fam = KR if sub_kr else MONO
    t_col = ACC if focal else (WARN if color == WARN else (BAD if color == BAD else INK))
    y_t = y + h // 2 - 4
    y_s = y + h // 2 + 15
    d.t(cx, y_t, title, title_size, t_col, t_fam, "middle", 600)
    d.t(cx, y_s, sub, sub_size, MUTED, s_fam, "middle", 400)


d = D13(
    W,
    H,
    "GITLAB · BACKUP ARTIFACTS & SEPARATION BOUNDARY",
    "GitLab 백업 산출물 경로와 분리 보관 경계",
    "gitlab-backup create 가 PostgreSQL, Gitaly, 로컬 파일을 단일 tar 아카이브로 모으는 경로와 별도 백업 대상인 /etc/gitlab 키·설정·SSH 호스트 키·전역 훅, 앱 블롭 객체 저장소, 제외 대상 Redis 의 경계",
    lead="기본 tar 에는 DB·Git·로컬 파일만 담기고, 암호화 키·객체 저장소·Redis 는 별도 경로로 다룹니다",
)

# 1. 배경 레인 띠와 구분선 (sw=1.0 으로 범례 구분선 0.8 과 분리)
for yt, lh, tint in [(Y_L0, H_L0, True), (Y_L1, H_L1, False), (Y_L2, H_L2, True)]:
    if tint:
        d.o.append(f'<rect x="16" y="{yt}" width="{W - 32}" height="{lh}" fill="#F5F5F305"/>')
    d.line(16, yt, W - 16, yt, RULE, 1.0)
d.line(16, Y_BOT, W - 16, Y_BOT, RULE, 1.0)
d.line(LABEL_X1, Y_L0, LABEL_X1, Y_BOT, RULE, 1.0)

# 2. 열 단계 헤더 (모두 중립 MUTED — focal 은 tar 아카이브와 화살표만)
for i, (_, _, label) in enumerate(COLS):
    _, _, cx = col_box(i)
    d.t(cx, HDR_Y, label, 11, MUTED, MONO, "middle", 600)

# 3. 좌측 레인 라벨
d.t(LABEL_CX, Y_L0 + 84, "기본 tar 포함", 13, INFO, KR, "middle", 600)
d.t(LABEL_CX, Y_L0 + 106, "시작: 백업 실행", 13, MUTED, KR, "middle")
d.t(LABEL_CX, Y_L0 + 124, "gitlab-backup", 10.5, MUTED, MONO, "middle")

d.t(LABEL_CX, Y_L1 + 64, "별도 보관 필수", 13, WARN, KR, "middle", 600)
d.t(LABEL_CX, Y_L1 + 86, "기본 tar 제외", 13, MUTED, KR, "middle")

d.t(LABEL_CX, Y_L2 + 38, "백업 미포함", 13, BAD, KR, "middle", 600)
d.t(LABEL_CX, Y_L2 + 58, "일관성 경계", 13, MUTED, KR, "middle")

# 좌표 계산 (모두 4의 배수)
x0, w0, cx0 = col_box(0)
x1, w1, cx1 = col_box(1)
x2, w2, cx2 = col_box(2)

# Lane 0: 3개 원본 -> 중앙 수집 -> focal tar 아카이브
y0_a = Y_L0 + 12  # 136
y0_b = Y_L0 + 76  # 200
y0_c = Y_L0 + 140  # 264
m0_a = y0_a + BOX_H // 2  # 162
m0_b = y0_b + BOX_H // 2  # 226
m0_c = y0_c + BOX_H // 2  # 290
y0_col1 = Y_L0 + 72  # 196 (h=60 -> mid 226)
y0_col2 = Y_L0 + 68  # 192 (h=68 -> mid 226)
bus_x = x0 + w0 + 16  # 416

# Lane 1: 2개 분리 경로 (설정·키 / 앱 블롭 객체 저장소)
y1_a = Y_L1 + 16  # 344
y1_b = Y_L1 + 80  # 408
m1_a = y1_a + BOX_H // 2  # 370
m1_b = y1_b + BOX_H // 2  # 434

# Lane 2: Redis 미포함
y2_a = Y_L2 + 18  # 494
m2_a = y2_a + BOX_H // 2  # 520

# 4. 화살표 (노드보다 먼저 그려 z-order 유지, 전부 직각)
# Lane 0 합류 화살표 (1)
d.line(x0 + w0, m0_a, bus_x, m0_a, INFO, 1.5)
d.line(x0 + w0, m0_b, bus_x, m0_b, INFO, 1.5)
d.line(x0 + w0, m0_c, bus_x, m0_c, INFO, 1.5)
d.line(bus_x, m0_a, bus_x, m0_c, INFO, 1.5)
d.arrow([(bus_x, m0_b), (x1, m0_b)], INFO, "info", 1.5)
d.t((bus_x + x1) // 2, m0_b - 12, "1 수집", 13, INFO, KR, "middle", 600)

# Lane 0 focal 화살표 (2 tar)
d.arrow([(x1 + w1, m0_b), (x2, m0_b)], ACC, "acc", 1.8)
d.t((x1 + w1 + x2) // 2, m0_b - 12, "2 tar", 12, ACC, MONO, "middle", 600)

# Lane 1 row a: 설정·키 별도 백업 (비순번 라벨: 분리 A)
d.arrow([(x0 + w0, m1_a), (x1, m1_a)], WARN, "warn", 1.5)
d.t((x0 + w0 + x1) // 2, m1_a - 12, "분리 A", 13, WARN, KR, "middle", 600)
d.arrow([(x1 + w1, m1_a), (x2, m1_a)], WARN, "warn", 1.5)

# Lane 1 row b: 객체 저장소 자체 백업 (비순번 라벨: 분리 B)
d.arrow([(x0 + w0, m1_b), (x1, m1_b)], OK, "ok", 1.5)
d.t((x0 + w0 + x1) // 2, m1_b - 12, "분리 B", 13, OK, KR, "middle", 600)
d.arrow([(x1 + w1, m1_b), (x2, m1_b)], OK, "ok", 1.5)

# Lane 2: Redis 제외 점선 (화살표 없는 경계 표시, 비순번 라벨: 제외)
d.line(x0 + w0, m2_a, x1, m2_a, BAD, 1.4, dash="4 3")
d.t((x0 + w0 + x1) // 2, m2_a - 12, "제외", 13, BAD, KR, "middle", 600)

# 5. 노드 배치
# Lane 0
draw_node(d, 0, y0_a, "PostgreSQL", "pg_dump · database.sql.gz", INFO, sub_size=10.5)
draw_node(d, 0, y0_b, "Gitaly", "gitaly-backup · Git bundle", INFO, sub_size=10.5)
draw_node(
    d,
    0,
    y0_c,
    "로컬 파일 (로컬 설정 시)",
    "uploads · artifacts · lfs 외",
    INFO,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    1,
    y0_col1,
    "gitlab-backup create",
    "스테이징 · tar 압축",
    INFO,
    h=60,
    title_size=11.5,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    2,
    y0_col2,
    "<backup-id>_gitlab_backup.tar",
    "/var/opt/gitlab/backups/",
    ACC,
    h=68,
    focal=True,
    title_size=10.5,
    sub_size=11,
)

# Lane 1
draw_node(
    d,
    0,
    y1_a,
    "/etc/gitlab/ · /etc/ssh/",
    "키·설정·SSH 호스트 키·전역 훅",
    WARN,
    title_size=11.5,
    sub_kr=True,
    sub_size=13,
)
draw_node(
    d,
    1,
    y1_a,
    "backup-etc · 별도 tar",
    "설정·SSH 키·전역 훅 추출",
    WARN,
    title_kr=True,
    sub_kr=True,
    title_size=13,
    sub_size=13,
)
draw_node(
    d,
    2,
    y1_a,
    "외부 보안 저장소",
    "config_backup/ · 별도 tar 복사",
    WARN,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)

draw_node(
    d,
    0,
    y1_b,
    "객체 저장소 (원격 설정 시)",
    "S3·MinIO (업로드·아티팩트·LFS 외)",
    OK,
    title_kr=True,
    sub_kr=True,
    sub_size=13,
)
draw_node(d, 1, y1_b, "스토리지 자체 백업", "버저닝 · 교차 복제", OK, title_kr=True, sub_kr=True, sub_size=13)
draw_node(d, 2, y1_b, "외부 백업 버킷", "DB 백업 시점과 정렬", OK, title_kr=True, sub_kr=True, sub_size=13)

# Lane 2 (Col 2 는 빈 셀 — 역할 미참여 열 생략)
draw_node(d, 0, y2_a, "Redis", "세션 · Sidekiq 작업 큐", BAD, sub_kr=True, sub_size=13)
draw_node(d, 1, y2_a, "백업 대상 제외", "대기·실행 잡 0건 확인", BAD, title_kr=True, sub_kr=True, sub_size=13)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("기본 백업 포함", INFO),
        ("tar 아카이브", ACC),
        ("키·설정 별도", WARN),
        ("객체 저장소", OK),
        ("백업 미포함", BAD),
    ],
)

out_path = ASSETS / "04-02.backup-artifacts.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

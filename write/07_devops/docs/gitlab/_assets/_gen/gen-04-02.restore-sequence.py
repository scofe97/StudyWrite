# 타입 스펙: type-steps
# 04-02 §4 GitLab 동일 버전 준비부터 복원 실행·검증까지 6단계 순서
"""04-02 GitLab 복원 6단계 실행 순서 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-02.restore-sequence.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO, esc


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


W = 992
OUTER_X = 16
N = 6
STAGE_W = (W - 2 * OUTER_X) // N  # 160 (4의 배수)

START_Y = 104
NUM_Y = 136
GUIDE_Y0 = 148
GUIDE_Y1 = 172
RAIL_Y = 176
RAIL_H = 48
MED_CY = RAIL_Y + RAIL_H // 2  # 200
MED_R = 24

TITLE_Y = 256
L1_Y = 284
L2_Y = 308
L3_Y = 336
L4_Y = 360

OBJ_Y = 384
OBJ_H = 32
LEG_Y = 440
H = LEG_Y + 48  # 488

# (2자리, 1자리, 제목, (줄1, is_kr), (줄2, is_kr), (줄3, is_kr), (줄4, is_kr) | None, focal)
STEPS = [
    ("01", "1", "동일 버전 준비", ("CE/EE 동일 버전", True), ("tar 소유자 git:git", True), ("tar 크기 3배 확보", True), None, False),
    ("02", "2", "DB 연결 중지", ("stop puma · sidekiq", False), ("PostgreSQL · Gitaly", False), ("데이터 서비스 유지", True), None, False),
    ("03", "3", "키·설정 배치", ("동일 서버: tar 해제", True), ("타 환경: 키만 설치", True), ("gitlab-ctl reconfigure", False), None, False),
    ("04", "4", "아카이브 복원", ("gitlab-backup restore", False), ("BACKUP=<backup-id>", False), ("기존 DB 덮어쓰기", True), ("백업에 없는 Git 삭제", True), True),
    ("05", "5", "통계·재기동", ("dbconsole ANALYZE", False), ("통계 갱신 후 재구성", True), ("reconfigure · start", False), None, False),
    ("06", "6", "무결성 검증", ("gitlab:check", False), ("doctor:secrets · fsck", False), ("복호화 실패 0건", True), None, False),
]

d = D13(
    W,
    H,
    "GITLAB · RESTORE EXECUTION SEQUENCE",
    "GitLab 복원 6단계 실행 순서와 핵심 확인 값",
    "동일 버전·에디션 준비와 tar 소유자 git:git 지정, puma·sidekiq 선별 중지(PostgreSQL·Gitaly 유지), 동일 서버 config tar 해제 또는 타 환경 키만 설치 뒤 reconfigure, gitlab-backup restore(기존 DB 덮어쓰기·백업에 없는 Git 저장소 삭제) 및 기동 전 객체 저장소 백업 버킷 복원(병행 가능), dbconsole ANALYZE 통계 갱신 뒤 reconfigure·start, gitlab:check·doctor:secrets·fsck 검증 순서",
    lead="동일 버전 준비 뒤 DB 연결 프로세스만 멈추고 키 배치·복원·통계 갱신·기동·검증 순으로 진행합니다",
)

# 시작 트리거 표시
d.t(OUTER_X, START_Y, "시작: 복원 대상 tar 와 동일 버전·에디션 인스턴스", 13, INFO, KR, "start", 600)

# 1. 연속 수평 레일 (화살표 없이 세그먼트 연속 배치)
for i, (*_, focal) in enumerate(STEPS):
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

# 2. 번호·가이드선·메달리온·설명 블록
for i, (num2, num1, title, (l1, kr1), (l2, kr2), (l3, kr3), l4_item, focal) in enumerate(STEPS):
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

    # 하단 텍스트 블록 (제목 · 실행 순서대로 3~4줄)
    d.t(cx, TITLE_Y, title, 13, ACC if focal else INK, KR, "middle", 600)
    d.t(cx, L1_Y, l1, 13 if kr1 else 10.5, ACC if focal else INFO, KR if kr1 else MONO, "middle", 600)
    d.t(cx, L2_Y, l2, 13 if kr2 else 10.5, MUTED, KR if kr2 else MONO, "middle", 400)
    d.t(cx, L3_Y, l3, 13 if kr3 else 10.5, MUTED, KR if kr3 else MONO, "middle", 400)
    if l4_item is not None:
        l4, kr4 = l4_item
        d.t(cx, L4_Y, l4, 13 if kr4 else 10.5, MUTED, KR if kr4 else MONO, "middle", 400)

# 3. 객체 저장소 병행 복원 안내 바 (Step 04 ~ Step 05 하단, start 이전 완료)
obj_x = OUTER_X + 3 * STAGE_W + 8  # 504
obj_w = 2 * STAGE_W - 16  # 304
d.tone(obj_x, OBJ_Y, obj_w, OBJ_H, OK, 6, "14", 1.1)
d.t(obj_x + obj_w // 2, OBJ_Y + 21, "객체 저장소 병행: 기동 전 백업 버킷에서 복원", 13, OK, KR, "middle", 600)

# 4. 범례
d.legend(
    LEG_Y,
    [
        ("순차 복원 단계", INFO),
        ("핵심 덮어쓰기 단계", ACC),
        ("객체 저장소 병행", OK),
    ],
)

out_path = ASSETS / "04-02.restore-sequence.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

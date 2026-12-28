#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
# 01-01 §6 GitLab 영속 저장소(Gitaly→Git 로컬 SSD·로컬 업로드·PostgreSQL / S3 객체·/etc/gitlab/) vs Redis 기본 백업 제외 경계
"""01-01 GitLab 상태 저장소 경계와 백업 구획 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-01-01.state-storage-map.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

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
            x += 34 + tw


W = 960
H = 736
LEG_Y = 684
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "ARCHITECTURE · 01-01 §6 STATE & BACKUP",
    "GitLab 상태 저장소 영속·휘발 경계와 백업 포함 구획",
    "좌측 핵심 프로세스(Puma·Workhorse·Shell·Registry·Sidekiq)가 Git 저장소 디스크 앞의 Gitaly(gRPC)와 우측 3개 구획(영속 기본 백업: Git 저장소 디스크·로컬 업로드·PostgreSQL / 영속 별도 백업: S3 객체 저장소·/etc/gitlab/ / 기본 백업 제외 · 정합 조건: Redis·정합 조건·기타 제외)에 연결되며, Puma·Workhorse 는 파일 경로로 로컬 업로드에, 별도 SQL 경로로 PostgreSQL 에 연결되고 /etc/gitlab/ 키가 PostgreSQL 복호화에 필수인 아키텍처.",
    lead="Git 디스크는 Gitaly 만 접근하며, 영속 데이터는 기본·별도 백업으로 갈리고 /etc/gitlab/ 키가 DB 암호문을 풉니다",
)

# 1. 우측 3개 구획 (D.zone, 최대 3 flat zones 준수)
PX, PW = 16, 176
PCX = PX + PW // 2  # 104
GX, GW = 240, 100
GCX = GX + GW // 2  # 290
ZX, ZW = 384, 560  # 384..944

Z1_Y, Z1_H = 104, 248  # 104..352
Z2_Y, Z2_H = 384, 128  # 384..512
Z3_Y, Z3_H = 540, 120  # 540..660

d.zone(ZX, Z1_Y, ZW, Z1_H, "영속 · 기본 백업 (gitlab-backup)", 13, OK)
d.zone(ZX, Z2_Y, ZW, Z2_H, "영속 · 별도 백업 (객체 · 설정 키)", 13, WARN)
d.zone(ZX, Z3_Y, ZW, Z3_H, "기본 백업 제외 · 정합 조건", 13, BAD)

d.t(PCX, 112, "PROCESSORS", 11, MUTED, MONO, "middle", 600)

# 카드 좌표 (Zone 안쪽 16px 패딩, 전부 4의 배수)
C_GIT = (400, 136, 528, 72)
C_UP = (400, 268, 248, 72)
C_PG = (664, 268, 264, 72)

C_OBJ = (400, 416, 248, 84)
C_ETC = (664, 416, 264, 84)

C_RED = (400, 572, 256, 76)
C_NOTE = (672, 572, 256, 76)

# 좌측 프로세서 y 중앙
Y_P0A = C_GIT[1] + C_GIT[3] // 2  # 172
Y_P0B = C_UP[1] + C_UP[3] // 2    # 304
Y_P1 = C_OBJ[1] + C_OBJ[3] // 2   # 458
Y_P2 = C_RED[1] + C_RED[3] // 2   # 610

# 2. 직각 화살표 (노드보다 먼저 그림, 교차 0건)
# P0a -> Gitaly -> Git 저장소 디스크
d.arrow([(PX + PW, Y_P0A), (GX - 2, Y_P0A)], OK, "ok", 1.5)
d.t((PX + PW + GX) // 2, Y_P0A - 12, "gRPC", 11.5, OK, MONO, "middle", 600)

d.arrow([(GX + GW, Y_P0A), (C_GIT[0] - 2, Y_P0A)], OK, "ok", 1.5)
d.t((GX + GW + C_GIT[0]) // 2 - 4, Y_P0A - 12, "I/O", 11.5, OK, MONO, "middle", 600)

# P0b -> PostgreSQL (SQL) · 로컬 업로드 (파일) 각각 분리 (Gitaly 미경유)
Y_SQL_BUS = 248
d.arrow(
    [
        (PX + PW, Y_P0B - 20),
        (228, Y_P0B - 20),
        (228, Y_SQL_BUS),
        (C_PG[0] + C_PG[2] // 2, Y_SQL_BUS),
        (C_PG[0] + C_PG[2] // 2, C_PG[1] - 2),
    ],
    OK,
    "ok",
    1.5,
)
d.t((PX + PW + ZX) // 2, Y_SQL_BUS - 12, "SQL", 11.5, OK, MONO, "middle", 600)

d.arrow([(PX + PW, Y_P0B), (C_UP[0] - 2, Y_P0B)], OK, "ok", 1.5)
d.t((PX + PW + ZX) // 2, Y_P0B - 12, "파일", 13, OK, KR, "middle", 600)

# P1 -> Zone 2 (객체 저장소)
d.arrow([(PX + PW, Y_P1), (ZX - 2, Y_P1)], WARN, "warn", 1.5)
d.t((PX + PW + ZX) // 2, Y_P1 - 12, "객체 전송", 13, WARN, KR, "middle", 600)

# P2 -> Zone 3 (Redis)
d.arrow([(PX + PW, Y_P2), (ZX - 2, Y_P2)], BAD, "bad", 1.5)
d.t((PX + PW + ZX) // 2, Y_P2 - 12, "세션 · 큐", 13, BAD, KR, "middle", 600)

# Focal ACC 화살표: /etc/gitlab/ -> PostgreSQL (DB 복호화 키 필수)
x_key = C_PG[0] + C_PG[2] // 2  # 796
d.arrow([(x_key, C_ETC[1]), (x_key, C_PG[1] + C_PG[3] + 2)], ACC, "acc", 1.7)
d.t(x_key - 12, (C_PG[1] + C_PG[3] + C_ETC[1]) // 2 - 2, "DB 복호화 키", 13, ACC, KR, "end", 700)


def draw_storage(rect, title, sub1, sub2, col, focal=False, muted_card=False, sub1_mono=False):
    x, y, w, h = rect
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
        t_col = ACC
    elif muted_card:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, r=6)
        t_col = INK
    else:
        d.tone(x, y, w, h, col, r=6, op="12", sw=1.2)
        t_col = col
    is_ko_t = any("가" <= ch <= "힣" for ch in title)
    d.t(cx, y + 22, title, 13, t_col, KR if is_ko_t else MONO, "middle", 700)
    d.t(cx, y + 44, sub1, 11.5 if sub1_mono else 13, INK if not muted_card else MUTED, MONO if sub1_mono else KR, "middle", 500)
    if sub2:
        is_ko_2 = any("가" <= ch <= "힣" for ch in sub2)
        d.t(cx, y + 64 if h < 80 else y + 68, sub2, 13 if is_ko_2 else 11.5, MUTED, KR if is_ko_2 else MONO, "middle", 400)


def draw_proc(y_mid, title, sub1, h=68):
    y = y_mid - h // 2
    d.o.append(f'<rect x="{PX}" y="{y}" width="{PW}" height="{h}" rx="6" fill="{PAPER}"/>')
    d.tone(PX, y, PW, h, INFO, r=6, op="12", sw=1.2)
    is_ko_t = any("가" <= ch <= "힣" for ch in title)
    d.t(PCX, y + 26, title, 11.5 if not is_ko_t else 13, INK, KR if is_ko_t else MONO, "middle", 700)
    d.t(PCX, y + 48, sub1, 13, INFO, KR, "middle", 500)


# 좌측 프로세서 카드
draw_proc(Y_P0A, "Puma·WH·Shell", "Git 저장소 요청")
draw_proc(Y_P0B, "Puma · Workhorse", "메타 · 로컬 업로드")
draw_proc(Y_P1, "Workhorse · Registry", "객체 · 이미지", h=72)
draw_proc(Y_P2, "Puma · Sidekiq", "세션 · 작업 큐", h=72)

# Gitaly 중계 프로세스 카드 (Git 저장소 디스크 바로 앞)
gy = Y_P0A - 34
d.o.append(f'<rect x="{GX}" y="{gy}" width="{GW}" height="68" rx="6" fill="{PAPER}"/>')
d.tone(GX, gy, GW, 68, OK, r=6, op="14", sw=1.2)
d.t(GCX, gy + 26, "Gitaly", 13, OK, MONO, "middle", 700)
d.t(GCX, gy + 48, "Git 전담", 13, MUTED, KR, "middle", 500)

# Zone 1 카드 (기본 백업 포함)
draw_storage(C_GIT, "Git 저장소 디스크", "bare Git · 로컬 SSD · NFS 미지원", "bundle · 400 GB↑ 별도 전략", OK)
draw_storage(C_UP, "로컬 업로드", "gitlab-rails/uploads", "로컬 저장 시 포함", OK, sub1_mono=True)
draw_storage(C_PG, "PostgreSQL", "메타 · 암호화 변수", "pg_dump · 100 GB↑ 별도 전략", OK)

# Zone 2 카드 (별도 백업 필수)
draw_storage(C_OBJ, "S3 객체 저장소", "업로드 · 아티팩트 · LFS · Registry", "버저닝 · 복제 필수", WARN)
draw_storage(C_ETC, "/etc/gitlab/", "gitlab-secrets.json · gitlab.rb", "backup-etc 분리 보관", ACC, focal=True, sub1_mono=True)

# Zone 3 카드 (기본 백업 제외)
draw_storage(C_RED, "Redis (메모리·큐)", "세션 TTL · 캐시 · Sidekiq 잡", "기본 백업 미포함", BAD)
draw_storage(C_NOTE, "정합 조건 · 기타 제외", "백업 시 대기·실행 잡 비움", "/etc/ssh/ · 전역 훅도 미포함", MUTED, muted_card=True)

# 3. 범례
d.legend(
    LEG_Y,
    [
        ("핵심 프로세스", INFO),
        ("기본 백업 포함", OK),
        ("외부 별도 백업", WARN),
        ("암호화 키 분리 (핵심)", ACC),
        ("기본 백업 제외", BAD),
    ],
)

out_path = ASSETS / "01-01.state-storage-map.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

# 타입 스펙: type-deployment
# 04-02 §3 Docker 호스트 바인드 마운트 3경로 + 백업/보안 볼륨과 미마운트 컨테이너 레이어 유실 경계
"""04-02 Docker GitLab 바인드 마운트와 백업 출력 경계 — 도식 생성기.

실행: cd write/07_devops/docs/gitlab/_assets && python3 -B _gen/gen-04-02.docker-volume-mounts.py
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO, esc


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

# 좌·우 배포 존 좌표 (모두 4의 배수)
ZONE_Y = 104
ZONE_H = 440
HOST_X, HOST_W = 20, 396
CONT_X, CONT_W = 544, 396
NODE_PAD_X = 16
NODE_W = HOST_W - 2 * NODE_PAD_X  # 364
HOST_NX = HOST_X + NODE_PAD_X  # 36
CONT_NX = CONT_X + NODE_PAD_X  # 560

ROW_Y0 = 132
ROW_H = 56
ROW_STRIDE = 68  # 56 + 12

LEG_Y = ZONE_Y + ZONE_H + 24  # 568
H = LEG_Y + 48  # 616


def draw_node(d, x, y, w, h, title, sub, color, focal=False, title_kr=False, sub_kr=True):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 6, "1C", 1.6)
    else:
        d.tone(x, y, w, h, color, 6, "12", 1.1)
    t_fam = KR if title_kr else MONO
    s_fam = KR if sub_kr else MONO
    t_col = ACC if focal else (BAD if color == BAD else INK)
    d.t(cx, y + h // 2 - 5, title, 13 if title_kr else 12, t_col, t_fam, "middle", 600)
    d.t(cx, y + h // 2 + 16, sub, 13 if sub_kr else 11, MUTED, s_fam, "middle", 400)


d = D13(
    W,
    H,
    "GITLAB · DOCKER VOLUME MOUNTS & BACKUP PATHS",
    "Docker GitLab 호스트 바인드 마운트와 백업 경로 매핑",
    "호스트 /srv/gitlab/{config,logs,data} 와 선택 백업 볼륨·--backup-path 보안 볼륨이 컨테이너 /etc/gitlab, /var/log/gitlab, /var/opt/gitlab, /var/opt/gitlab/backups, /secret/gitlab/backups 에 연결되는 구조와 미마운트 레이어 소실 경계",
    lead="--backup-path 출력 시 /secret/gitlab/backups 를 마운트해야 컨테이너 교체 뒤에도 키 백업이 남습니다",
)

# 1. 배포 존 구획 (배경 → 존 → 화살표 → 노드 z-order)
d.zone(HOST_X, ZONE_Y, HOST_W, ZONE_H, "HOST OS · $GITLAB_HOME=/srv/gitlab", size=12, c=MUTED)
d.zone(CONT_X, ZONE_Y, CONT_W, ZONE_H, "DOCKER CONTAINER · gitlab-ce/ee 19.7", size=12, c=MUTED)

# 2. 행 좌표
ys = [ROW_Y0 + i * ROW_STRIDE for i in range(6)]
mids = [y + ROW_H // 2 for y in ys]

# 3. 직각 화살표 (존 경계 횡단)
gap_cx = (HOST_NX + NODE_W + CONT_NX) // 2  # (400 + 560) // 2 = 480

# Rows 0..2: 기본 바인드 마운트 (Host -> Container)
for i, lab in [(0, "bind 마운트"), (1, "bind 마운트"), (2, "bind 마운트")]:
    d.arrow([(HOST_NX + NODE_W, mids[i]), (CONT_NX, mids[i])], INFO, "info", 1.5)
    d.t(gap_cx, mids[i] - 10, lab, 13, INFO, KR, "middle", 600)

# Row 3: 백업 아카이브 중첩 마운트 (Container -> Host)
d.arrow([(CONT_NX, mids[3]), (HOST_NX + NODE_W, mids[3])], OK, "ok", 1.5)
d.t(gap_cx, mids[3] - 10, "tar 출력", 13, OK, KR, "middle", 600)

# Row 4 (Focal): 별도 보안 백업 볼륨 (Container -> Host)
d.arrow([(CONT_NX, mids[4]), (HOST_NX + NODE_W, mids[4])], ACC, "acc", 1.8)
d.t(gap_cx, mids[4] - 10, "키 tar 출력", 13, ACC, KR, "middle", 700)

# 4. 호스트 측 노드 (Rows 0..4)
draw_node(d, HOST_NX, ys[0], NODE_W, ROW_H, "/srv/gitlab/config", "gitlab.rb · gitlab-secrets.json · ssl/", INFO, sub_kr=False)
draw_node(d, HOST_NX, ys[1], NODE_W, ROW_H, "/srv/gitlab/logs", "Puma · Gitaly · NGINX 로그", INFO)
draw_node(d, HOST_NX, ys[2], NODE_W, ROW_H, "/srv/gitlab/data", "PostgreSQL · Gitaly · data/backups/", INFO, sub_kr=False)
draw_node(d, HOST_NX, ys[3], NODE_W, ROW_H, "네트워크 백업 볼륨 (선택)", "아카이브 전용 외부 스토리지", OK, title_kr=True)
draw_node(
    d,
    HOST_NX,
    ys[4],
    NODE_W,
    ROW_H,
    "별도 보안 볼륨 (--backup-path 시 필수)",
    "컨테이너 외부 키·설정 tar 영구 보관",
    ACC,
    focal=True,
    title_kr=True,
)

# 5. 컨테이너 측 노드 (Rows 0..5)
draw_node(d, CONT_NX, ys[0], NODE_W, ROW_H, "/etc/gitlab", "backup-etc 원본 · config_backup/", INFO, sub_kr=True)
draw_node(d, CONT_NX, ys[1], NODE_W, ROW_H, "/var/log/gitlab", "서비스 런타임 로그 출력", INFO)
draw_node(d, CONT_NX, ys[2], NODE_W, ROW_H, "/var/opt/gitlab", "기본 데이터 · backups/ 아카이브", INFO)
draw_node(d, CONT_NX, ys[3], NODE_W, ROW_H, "/var/opt/gitlab/backups", "gitlab-backup create 중첩 마운트", OK)
draw_node(d, CONT_NX, ys[4], NODE_W, ROW_H, "/secret/gitlab/backups", "backup-etc --backup-path 출력", ACC)
draw_node(
    d,
    CONT_NX,
    ys[5],
    NODE_W,
    ROW_H,
    "컨테이너 쓰기 레이어 (미마운트)",
    "컨테이너 삭제·교체 시 내부 파일 소실",
    BAD,
    title_kr=True,
)

# 6. 범례
d.legend(
    LEG_Y,
    [
        ("기본 3경로 바인드", INFO),
        ("백업 중첩 마운트", OK),
        ("별도 보안 볼륨 (핵심)", ACC),
        ("미마운트 소실 위험", BAD),
    ],
)

out_path = ASSETS / "04-02.docker-volume-mounts.svg"
d.save(str(out_path))
print(f"saved: {out_path}")

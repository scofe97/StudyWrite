# 타입 스펙: type-sequence — 가운데 호스트 root(UID 0)가 왼쪽 파일시스템에서는 tmpfs 경로를 찾아 db-pass=v2 를 열고, 오른쪽 /proc 에서는 PID 4182 를 찾아 environ 의 SECRET=mysecret 을 읽는다. 두 경로가 번호(A1~A4, B1~B4)로 나란히 진행된다. focal 은 평문이 드러나는 두 응답.
# 사실 출처: 노트 §4(mount -t tmpfs, /var/lib/kubelet/pods/<UID>/volumes/kubernetes.io~secret·~csi, ps -C sh, sudo cat /proc/<PID>/environ, SECRET=mysecret, hostUsers: false 탈출 시 비특권 UID 피해 축소)
# Layout conventions: W=920 H=616, 레인 셋 폭 204(root 가 가운데), 활성화 막대 w=8, 메시지 stride 76(y=212·288·364·440), 상태 칩 y=512, 범례 y=556. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import Seq, esc, INK, MUTED, SOFT, RULE, ACC, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 616


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


class Seq12(Seq):
    """공용 dd.py 수정 없이 lead·legend·레인·메시지·상태 칩을 12~14px 한글 스택으로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(s, names, y0=104, lane_w=204):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, kr(nm), "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, kr(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 13, c, kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, kr(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in txt) + 28
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 13}" width="{w}" height="26" rx="4" fill="{PAPER}"/>')
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 13}" width="{w}" height="26" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 4, txt, 12, c, kr(txt), "middle", 600)

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


d = Seq12(
    W, H, "SEQUENCE · 12-01 §4",
    "호스트 root는 파일 마운트와 /proc 두 경로 모두에서 평문을 읽습니다",
    "호스트 root(UID 0)가 왼쪽에서는 A1~A4 로 mount -t tmpfs 를 조회해 kubelet Secret 경로를 찾고 db-pass=v2 파일을 읽는다. "
    "오른쪽에서는 B1~B4 로 ps -C sh 로 PID 4182 를 찾고 /proc/4182/environ 에서 SECRET=mysecret 을 읽는다. "
    "hostUsers: false 는 탈출 시 호스트 비특권 UID 로 피해를 줄일 뿐 탈출 자체나 호스트 root 접근을 막지 못한다.",
    lead="시작: 호스트 root(UID 0)가 워커 노드 셸에 진입해 파일(A)과 환경 변수(B)를 조회합니다.",
)

FS, RT, PR = "호스트 파일시스템", "호스트 root", "호스트 /proc"
d.lanes([(FS, "tmpfs 마운트"), (RT, "UID 0 · sudo"), (PR, "프로세스 환경")], y0=104, lane_w=204)
d.rails(488)

# 호스트 root 활성화 막대 (sequence 스펙 규약)
rx = d.LX[RT]
d.o.append(f'<rect x="{rx - 4}" y="196" width="8" height="260" fill="{INK}" fill-opacity="0.08" stroke="{MUTED}" stroke-width="0.8"/>')

ROW = [212, 288, 364, 440]
DASH = "5 4"

# 행 1 — 경로 / PID 탐색
d.msg(RT, FS, "A1 mount -t tmpfs", ROW[0], MUTED, sub="Secret tmpfs 경로 나열")
d.msg(RT, PR, "B1 ps -C sh", ROW[0], MUTED, sub="컨테이너 PID 찾기")

# 행 2 — 응답 (점선)
d.msg(FS, RT, "A2 /var/lib/kubelet/pods/…", ROW[1], MUTED, dash=DASH, sub="volumes/kubernetes.io~secret")
d.msg(PR, RT, "B2 PID 4182", ROW[1], MUTED, dash=DASH, sub="호스트 관점 sh 프로세스")

# 행 3 — 시크릿 파일 / environ 읽기
d.msg(RT, FS, "A3 cat <경로>/db-pass", ROW[2], MUTED, sub="출력 디렉토리로 접근")
d.msg(RT, PR, "B3 sudo cat /proc/4182/environ", ROW[2], MUTED, sub="환경 변수 블록 읽기")

# 행 4 — 평문 노출 (focal)
d.msg(FS, RT, "A4 db-pass=v2", ROW[3], ACC, mk="acc", dash=DASH, sub="tmpfs 메모리 평문 노출")
d.msg(PR, RT, "B4 SECRET=mysecret", ROW[3], ACC, mk="acc", dash=DASH, sub="환경 변수 평문 노출")

d.state(RT, "hostUsers: false 는 탈출 시 비특권 UID로 피해 축소", 516, INFO)

d.legend(556, [
    ("조회 명령", MUTED),
    ("평문 노출 (초점)", ACC),
    ("점선은 응답", SOFT),
    ("격리 한계", INFO),
])
d.save(str(ASSETS / "12-01.root-reads-secrets.svg"))
print("ok 12-01 root-reads-secrets")

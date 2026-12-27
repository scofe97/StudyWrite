# 타입 스펙: type-data-flow — 외부 저장소(Vault · Secrets Manager) · 컨트롤 플레인(kube-apiserver · etcd) · 워커 노드(ESO 컨트롤러 · Secrets Store CSI · kubelet · 앱 파드) 세 레인을 가로질러 db-pass=v2 가 두 경로(ESO/기본 Secret A1~A5 대 CSI 직결 B1~B2)로 파드 tmpfs 볼륨까지 흐른다. ESO 는 클러스터 안(워커 노드)에서 돌며 외부 저장소를 조회해 API 서버로 동기화한다. kubelet 은 etcd 가 아니라 kube-apiserver 에서 TLS 로 Secret 을 수신한다. focal 은 기본 평문(protobuf)과 KMS v2 봉투 암호화가 갈리는 etcd.
# 사실 출처: 노트 §3(etcd 기본 비암호화 protobuf, KMS v2 비밀 시드 기반 일회용 DEK 봉투 암호화, RBAC·네임스페이스 분리, API 서버→kubelet TLS 전송, tmpfs 볼륨 마운트, subPath 제외, 클러스터 안 ESO ExternalSecret 동기화, Secrets Store CSI Driver etcd 우회 직결·자동 순환 기본 꺼짐)
# Layout conventions: W=920 H=696, 역할 열 w=112, 3레인 y=148·248·392(h=100·144·232), 단계 헤더 y=100, 모든 좌표 4의 배수, 화살표 z-order 노드 아래 배치.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 920, 696


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """공용 dd.py 수정 없이 lead와 legend 한글 크기를 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


d = D12(
    W, H, "DATA FLOW · 12-01 §3 K8S SECRETS",
    "ESO 경로는 etcd를 거치고 CSI Driver는 tmpfs로 직결합니다",
    "외부 시크릿 저장소의 db-pass=v2 가 두 경로로 앱 파드 tmpfs 볼륨까지 전달된다. "
    "A 경로는 클러스터 안 워커 노드에서 도는 ESO 컨트롤러가 ExternalSecret 으로 조회해 kube-apiserver(RBAC·외부 KMS v2 연동)로 동기화하고 "
    "etcd(기본 평문 protobuf vs KMS v2 봉투 암호화)에 저장한 뒤, kubelet 이 kube-apiserver 로부터 TLS 로 받아 파드 tmpfs 볼륨에 마운트한다. "
    "B 경로는 Secrets Store CSI Driver 가 SecretProviderClass 로 외부 값을 직접 읽어 etcd 를 우회해 파드 tmpfs 인라인 볼륨에 바로 마운트한다.",
    lead="시작: 외부 시크릿 저장소에 새 비밀값 db-pass=v2 가 등록됩니다.",
)

LABEL_W = 112
LANES = [
    ("외부 저장소", "SECRET STORE", 148, 100, MUTED),
    ("컨트롤 플레인", "CONTROL PLANE", 248, 144, ACC),
    ("워커 노드", "WORKER NODE", 392, 232, OK),
]

STEP_HDRS = [
    (212, "01 SOURCE", False),
    (456, "02 SYNC / API", False),
    (680, "03 STORE", True),
    (820, "04 MOUNT", False),
]

# 1) 레인 배경·구분선·단계 헤더
for k, (lname, lcode, ly, lh, lcol) in enumerate(LANES):
    if k % 2 == 0:
        d.o.append(f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 16}" height="{lh}" fill="#F5F5F308"/>')
    d.line(12, ly, W - 16, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + lh // 2 - 4, lname, 12, lcol, KR, "middle", 600)
    d.t(LABEL_W // 2, ly + lh // 2 + 16, lcode, 12, SOFT, MONO, "middle")
d.line(12, 624, W - 16, 624, RULE, 0.8)
d.line(LABEL_W, 148, LABEL_W, 624, RULE, 1.0)

for cx, slab, sfocal in STEP_HDRS:
    sc = ACC if sfocal else MUTED
    sfill = f"{ACC}26" if sfocal else "#F5F5F314"
    bw = 116 if "SYNC" in slab else 104
    d.o.append(f'<rect x="{cx - bw // 2}" y="100" width="{bw}" height="28" rx="14" fill="{sfill}" stroke="{sc}" stroke-width="1.0"/>')
    d.t(cx, 118, slab, 12, ACC if sfocal else INK, MONO, "middle", 600)

# 좌표 상수 (모두 4의 배수)
EXT_X, EXT_Y, EXT_W, EXT_H = 128, 160, 168, 76     # cx=212, right=296, bot=236
API_X, API_Y, API_W, API_H = 384, 276, 148, 88     # cx=458, left=384, right=532, bot=364
ETC_X, ETC_Y, ETC_W, ETC_H = 596, 264, 168, 112    # cx=680, left=596, right=764, bot=376
ESO_X, ESO_Y, ESO_W, ESO_H = 196, 412, 144, 76     # cx=268, left=196, right=340, top=412, bot=488
KBL_X, KBL_Y, KBL_W, KBL_H = 528, 412, 152, 76     # cx=604, left=528, right=680, top=412, bot=488
POD_X, POD_Y, POD_W, POD_H = 736, 412, 168, 108    # cx=820, left=736, right=904, top=412, bot=520
CSI_X, CSI_Y, CSI_W, CSI_H = 196, 520, 200, 76     # cx=296, left=196, right=396, top=520, bot=596

# 2) 직각 커넥터 (z-order: 노드보다 먼저, 교차 0건)
# A1: EXT → ESO (클러스터 안 워커 노드의 ESO 로 수직 하강)
d.arrow([(244, EXT_Y + EXT_H + 2), (244, ESO_Y - 4)], INFO, "info", 1.5)
d.t(252, 286, "A1 조회", 12, INFO, KR, "start", 600)

# A2: ESO → API (ESO 상단에서 위로 올라가 API 좌측으로 진입)
d.arrow([(308, ESO_Y - 2), (308, 320), (API_X - 4, 320)], INFO, "info", 1.5)
d.t(346, 308, "A2 동기화", 12, INFO, KR, "middle", 600)

# A3: API → etcd (focal 화살표, 58px)
d.arrow([(API_X + API_W + 2, 320), (ETC_X - 4, 320)], ACC, "acc", 1.6)
d.t((API_X + API_W + ETC_X) / 2, 308, "A3 저장", 12, ACC, KR, "middle", 600)

# A4: API → kubelet (직각 엘보: kubelet 은 etcd 가 아니라 API 서버에서 TLS 로 수신)
d.arrow([(456, API_Y + API_H + 2), (456, 448), (KBL_X - 4, 448)], INFO, "info", 1.5)
d.t(466, 434, "A4 TLS", 12, INFO, KR, "start", 600)

# A5: kubelet → 앱 파드 (50px)
d.arrow([(KBL_X + KBL_W + 2, 448), (POD_X - 4, 448)], INFO, "info", 1.5)
d.t((KBL_X + KBL_W + POD_X) / 2, 436, "A5 마운트", 12, INFO, KR, "middle", 600)

# B1: EXT → CSI Driver (왼쪽 직각 엘보, etcd 우회)
d.arrow([(152, EXT_Y + EXT_H + 2), (152, 558), (CSI_X - 4, 558)], OK, "ok", 1.6)
d.t(162, 356, "B1 조회", 12, OK, KR, "start", 600)

# B2: CSI Driver → 앱 파드 (하단 직각 회랑 y=558)
d.arrow([(CSI_X + CSI_W + 2, 558), (820, 558), (820, POD_Y + POD_H + 4)], OK, "ok", 1.6)
d.t(608, 546, "B2 etcd 우회 · tmpfs 직결 마운트", 12, OK, KR, "middle", 600)


def card(x, y, w, h, title, subs, c=None):
    fit(title, 14, w - 12)
    for s in subs:
        fit(s, 12, w - 12)
    if c:
        d.tone(x, y, w, h, c, 6, "14", 1.1)
        tcol = c if c != INFO else INK
    else:
        d.box(x, y, w, h, "#161B22", RULE, 1.0)
        tcol = INK
    d.t(x + w / 2, y + 26, title, 14, tcol, kr(title), "middle", 600)
    for idx, s in enumerate(subs):
        d.t(x + w / 2, y + 48 + idx * 20, s, 12, MUTED, kr(s), "middle")


# 3) 노드 그리기
card(EXT_X, EXT_Y, EXT_W, EXT_H, "외부 저장소", ["Vault · Secrets Mgr", "db-pass=v2"])
card(ESO_X, ESO_Y, ESO_W, ESO_H, "ESO 컨트롤러", ["ExternalSecret", "주기 조회·동기화"], INFO)
card(API_X, API_Y, API_W, API_H, "kube-apiserver", ["RBAC · TLS", "외부 KMS v2 연동"], INFO)

# Focal 노드: etcd 저장소
d.o.append(
    f'<rect x="{ETC_X}" y="{ETC_Y}" width="{ETC_W}" height="{ETC_H}" rx="6" '
    f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(ETC_X + ETC_W / 2, ETC_Y + 26, "etcd 저장소", 14, ACC, KR, "middle", 600)
d.line(ETC_X + 14, ETC_Y + 38, ETC_X + ETC_W - 14, ETC_Y + 38, ACC, 0.8)
for idx, line in enumerate(("기본: 평문(protobuf)", "KMS v2: 봉투 암호화", "원격 KMS KEK 분리")):
    fit(line, 12, ETC_W - 20)
    d.t(ETC_X + ETC_W / 2, ETC_Y + 60 + idx * 20, line, 12, INK if idx == 0 else MUTED, kr(line), "middle")

card(CSI_X, CSI_Y, CSI_W, CSI_H, "Secrets Store CSI", ["SecretProviderClass", "인라인(순환 기본 꺼짐)"], OK)
card(KBL_X, KBL_Y, KBL_W, KBL_H, "kubelet", ["API TLS 수신·캐시", "tmpfs 볼륨 생성"], INFO)
card(POD_X, POD_Y, POD_W, POD_H, "앱 파드", ["tmpfs 메모리 볼륨", "/etc/secrets/db-pass", "subPath 갱신 제외"], OK)

d.legend(640, [
    ("ESO · K8s Secret 경로 (A1~A5)", INFO),
    ("etcd 저장 암호화 (초점)", ACC),
    ("CSI 직결 · tmpfs (B1~B2)", OK),
])
d.save(str(ASSETS / "12-01.k8s-secrets.svg"))
print("ok 12-01 k8s-secrets")

# 타입 스펙: type-sequence
# 25-01 Secrets Store CSI Driver vs Vault Agent Injector — 기동·회전 상호작용 비교
# 본문: K8s Secret을 만들지 않고 외부 SMS(Vault)에서 Pod 메모리 볼륨(tmpfs)으로
#   직접 주입하는 두 메커니즘(Secrets Store CSI Driver와 Vault Agent Injector)의
#   기동·조회·회전 시퀀스를 ALT 프래그먼트로 대조한다.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W = 960

def _ascii(t):
    return all(ord(ch) < 128 or ch in "· " for ch in t)

def seq_lanes(d, items, y0=96, lane_w=160):
    """5개 참여자 레인 — 한글 13px 목표 비율 준수."""
    d.LX = {}
    n = len(items)
    span = (d.w - 48) - lane_w
    for i, (nm, sub) in enumerate(items):
        x = 24 + lane_w / 2 + (span * i / (n - 1))
        d.LX[nm] = x
        d.box(x - lane_w / 2, y0, lane_w, 52, PAPER2, RULE, 1.0, 6)
        nm_sz = 13
        d.t(x, y0 + 22, ddx.fit(nm, nm_sz, lane_w - 10, nm), nm_sz, INK,
            MONO if _ascii(nm) else KR, "middle", 600)
        sub_sz = 11 if _ascii(sub) else 13
        d.t(x, y0 + 42, ddx.fit(sub, sub_sz, lane_w - 10, sub), sub_sz, MUTED,
            MONO if _ascii(sub) else KR, "middle")
    d.lane_top = y0 + 52
    return d.LX

def seq_msg(d, a, b, label, y, c, mk="ar", dash=None, sub=None, label_x=None):
    """ddx.msg 대체 — 한글 13px 준수, 다중 레인 횡단 시 라벨을 레인 사이 여백에 배치."""
    x1, x2 = d.LX[a], d.LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 8 * s} {y} L {x2 - 10 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = label_x if label_x is not None else (x1 + x2) / 2
    lfam = MONO if _ascii(label) else KR
    d.t(mx, y - 10, label, 13, c, lfam, "middle", 600)
    if sub:
        sfam = MONO if _ascii(sub) else KR
        d.t(mx, y + 18, sub, 11 if sfam == MONO else 13, MUTED, sfam, "middle")

# 레이아웃 y 좌표 사전 산출 (4의 배수)
Y_LANE = 96
Y_ALT_TOP = 164
Y_A = [212, 268, 324, 380, 440, 492, 544]  # Region 1 (CSI Driver) 초기 4 + 회전 3(응답 포함)
Y_DIV = 584                                 # ALT 구분선
Y_B = [632, 688, 744, 800, 860, 912, 964]   # Region 2 (Vault Agent Injector) 초기 4 + 갱신 3(응답 포함)
Y_ALT_BOT = 1004
Y_RAIL_BOT = 1016
LEG_Y = 1032
H = LEG_Y + 48  # 1080

d = D(W, H, "KUBERNETES PATTERNS · 25-01",
      "Secrets Store CSI Driver vs Vault Agent Injector",
      "K8s Secret 없이 외부 Vault에서 Pod 메모리 볼륨으로 시크릿을 주입하는 CSI Driver 경로와 Vault Agent Injector 경로의 기동·회전 상호작용을 비교합니다.",
      lead="두 방식 모두 K8s Secret을 우회해 tmpfs에 기록하며, 회전 주체(kubelet 재호출 대 Sidecar)가 갈립니다")

# ── 참여자 레인 5개 (Pod tmpfs·App 을 중앙에 배치해 좌 CSI · 우 Agent 진입) ───
actors = [
    ("API · Webhook", "Pod 생성 · 변형"),
    ("kubelet · CSI", "CSI · Provider"),
    ("Pod tmpfs · App", "공유 메모리 · 앱"),
    ("Vault Agent", "Init · Sidecar"),
    ("Vault (SMS)", "중앙 시크릿 저장소"),
]
LX = seq_lanes(d, actors, y0=Y_LANE, lane_w=160)

# ── ALT Combined Fragment 프레임 (z-order: 프레임 → 라이프라인 → 가드 마스크 → 메시지) ──
FX, FW = 24, W - 48
d.o.append(f'<rect x="{FX}" y="{Y_ALT_TOP}" width="{FW}" height="{Y_ALT_BOT - Y_ALT_TOP}" rx="6" '
           f'fill="{PAPER2}" fill-opacity="0.35" stroke="{RULE}" stroke-width="1.0"/>')

# ── 라이프라인 (가드 라벨 마스크보다 먼저 그려 선이 글자를 관통하지 않게 함) ────
for nm, x in LX.items():
    d.line(x, d.lane_top + 4, x, Y_RAIL_BOT, RULE, 1.0, "3 6")

# 상단 ALT 탭 및 경로 A 가드 (PAPER 마스크로 라이프라인 절단)
d.box(FX, Y_ALT_TOP, 52, 20, PAPER, RULE, 1.0, 4)
d.t(FX + 26, Y_ALT_TOP + 14, "ALT", 11, MUTED, MONO, "middle", 600)
guard_a = "[경로 A · Secrets Store CSI Driver — vault-database]"
ga_w = ddx.textw_tight(guard_a, 13) + 12
d.o.append(f'<rect x="{FX + 58}" y="{Y_ALT_TOP + 2}" width="{ga_w:.0f}" height="18" rx="2" fill="{PAPER}"/>')
d.t(FX + 64, Y_ALT_TOP + 15, guard_a, 13, INFO, KR, "start", 600)

# ALT 구분선 및 경로 B 가드 (PAPER 마스크로 라이프라인 절단)
d.line(FX + 8, Y_DIV, FX + FW - 8, Y_DIV, RULE, 1.0, "5 4")
guard_b = "[경로 B · Vault Agent Injector — Mutating Webhook]"
gb_w = ddx.textw_tight(guard_b, 13) + 12
d.o.append(f'<rect x="{FX + 10}" y="{Y_DIV + 6}" width="{gb_w:.0f}" height="18" rx="2" fill="{PAPER}"/>')
d.t(FX + 16, Y_DIV + 20, guard_b, 13, OK, KR, "start", 600)

# ── 활성화 막대 (초기 주입 vs 주기 회전 분리) ───────────────────────────────────
def act_bar(nm, y1, y2, c=MUTED):
    x = LX[nm]
    d.o.append(f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" fill="{PAPER2}" stroke="{c}" stroke-width="0.9"/>')

act_bar("kubelet · CSI", Y_A[0] - 4, Y_A[3] + 8, INFO)
act_bar("kubelet · CSI", Y_A[4] - 4, Y_A[6] + 8, WARN)
act_bar("Vault Agent", Y_B[1] - 4, Y_B[3] + 8, OK)
act_bar("Vault Agent", Y_B[4] - 4, Y_B[6] + 8, WARN)

# 레인 사이 중간 x (다중 레인 횡단 라벨을 라이프라인 밖 공백에 배치)
GAP_2_3 = (LX["kubelet · CSI"] + LX["Pod tmpfs · App"]) / 2
GAP_3_4 = (LX["Pod tmpfs · App"] + LX["Vault Agent"]) / 2
GAP_4_5 = (LX["Vault Agent"] + LX["Vault (SMS)"]) / 2

# ── Region 1: Secrets Store CSI Driver (A1~A6) ───────────────────────────────
seq_msg(d, "API · Webhook", "kubelet · CSI", "A1 Pod 감지 · CSI", Y_A[0], INFO, mk="info",
        sub="SecretProviderClass")
seq_msg(d, "kubelet · CSI", "Vault (SMS)", "A2 SA JWT 조회", Y_A[1], INFO, mk="info",
        sub="vault-access-sa", label_x=GAP_3_4)
seq_msg(d, "Vault (SMS)", "kubelet · CSI", "A3 시크릿 반환", Y_A[2], INFO, mk="info", dash="5 4",
        sub="database-creds", label_x=GAP_3_4)
seq_msg(d, "kubelet · CSI", "Pod tmpfs · App", "A4 tmpfs 마운트", Y_A[3], ACC, mk="acc",
        sub="database-password", label_x=GAP_2_3)
seq_msg(d, "kubelet · CSI", "Vault (SMS)", "A5 RequiresRepublish", Y_A[4], WARN, mk="warn",
        sub="2m 최소 캐시 (alpha)", label_x=GAP_3_4)
seq_msg(d, "Vault (SMS)", "kubelet · CSI", "갱신 값 반환", Y_A[5], WARN, mk="warn", dash="5 4",
        label_x=GAP_3_4)
seq_msg(d, "kubelet · CSI", "Pod tmpfs · App", "A6 tmpfs 파일 갱신", Y_A[6], WARN, mk="warn",
        sub="--enable-secret-rotation", label_x=GAP_2_3)

# ── Region 2: Vault Agent Injector (B1~B6) ───────────────────────────────────
seq_msg(d, "API · Webhook", "Vault Agent", "B1 Init·Sidecar 주입", Y_B[0], OK, mk="ok",
        sub="agent-inject", label_x=GAP_2_3)
seq_msg(d, "Vault Agent", "Vault (SMS)", "B2 Init 초기 조회", Y_B[1], OK, mk="ok",
        sub="앱 기동 전 선행", label_x=GAP_4_5)
seq_msg(d, "Vault (SMS)", "Vault Agent", "B3 시크릿·토큰 반환", Y_B[2], OK, mk="ok", dash="5 4",
        sub="리스 TTL 포함", label_x=GAP_4_5)
seq_msg(d, "Vault Agent", "Pod tmpfs · App", "B4 초기 파일 기록", Y_B[3], OK, mk="ok",
        sub="/vault/secrets/", label_x=GAP_3_4)
seq_msg(d, "Vault Agent", "Vault (SMS)", "B5 Sidecar 리스 갱신", Y_B[4], WARN, mk="warn",
        sub="주기 재조회", label_x=GAP_4_5)
seq_msg(d, "Vault (SMS)", "Vault Agent", "갱신 값 반환", Y_B[5], WARN, mk="warn", dash="5 4",
        label_x=GAP_4_5)
seq_msg(d, "Vault Agent", "Pod tmpfs · App", "B6 tmpfs 재기록", Y_B[6], WARN, mk="warn",
        sub="/vault/secrets/ 갱신", label_x=GAP_3_4)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(LEG_Y, [
    ("CSI 초기 조회", INFO),
    ("tmpfs 마운트", ACC),
    ("Agent 주입", OK),
    ("주기 회전·재기록", WARN),
])

d.save("25-01.csi-vs-injector.svg")
print("ok gen-25-01.csi-vs-injector")

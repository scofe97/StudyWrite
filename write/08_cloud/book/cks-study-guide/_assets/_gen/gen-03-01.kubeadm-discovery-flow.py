# 03-01 §1 — 기본 설정과 익명 제한(AuthenticationConfiguration) 환경에서 kubeadm join discovery 경로 대조.
# 본문 근거: 이 노트 §1 「익명 제한과 kubeadm discovery」.
# 공식 근거: kubernetes.io/docs/reference/setup-tools/kubeadm/implementation-details/#shared-token-discovery —
#            --discovery-token 은 kube-public/cluster-info ConfigMap 을 익명으로 조회해 CA 를 받는다.
#            kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-join/#turning-off-public-access-to-the-cluster-info-configmap —
#            익명 조회를 닫으면 --discovery-file 로 cluster-info.yaml 을 미리 전달해 합류한다.
# 타입 스펙: type-flowchart — Paired policy-evaluation traces(기본 설정 vs 익명 제한 상하 2트랙 실제 값 갈림길).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, PAPER, PAPER2, RULE, OK, BAD, INFO, KR, MONO

W, H = 960, 560
d = D(W, H, "CKS STUDY GUIDE · 03-01 §1",
      "익명 제한과 kubeadm join discovery 갈림길",
      "기본 설정에서는 kubeadm join --discovery-token 이 kube-public/cluster-info ConfigMap 을 익명 조회해 200 OK 로 합류한다. "
      "AuthenticationConfiguration 으로 익명 접근을 제한하면 cluster-info 익명 조회가 401 Unauthorized 로 실패하며, "
      "사전에 저장한 cluster-info.yaml 을 --discovery-file 로 전달해 익명 조회를 우회하면 합류에 성공한다.",
      "익명 접근을 좁히면 cluster-info 익명 조회가 401로 막혀 --discovery-file 로 CA 정보를 미리 넘겨야 합니다")


def oval(x, y, w, h, line1, line2, c, font1=KR, font2=KR):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{c}14" stroke="{c}" stroke-width="1.2"/>')
    if line2:
        d.t(x + w / 2, y + 24, line1, 13 if font1 == KR else 12, c, font1, "middle", 600)
        d.t(x + w / 2, y + 44, line2, 13 if font2 == KR else 12, MUTED, font2)
    else:
        d.t(x + w / 2, y + h / 2 + 5, line1, 13, c, font1, "middle", 600)


def step(x, y, w, h, title, sub, font1=KR, font2=KR):
    d.box(x, y, w, h, PAPER2, RULE, 1.0)
    d.t(x + w / 2, y + 24, title, 13, INK, font1, "middle", 600)
    d.t(x + w / 2, y + 44, sub, 13 if font2 == KR else 12, MUTED, font2)


# 경로 A: 기본 설정 (익명 cluster-info 허용)
d.box(16, 96, 928, 124, PAPER, RULE, 0.9)
d.t(32, 118, "경로 A · 기본 설정 (cluster-info 익명 조회 허용)", 13, INK, KR, "start", 600)

oval(32, 140, 192, 60, "A1 kubeadm join", "--discovery-token", INFO, KR, MONO)
d.arrow([(224, 170), (282, 170)], MUTED, "ar", 1.5)
step(284, 140, 232, 60, "A2 cluster-info 익명 조회", "kube-public/cluster-info", KR, MONO)
d.arrow([(516, 170), (582, 170)], OK, "ok", 1.6)
d.t(550, 158, "200 OK", 12, OK, MONO)
step(584, 140, 164, 60, "A3 CA·주소 확인", "공유 토큰 검증", KR, KR)
d.arrow([(748, 170), (778, 170)], OK, "ok", 1.6)
oval(780, 144, 152, 52, "노드 합류 성공", None, OK)

# 경로 B: 익명 제한 적용 (AuthenticationConfiguration)
d.box(16, 236, 928, 252, INFO + "08", INFO + "55", 0.9)
d.t(32, 258, "경로 B · 익명 제한 적용 (AuthenticationConfiguration)", 13, INFO, KR, "start", 600)

oval(32, 340, 168, 60, "B1 kubeadm join", "익명 제한 클러스터", INFO, KR, KR)
d.arrow([(200, 370), (228, 370)], MUTED, "ar", 1.5)

# 분기 마름모 (유일한 ACC focal)
DX, DY, DW, DH = 312, 370, 164, 84
d.o.append(f'<path d="M {DX} {DY - DH / 2} L {DX + DW / 2} {DY} L {DX} {DY + DH / 2} L {DX - DW / 2} {DY} Z" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(DX, DY - 4, "B2 discovery", 13, ACC, KR, "middle", 600)
d.t(DX, DY + 16, "방식 선택?", 13, ACC, KR, "middle", 600)

# B-상단: --discovery-token 실패 (401)
d.arrow([(DX, DY - DH / 2), (DX, 308), (518, 308)], BAD, "bad", 1.6)
d.t(416, 296, "--discovery-token", 12, BAD, MONO)
step(520, 280, 228, 56, "B3a cluster-info 익명 조회", "kube-public/cluster-info", KR, MONO)
d.arrow([(748, 308), (778, 308)], BAD, "bad", 1.6)
oval(780, 280, 152, 56, "401 Unauthorized", "합류 실패", BAD, MONO, KR)

# B-하단: --discovery-file 우회 (성공)
d.arrow([(DX, DY + DH / 2), (DX, 436), (518, 436)], OK, "ok", 1.6)
d.t(416, 424, "--discovery-file", 12, OK, MONO)
step(520, 408, 228, 56, "B3b cluster-info.yaml 전달", "익명 조회 우회 · CA 확인", KR, KR)
d.arrow([(748, 436), (778, 436)], OK, "ok", 1.6)
oval(780, 408, 152, 56, "노드 합류 성공", "익명 없이 완료", OK, KR, KR)

d.legend(508, [("join 시작", INFO), ("discovery 분기", ACC), ("합류 성공", OK), ("익명 차단(401)", BAD)])
d.save("03-01.kubeadm-discovery-flow.svg")

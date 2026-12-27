# 타입 스펙: type-flowchart — 일반 사용자(UID 1000)가 복사한 myping 이 Operation not permitted 로 막힌 자리에서 setuid 경로(euid=0·CapBnd 내 전부)와 setcap 경로(euid=1000·CapPrm=cap_net_raw)로 갈라지는 대조 흐름도. focal 은 분기 마름모.
# 사실 출처: 노트 §3~§4(일반 사용자 UID 1000 cp /bin/ping ./myping 시 s 비트 소멸, Operation not permitted, chown root + chmod u+s → euid=0·CapBnd 내 capability 전부·ls -l s 표시, setcap 'cap_net_raw+p' → getcap cap_net_raw=p·euid=1000·CapPrm=cap_net_raw·소켓 열 때만 CapEff 일시 상승·ls -l 무변화·getcap 등으로 확인)
# Layout conventions: W=920 H=692. 중앙 x=460, 좌우 열 x=40·512 폭 368. 수직 화살표 40px, 분기 꺾임 146px(40/146=0.27 > 0.25). 갈래 라벨을 수평선 위로 14px 띄워 text-line 해소. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 692
MID = 460
LXB, RXB, BW = 40, 512, 368
LC, RC = LXB + BW // 2, RXB + BW // 2  # 224, 696


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


lead_text = "두 길 모두 ./myping 이 동작하지만, 프로세스가 실제로 들고 도는 euid 와 capability 범위가 다릅니다."
fit(lead_text, 12, W - 24)

d = D(
    W, H, "FLOWCHART · 02-01 §4",
    "같은 ping을 setuid는 euid=0으로, setcap은 CapPrm 한 조각으로 돌립니다",
    "일반 사용자(UID 1000)가 cp /bin/ping ./myping으로 복사한 myping은 s 비트가 사라져 Operation not permitted로 막힌다. "
    "분기 마름모 왼쪽 setuid 경로(3a→4a)는 chown root와 chmod u+s로 euid=0과 CapBnd 안의 capability 전부(호스트 기본은 전체)를 얻고 ls -l에 s가 찍힌다. "
    "오른쪽 setcap 경로(3b→4b)는 setcap 'cap_net_raw+p'로 getcap에 cap_net_raw=p가 기록되며, euid=1000을 유지한 채 CapPrm=cap_net_raw만 받고 "
    "ping이 소켓을 열 때만 CapEff로 일시 상승하며 getcap 등으로 확인한다.",
    lead=lead_text,
)


def cmd_box(x, y, tag, title, cmd1, cmd2, c):
    fit(title, 14, BW - 48)
    fit(cmd1, 12, BW - 20)
    fit(cmd2, 12, BW - 20)
    d.box(x, y, BW, 84)
    d.t(x + 14, y + 25, tag, 12, c, MONO, "start", 600)
    d.t(x + BW / 2 + 6, y + 25, title, 14, INK, KR, "middle", 600)
    d.t(x + BW / 2, y + 49, cmd1, 12, INFO, MONO, "middle", 600)
    d.t(x + BW / 2, y + 71, cmd2, 12, INFO, MONO, "middle")


def res_box(x, y, c, val, sub1, sub2):
    fit(val, 14, BW - 20)
    fit(sub1, 13, BW - 20)
    fit(sub2, 13, BW - 20)
    d.tone(x, y, BW, 96, c, 6, "14", 1.2)
    d.t(x + BW / 2, y + 28, val, 14, c, kr(val), "middle", 600)
    d.t(x + BW / 2, y + 54, sub1, 13, INK, kr(sub1), "middle")
    d.t(x + BW / 2, y + 78, sub2, 13, MUTED, kr(sub2), "middle")


# ── 시작 (타원) ───────────────────────────────────────────────────────────
d.box(180, 92, 560, 52, r=20)
start_t = "시작: 일반 사용자(UID 1000) · cp /bin/ping ./myping"
fit(start_t, 14, 536)
d.t(MID, 114, start_t, 14, INK, kr(start_t), "middle", 600)
d.t(MID, 135, "복사 시 소유자 변경 · setuid(s) 비트 소멸", 13, MUTED, kr("복사 시 소유자 변경 · setuid(s) 비트 소멸"), "middle")

d.arrow([(MID, 146), (MID, 186)], SOFT, "soft", 1.3)
d.t(MID + 12, 171, "1 실행", 12, MUTED, KR, "start", 600)

# ── 막힘 (WARN: 권한 부족 거부) ───────────────────────────────────────────
d.tone(180, 190, 560, 56, WARN, 6, "14", 1.2)
d.t(MID, 213, "./myping -c 3 10.0.0.1", 13, INFO, MONO, "middle", 600)
d.t(MID, 236, "ping: socket: Operation not permitted", 13, WARN, MONO, "middle", 600)

d.arrow([(MID, 248), (MID, 288)], SOFT, "soft", 1.3)
d.t(MID + 12, 273, "2 권한 부여 분기", 12, MUTED, KR, "start", 600)

# ── 갈림길 마름모 (focal) ────────────────────────────────────────────────
DCY, DW, DH = 332, 304, 84
pts = f"{MID},{DCY-DH//2} {MID+DW//2},{DCY} {MID},{DCY+DH//2} {MID-DW//2},{DCY}"
d.o.append(f'<polygon points="{pts}" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
d.t(MID, DCY - 3, "raw 소켓 권한", 14, ACC, KR, "middle", 600)
d.t(MID, DCY + 18, "부여 방식 선택", 14, ACC, KR, "middle", 600)

# ── 좌우 분기 화살표 ─────────────────────────────────────────────────────
d.arrow([(MID - DW // 2 - 2, DCY), (LC, DCY), (LC, 396)], BAD, "bad", 1.5)
d.t((MID - DW // 2 + LC) / 2, DCY - 14, "3a setuid", 12, BAD, MONO, "middle", 600)

d.arrow([(MID + DW // 2 + 2, DCY), (RC, DCY), (RC, 396)], OK, "ok", 1.5)
d.t((MID + DW // 2 + RC) / 2, DCY - 14, "3b setcap", 12, OK, MONO, "middle", 600)

# ── 왼쪽 길: setuid ───────────────────────────────────────────────────────
cmd_box(LXB, 400, "3a", "root 소유권 + setuid", "sudo chown root ./myping", "sudo chmod u+s ./myping", BAD)
d.arrow([(LC, 486), (LC, 526)], BAD, "bad", 1.5)
d.t(LC + 12, 511, "4a 실행 시 값", 12, BAD, KR, "start", 600)
res_box(
    LXB, 530, BAD,
    "euid=0 · CapBnd 내 전부",
    "호스트 기본은 전체 root 권한 획득",
    "ls -l 에 s 표시 · 이미지 스캐너 경고",
)

# ── 오른쪽 길: setcap ─────────────────────────────────────────────────────
cmd_box(RXB, 400, "3b", "필요한 capability 만 부착", "sudo setcap 'cap_net_raw+p' ./myping", "getcap ./myping  →  cap_net_raw=p", OK)
d.arrow([(RC, 486), (RC, 526)], OK, "ok", 1.5)
d.t(RC + 12, 511, "4b 실행 시 값", 12, OK, KR, "start", 600)
res_box(
    RXB, 530, OK,
    "euid=1000 · CapPrm=cap_net_raw",
    "소켓 열 때만 CapEff 일시 상승",
    "ls -l 변화 없음 · getcap 등으로 확인",
)

d.legend(648, [("분기 (핵심)", ACC), ("거부 오류", WARN), ("과한 setuid", BAD), ("최소 권한", OK), ("실행 명령", INFO)])
d.o = [s.replace('font-size="11"', 'font-size="12"') for s in d.o]
d.save(str(ASSETS / "02-01.setuid-vs-capability.svg"))
print("ok 02-01 setuid-vs-capability")

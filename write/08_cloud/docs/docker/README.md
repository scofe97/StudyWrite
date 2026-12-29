---
title: 08_cloud/docs/docker — Docker 공식문서 정독
tags: [moc, cloud, docker, storage, volume, logging, prune, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../cmd/README.md
  - ../../../07_devops/docs/artifact/README.md
  - ../kubernetes/scheduling/01-01.노드%20압박%20축출·디스크%20관리.md
  - ../kubernetes/operations/03-06.컨테이너%20로그·kubelet%20로그%20회전.md
updated: 2026-12-29
---

# Docker 공식문서

---

> Docker 공식 문서와 Moby 소스를 1차 자료로 삼아 호스트 런타임 스토리지·로그·정리 경계를 정리하는 자리입니다. 현재 01장 한 편이 작성되어 있습니다.

## 번호별 주제

> 문서 번호는 호스트 스토리지 점유 원인의 진단과 정리 경계 순서입니다.

- **01 호스트 스토리지·로그·정리**: [01-01](01-01.Docker%20%EB%94%94%EC%8A%A4%ED%81%AC%20%EC%A0%90%EC%9C%A0%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EB%B3%BC%EB%A5%A8%C2%B7%EB%A1%9C%EA%B7%B8%C2%B7%EC%BA%90%EC%8B%9C%20%EC%A0%95%EB%A6%AC.md)에서 `/var/lib/docker` 5대 점유 주체와 Docker 29+ 분리 경로를 다룹니다. `system df` 사각지대와 `prune` 삭제 경계, 로그 로테이션·GC 위임도 정리합니다.



## 폴더 경계

> 단일 Docker 호스트의 저장소·로그·정리 원리만 이곳에서 다룹니다. CLI 사용법과 이미지 빌드·레지스트리·Kubernetes 노드 관리는 이웃 폴더가 정본입니다.

- `docker`·`docker compose`·`podman`·`nerdctl` 실행·조회 명령 시트는 [cmd/](../cmd/README.md)가 맡습니다.
- 이미지 빌드·OCI 명세·BuildKit 원격 캐시와 레지스트리 PV GC는 [07_devops/docs/artifact/](../../../07_devops/docs/artifact/README.md)가 맡습니다.
- Kubernetes 워커 노드의 kubelet GC·`DiskPressure` 축출은 [노드 압박 축출·디스크 관리](../kubernetes/scheduling/01-01.%EB%85%B8%EB%93%9C%20%EC%95%95%EB%B0%95%20%EC%B6%95%EC%B6%9C%C2%B7%EB%94%94%EC%8A%A4%ED%81%AC%20%EA%B4%80%EB%A6%AC.md)가 맡습니다.
- Kubernetes·containerd 컨테이너 로그 회전은 [컨테이너 로그·kubelet 로그 회전](../kubernetes/operations/03-06.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%A1%9C%EA%B7%B8%C2%B7kubelet%20%EB%A1%9C%EA%B7%B8%20%ED%9A%8C%EC%A0%84.md)이 맡습니다.
- OverlayFS copy-up·whiteout 커널 원리는 [OverlayFS 구조·VFS 스태킹·커널 제약](../../../02_os/docs/kernel/02-03.OverlayFS%20%EA%B5%AC%EC%A1%B0%C2%B7VFS%20%EC%8A%A4%ED%83%9C%ED%82%B9%C2%B7%EC%BB%A4%EB%84%90%20%EC%A0%9C%EC%95%BD.md)이 맡습니다.



## 관련 문서

> 이 폴더가 이어지는 상위 지도와 이웃 폴더입니다.

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 대분류 지도와 경계 기준
- [클라우드 명령어 시트](../cmd/README.md) — `docker`·`docker compose`·`podman`·`nerdctl` CLI 시트
- [07_devops/docs/artifact](../../../07_devops/docs/artifact/README.md) — 이미지 빌드·OCI 명세·레지스트리 운영

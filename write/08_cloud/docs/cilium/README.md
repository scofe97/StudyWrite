---
title: Cilium 공식문서 정독
tags: [moc, cloud, kubernetes, cilium, ebpf, service-mesh, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../istio/README.md
  - ../istio/01-03.Ambient%20%EB%AA%A8%EB%93%9C%C2%B7ztunnel%C2%B7waypoint.md
  - ../../book/cilium-up-and-running/README.md
updated: "2026-12-30"
---

# Cilium 공식문서 정독

---

> Cilium v1.20 공식 문서를 1차 자료로 삼아 eBPF 데이터패스와 Sidecarless 서비스 메시 구조를 정리하는 자리입니다. 현재 01장 한 편이 작성되어 있습니다.

## 번호별 주제

> 문서 번호는 eBPF 기반 Sidecarless 서비스 메시 구조와 대안 비교 순서입니다.

- **01 서비스 메시와 데이터패스**: [01-01](01-01.Cilium%20Sidecarless%20%EC%84%9C%EB%B9%84%EC%8A%A4%20%EB%A9%94%EC%8B%9C%EC%99%80%20Ambient%20%EB%B9%84%EA%B5%90.md)에서 사이드카 비용과 Proxy-Wasm·Sidecarless 직교 분리를 다룹니다. Cilium eBPF L3·L4 단락과 노드 공유 Envoy, Istio Ambient 격리 대조와 공존 기준도 정리합니다.



## 관련 문서

> 이 폴더가 이어지는 상위 지도와 이웃 문서입니다.

- [08_cloud/docs MOC](../README.md) — 제품별 공식 문서 폴더 규칙과 전체 목록
- [08_cloud MOC](../../README.md) — 쿠버네티스·서비스 메시 대분류 지도와 경계 기준
- [Istio 공식문서 정독](../istio/README.md) — 사이드카·Ambient 모드·WasmPlugin 공식 문서 정본
- [Cilium: Up and Running 정독 인덱스](../../book/cilium-up-and-running/README.md) — Cilium CNI·KPR·L7 정책·WireGuard·Hubble 책 정독 노트

# namecode 게시 상태 분류

이 문서는 `namecode_original` 일일 루틴의 실행 결과를 게시 성공 하나로 뭉뚱그리지 않기 위한 상태 계약입니다.

| 상태 | 의미 | 현재 확인된 원인 | 기본 처리 |
| --- | --- | --- | --- |
| `blocked` | Meta가 계정 접근을 제한함 | Instagram `OAuthException code 25 / subcode 2207050: User access is restricted` | 자동 재시도·토큰 변경 금지. 계정 제한 해소 증거가 생긴 뒤 별도 승인 |
| `unavailable` | 필요한 채널 자격 증명이나 서비스가 사용 불가 | Facebook `401 / code 190 / subcode 460` 무효·만료 토큰, 또는 비어 있는 secret | 토큰 재발급·교체는 별도 승인. unavailable을 0이나 실패로 세지 않음 |
| `failed` | 실행이 종료 오류로 끝났지만 위 분류에 해당하지 않음 | APOD 날짜 불일치 등 | 로그 원문과 실행 ID를 보존하고 원인별 수정 |
| `pending` | 원격 처리가 아직 끝나지 않았거나 poll이 timeout됨 | Instagram container `not ready`, status poll timeout | 같은 작업을 맹목적으로 재생성하지 않고 provider 상태를 확인 |
| `held` | 안전 게이트 때문에 게시하지 않음 | schedule 실행, `publish != true`, brand review 미승인 | 정상 보류. 생성·보관과 외부 게시를 분리 |
| `skipped` | 이미 존재하는 날짜 자산을 중복 방지로 보존함 | 기존 PNG/MP4 발견 | 기존 자산을 유지하고 재생성·재게시하지 않음 |
| `accepted` | provider가 ID/permalink를 반환함 | 요청 접수 또는 provider publish 응답 | 라이브 작성자·본문·미디어·permalink를 별도 검증. accepted만으로 공개 완료 처리하지 않음 |

## 구현

- `namecode_grid/publish_status.py`가 로그와 workflow outcome을 받아 위 상태를 JSON으로 기록합니다.
- `namecode-daily.yml`은 실행마다 `namecode-publication-status-<run_id>` artifact를 남깁니다.
- schedule은 계속 생성·아카이브만 수행하며 `held`로 기록됩니다.
- Facebook-only dispatch에도 `publish=true`가 없으면 job 자체가 실행되지 않습니다.
- token, token fingerprint, 원문 비밀값은 status artifact에 기록하지 않습니다.

## 운영 경계

이 브랜치의 변경은 진단·분류와 증빙 수집만 포함합니다. Instagram 접근 제한 해소, Facebook 토큰 재발급, 게시 재시도, main 병합 및 운영 dispatch는 별도 승인 없이는 수행하지 않습니다.


## Reel publish safety update (2026-12-22)

- `namecode-reel-publish.yml` now defaults `publish=false`; both Instagram and Facebook steps require explicit `publish=true`.
- Every reel dispatch writes a non-secret publication-status artifact using `publish_status.py`.
- This prevents accidental external retries while Instagram access is restricted or Facebook credentials are unavailable.
- A successful workflow run is still not publication proof; inspect channel state and live links separately.

























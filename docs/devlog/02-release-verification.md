# 《품》 개발기 02 · 공개된 1,350프레임 다시 읽기

2026년 11월 28일 · 문예화(文叡花) · 코드트리

릴스에서 음악을 고를 때는 휴대폰에 내려받은 상영본으로 시작점을 맞춘다. 이번에는 공개 릴리스 본문에 있는 영상·표지 링크를 각각 새로 내려받았다. 두 요청 모두 리디렉션을 따라 HTTP 200으로 끝났다. 그 파일을 처음부터 끝까지 디코딩하고, 첫 후렴이 30fps의 어느 프레임에 들어가는지도 다시 셌다. [v1.0.0 릴리스](https://github.com/hslcrb/embrace-tree/releases/tag/v1.0.0)

## 어떤 파일을 검수했나

| 항목 | 내려받은 바이트 | SHA-256 |
| --- | ---: | --- |
| [세로 무음 영상 MP4](https://github.com/hslcrb/embrace-tree/raw/v1.0.0/media/master/embrace-tree-1080p30-silent.mp4) | 6,440,332 | `92d4f98312952433e1525af9ecc5fc8abe13b8406fe28c852e334584d40d3bd2` |
| [세로 표지 PNG](https://github.com/hslcrb/embrace-tree/raw/v1.0.0/media/master/embrace-tree-cover.png) | 1,674,416 | `edb166dea97ca22aa199b0a021febba57a722fbd35db2aca152861e2a0816ccd` |

두 해시는 태그에 들어 있는 체크섬과 모두 일치했다. `v1.0.0`이 직접 가리키는 커밋은 `3d7596d65c2a0718748fe2f0a8cb1f111384a808`이다. 검수 이후에 개발기가 추가되어도 위 링크와 검수 대상은 이 태그에 고정된다. [출시 커밋](https://github.com/hslcrb/embrace-tree/commit/3d7596d65c2a0718748fe2f0a8cb1f111384a808) · [체크섬 원본](https://github.com/hslcrb/embrace-tree/blob/v1.0.0/media/master/SHA256SUMS.txt)

## 영상과 표지의 실측값

| 항목 | 공개 영상에서 읽은 값 |
| --- | --- |
| 재생 시간 | 45.000000초 |
| 실제 디코딩한 프레임 / 컨테이너에 기록된 프레임 | 1,350 / 1,350 |
| 화면 | 1080 × 1920픽셀, 9:16 |
| 프레임 속도 | 기준·평균 모두 30/1 fps |
| 비디오 코덱 | H.264 High Profile, Level 4.0 |
| 픽셀 형식·색상 행렬 | yuv420p · BT.709 |
| 평균 비트레이트 | 비디오 스트림 1,141,893 bit/s · MP4 전체 1,144,947 bit/s |
| 스트림 수 | 영상 1개 · 오디오 0개 |

표지는 1080 × 1920픽셀의 RGB 24비트 PNG 한 장으로 디코딩됐다. 영상 길이에 프레임 속도를 곱하면 1,350이 된다. `ffprobe -count_frames`로 읽은 프레임 수도 정확히 1,350이었다. 끝부분에 오류가 숨어 있는지 확인하려고 FFmpeg에서 `-xerror`를 켜고 영상 스트림 전체를 다시 풀었다. 종료 코드는 0, 오류 출력은 0줄이었다.

## 후렴이 들어오는 프레임

음악 선택 구간은 1998년 《사랑찾기》의 벅스 79768 기준으로 00:22.477부터 01:07.477 직전까지다. 곡에서 첫 행의 표시 시각인 22.477초를 빼면 영상 시계를 얻는다. 프레임 번호는 **0부터** 센다. 두 프레임 사이에 걸치는 큐는 그 시각 이후 첫 프레임에 놓는다. 아래 소수는 밀리초로 반올림했다. [음악 및 판본 대조](../music-sync.md) · [출시판 원시 큐](https://github.com/hslcrb/embrace-tree/blob/v1.0.0/data/cues.json)

| 노래 구간 | 곡 시계 | 영상 큐 | 첫 표시 가능 프레임 | 해당 프레임 시각 |
| --- | ---: | ---: | ---: | ---: |
| 첫 절 1행 | 00:22.477 | 00:00.000 | 0 | 00:00.000 |
| 첫 절 2행 | 00:30.697 | 00:08.220 | 247 | 00:08.233 |
| 첫 절 3행 | 00:38.499 | 00:16.022 | 481 | 00:16.033 |
| 첫 절 4행 | 00:46.301 | 00:23.824 | 715 | 00:23.833 |
| 첫 후렴 1행 · ‘품’ 등장 | 00:53.174 | 00:30.697 | 921 | 00:30.700 |
| 첫 후렴 2행 · 첫 꽃 착지 | 01:01.161 | 00:38.684 | 1,161 | 00:38.700 |

921번 프레임에서 화면에 ‘품’이 들어오고 첫 꽃이 길을 떠나기 시작한다. 첫 후렴의 표시 시각과 이 프레임의 차이는 3밀리초다. 마지막 프레임은 1,349번, 영상 시각 44.967초다. 45.000초는 파일의 끝 경계다.

전체 곡 데이터에는 벅스 16행, NetEase 49구절, 유통사 영상의 한국어 자막 63구간에서 고른 22개 대조 지점이 각각 들어 있다. 위 여섯 행에서 벅스와 영상 자막의 표시 시각 차이는 0.161~0.697초였다. 곡 속 발음을 직접 측정한 값은 따로 산출하지 않았다. 인스타그램 오디오를 선택할 때 첫 절과 첫 후렴을 둘 다 들어보는 이유다.

## 배포 경로가 바뀌어도 남는 기록

첫 공개 상태를 확인했을 때 GitHub Releases API의 `draft`는 `false`, 별도 첨부 파일 배열인 `assets`의 항목 수는 0이었다. 그 시점에도 본문에 적힌 두 링크는 출시 태그의 `media/master/`에서 실제 파일을 제공했다. 위의 디코딩과 해시 대조는 그 공개 경로로 받은 바이트에 대한 결과다. [릴리스 메타데이터](https://api.github.com/repos/hslcrb/embrace-tree/releases/tags/v1.0.0)

## 같은 검사를 다시 하는 법

FFmpeg와 Git이 설치된 환경에서 아래 명령을 실행한다. 첫 두 줄은 공개 태그의 파일을 가져오고, 나머지는 체크섬과 스트림, 프레임을 검사한다.

```sh
git clone --depth 1 --branch v1.0.0 https://github.com/hslcrb/embrace-tree.git
cd embrace-tree/media/master
sha256sum -c SHA256SUMS.txt
ffprobe -v error -count_frames -show_streams -show_format embrace-tree-1080p30-silent.mp4
ffmpeg -hide_banner -loglevel error -xerror -i embrace-tree-1080p30-silent.mp4 -map 0:v:0 -f null -
ffprobe -v error -count_frames -show_streams embrace-tree-cover.png
```

[이전 개발기 · 어깨 하나만큼의 숲](01-embrace-tree.md)


## GitHub Releases 첨부 파일 최종 검증

2026-11-28 16:44 KST에 릴리즈 에셋 API에서 다음 세 파일의 `uploaded` 상태를 확인했다. 각 첨부의 실제 다운로드 주소에서 다시 받아 SHA-256을 대조했고, 내려받은 MP4의 1,350프레임을 오류 없이 디코딩했다. 영상은 45.000초다.

| 파일 | GitHub 에셋 ID | 바이트 | SHA-256 |
| --- | ---: | ---: | --- |
| [embrace-tree-1080p30-silent.mp4](https://github.com/hslcrb/embrace-tree/releases/download/v1.0.0/embrace-tree-1080p30-silent.mp4) | 803707703 | 6,440,332 | `92d4f98312952433e1525af9ecc5fc8abe13b8406fe28c852e334584d40d3bd2` |
| [embrace-tree-cover.png](https://github.com/hslcrb/embrace-tree/releases/download/v1.0.0/embrace-tree-cover.png) | 803708370 | 1,674,416 | `edb166dea97ca22aa199b0a021febba57a722fbd35db2aca152861e2a0816ccd` |
| [SHA256SUMS.txt](https://github.com/hslcrb/embrace-tree/releases/download/v1.0.0/SHA256SUMS.txt) | 803708798 | 187 | `17a02bc0abe165a00918c55b959a1934bbc7d9e43314b682ee58c3d682b633ce` |

[공개 첨부 목록](https://github.com/hslcrb/embrace-tree/releases/tag/v1.0.0)

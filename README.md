# 품 / Embrace Tree

**한 사람 더, 들어올 자리.**

비가 온다. 누군가 젖은 소매를 쥐고 서 있다. 먼저 도착한 사람이 한 뼘 옆으로 움직이자, 마른 땅 한 조각이 생긴다. 문예화(文叡花)의 파이썬 코드트리 《품》은 그 한 뼘을 45초 동안 기르는 짧은 활판 영화다.

![비, 틈, 곁, 품으로 이어지는 여섯 장면. 두 사람이 서로에게 다가서고 복숭아빛 꽃이 핀 나무 아래 새 사람이 들어온다.](media/contact-sheet.jpg)

**[릴스용 무음 MP4 다운로드](https://github.com/hslcrb/embrace-tree/releases/download/v1.0.0/embrace-tree-1080p30-silent.mp4)** · 1080×1920 · 30 fps · 45초 · H.264

[세로 표지 PNG](https://github.com/hslcrb/embrace-tree/releases/download/v1.0.0/embrace-tree-cover.png)는 마지막 꽃그늘이 완성된 43.9초의 원본 프레임이다. [파일 검증용 SHA-256](https://github.com/hslcrb/embrace-tree/releases/download/v1.0.0/SHA256SUMS.txt)도 함께 제공한다.

[개발기](docs/devlog/01-embrace-tree.md) · [릴리즈 실측 및 검증 기록](docs/devlog/02-release-verification.md) · [음악 선택 가이드](docs/music-sync.md) · [전체 가사 표시 시간 데이터](data/cues.json) · [마지막 나무를 ASCII 평문으로 보기](media/tree.txt)

## 릴스에 음악 얹기

유리상자 2집 《사랑찾기》의 〈아름다운 세상〉을 선택한다. 벅스 3분 52초 판본의 00:22.477에서 시작해 01:07.477에서 끝난다. 영상 첫 순간에 첫 절이, **영상 30.697초에 첫 후렴과 ‘품’이** 함께 들어온다. 인스타그램의 곡 시계가 정수 초로 보이면 22.5초 근처에서 첫 절을 듣고, 후렴에서도 한 번 더 대조한다. [벅스 수록곡](https://music.bugs.co.kr/track/79768) · [유통사 공식 오디오](https://www.youtube.com/watch?v=BNcancQY99I)

| 영상 시작 | 원곡 위치 | 화면의 문장 |
| ---: | ---: | --- |
| 00:00.000 | 00:22.477 | 비가 먼저 도착했다. |
| 00:08.220 | 00:30.697 | 너는 젖은 소매를 쥐고 있었다. |
| 00:16.022 | 00:38.499 | 나는 한 뼘 옆으로 섰다. |
| 00:23.824 | 00:46.301 | 내 어깨가 조금 젖었다. |
| 00:30.697 | 00:53.174 | 그제야 네가 웃었다. |
| 00:38.684 | 01:01.161 | 한 사람 더, 들어올 자리. |

화면의 여섯 문장은 이 영화를 위해 쓴 시다. 노랫말 표시 시각은 [벅스 플레이어](https://music.bugs.co.kr/player/lyrics/T/79768)에서 얻고, 가사 확인과 다시 듣기는 [음악 가이드](docs/music-sync.md)에 연결했다.

## 직접 상영본 만들기

Python 3.10 이상과 H.264 인코딩을 지원하는 FFmpeg가 필요하다. Linux에서는 Noto CJK와 DejaVu, URW Base35 글꼴을 설치하면 제작판에 가까운 조판을 얻을 수 있다. Windows에서는 바탕·맑은 고딕·Georgia·Consolas를, macOS에서는 Apple SD 산돌고딕 Neo·Georgia·Menlo를 자동 탐색한다. 다른 로컬 글꼴은 `EMBRACE_SERIF`, `EMBRACE_SANS`, `EMBRACE_ITALIC`, `EMBRACE_MONO`에 파일 경로를 지정한다.

```sh
python -m pip install -r requirements.txt
python render.py still build/cover.png --at 43.9
python render.py ascii build/tree.txt --at 43.9
python render.py sheet build/six-scenes.jpg
python render.py video build/embrace-tree-1080p30-silent.mp4
python verify.py --video build/embrace-tree-1080p30-silent.mp4
```

장면을 그릴 때 인터넷 연결이나 음악 파일이 필요하지 않다. 셀 좌표와 시간으로 모든 요소를 다시 계산하므로 원하는 장면으로 곧장 이동할 수 있다. 시구는 `film.py`, 나무의 붓질은 `grove.py`, 마지막 꽃가지의 비행 경로는 `blossom.py`에서 바꾼다.

**기획 및 시리즈** 이호세 · 문예화(文叡花)  
**제작** OpenAI Codex 협업. GPT-6.2 Astra Ultra가 마지막 후렴의 꽃가지 안무와 해당 프레임 검증을 담당했다.  
**참고 작품** [CODE TREE / 2027](https://github.com/hslcrb/trees) · [Must Have Love ASCII](https://github.com/hslcrb/must-have-love-ascii)

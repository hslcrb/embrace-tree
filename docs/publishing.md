# 《품》 릴리즈 발행과 확인

GitHub 저장소의 `main`에는 렌더러, 개발기와 검수된 상영본이 함께 들어 있다. 배포용 파일 세 개는 [media/master](../media/master)에서 확인할 수 있다. 영상과 표지를 검증하려면 해당 디렉터리에서 아래 명령을 실행한다.

```sh
sha256sum -c SHA256SUMS.txt
```

## GitHub Release

첫 공개판 태그는 `v1.0.0`이다. 권한이 있는 계정으로 로그인한 GitHub CLI에서, 발행하려는 커밋을 체크아웃하고 다음 순서로 진행한다. 초안에 세 파일을 첨부한 뒤 공개한다. 초안이 이미 있을 경우 아래 절차를 재실행하기 전에 `gh release view v1.0.0`에서 기존 에셋을 확인한다.

```sh
gh release create v1.0.0 --target "$(git rev-parse HEAD)" --draft --title "품 / Embrace Tree · v1.0.0" --notes-file docs/release-v1.0.0.md
gh release upload v1.0.0 media/master/embrace-tree-1080p30-silent.mp4 media/master/embrace-tree-cover.png media/master/SHA256SUMS.txt
gh release view v1.0.0 --json assets,isDraft,tagName
gh release edit v1.0.0 --draft=false
gh release download v1.0.0 --dir build/release-check
(cd build/release-check && sha256sum -c SHA256SUMS.txt)
```

렌더 재현 방법은 [작품 안내](../README.md), 노래의 여섯 진입점과 릴스용 선택 구간은 [음악 시간표](music-sync.md)에 실었다.

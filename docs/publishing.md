# 릴리즈 발행

원격 이름은 `hslcrb/embrace-tree`, 첫 태그는 `v1.0.0`이다. 배포 패키지에 있는 `embrace-tree.bundle`은 커밋과 주석 태그를 담은 Git 저장소다. `source/`에는 같은 태그의 읽기용 파일이, `release/`에는 검수한 영상과 표지가 들어 있다.

로컬 저장소가 필요하면 패키지를 푼 폴더에서 아래 명령을 쓴다.

```sh
git clone -b main embrace-tree.bundle embrace-tree
git -C embrace-tree fsck
```

패키지의 `publish.py`는 현재 로그인한 GitHub 계정이 소유자와 일치하는지 확인하고, 같은 태그의 소스와 검수한 에셋을 공개한다. 파일 두 개의 SHA-256을 먼저 확인한다. 새 저장소는 공개로 생성한다. 네트워크 오류 후 다시 실행하면 이미 저장된 파일의 SHA-256을 검증하고 빠진 파일부터 올린다. 다른 프로젝트의 이력이나 기존에 이름이 같은 다른 에셋이 발견되면 해당 작업을 중단한다.

```sh
python publish.py
```

Git과 GitHub CLI가 필요하다. `gh auth status`로 계정 상태를 확인할 수 있다. GitHub Actions 사용 없이 로컬에서 발행한다.

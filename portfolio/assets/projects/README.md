# 프로젝트별 이미지 관리

이 디렉터리의 이미지는 정적 사이트에 모두 복사됩니다. 공개할 수 있는 자료만 추가합니다. 원본 영상과 조사 기록은 여기에 보관하지 않습니다.

| 프로젝트 | 홈 대표 화면 | 회고에 연결된 화면 |
| --- | --- | --- |
| DYNO | dyno-cover | dyno-full-course, dyno-lower-rope, dyno-start |
| 모가파 | mogapa-cover | mogapa-cover 전체 화면 |
| OVO | ovo-cover | ovo-gesture |
| VillyFish | jellyfish-cover | jellyfish-map |

- 대표 파일은 프로젝트 slug 뒤에 `-cover`를 붙입니다. webp, png, jpg, jpeg 순서로 찾습니다. 가로 16:9를 권장합니다. 모가파는 모바일 화면 상단을 홈에서 보여 주고 상세에서는 전체를 보여 줍니다.
- 대표 사진의 대체 텍스트는 두 언어의 `projects.json`에서 `coverAlt`로 관리합니다. 상세 상단에 별도 설명이 필요하면 `coverCaption`을 사용합니다.
- 본문 캡처는 `content/screens.json`에 섹션 ID, 확장자 없는 파일명, 실제 가로·세로 길이, 한영 대체 텍스트와 캡션을 적습니다. 같은 섹션에 두 장을 지정하면 나란히 표시됩니다. 상세 화면의 확대 링크는 해당 이미지로 연결됩니다.
- DYNO와 OVO 상세 상단에는 영상이 유지됩니다. 영상 ID는 `content/site.json`의 `videos`에서 지정합니다. 상단에 같은 이름의 MP4를 추가하면 YouTube보다 우선하며 대표 이미지는 영상 포스터로 쓰입니다. 모가파에는 직접 재생해 보는 예시가 있습니다.
- 새 사진을 넣을 때는 두 언어 모두에서 실기기, 시뮬레이터, 시안, 개발 중 자료를 구별하고 `scripts/build.py`, `scripts/check.py`를 차례로 실행합니다.

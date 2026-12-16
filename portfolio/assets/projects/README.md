# 프로젝트 이미지와 영상 교체

이 폴더에 아래 파일을 추가하면 다음 빌드에서 한국어와 영어 페이지에 함께 표시됩니다. 공개 가능한 파일만 넣어 주세요. 이 폴더의 미디어는 사이트에 공개됩니다.

| 홈과 상세 상단 | 회고 본문 | 추천 장면 |
| --- | --- | --- |
| dyno-cover | dyno-comparison | 실제 손과 홀드가 보이는 등반 화면, 벽과 배경 이동 방식 변경 전후 |
| mogapa-cover | mogapa-flow | 빠른 말하기 화면, 입력 → 음성 재생 → 최근 문구 다시 듣기 |
| ovo-cover | ovo-debug | 캐릭터와 손, 디버그 콘솔로 대기와 이동을 반복하는 장면 |
| jellyfish-cover | jellyfish-map | 해변별 예측 지도, 기준 시각과 예측 범위가 보이는 화면 |

- 이미지 확장자는 webp, png, jpg, jpeg 순으로 찾습니다. 대표 이미지는 16:9 가로 구도를 권장합니다. 세로 앱 화면은 두세 장을 나란히 배치하면 읽기 좋습니다.
- 같은 이름의 MP4를 넣으면 상세 페이지에서 동영상으로 재생합니다. 상단에 MP4를 쓸 때는 홈 썸네일용 이미지도 같이 넣어 주세요. 예를 들어 dyno-cover.webp와 dyno-cover.mp4를 함께 사용할 수 있습니다.
- 상단 MP4는 임시 YouTube 영상보다 우선합니다. 대표 이미지만 넣으면 홈에 새 이미지가 표시되고, 상세에서는 YouTube가 유지됩니다. 연결을 해제하려면 content/site.json의 videos에서 해당 항목을 지우세요.
- 이미지 설명은 content/projects.json과 content/en/projects.json의 coverAlt 및 media.alt에서 수정합니다.
- 프로필 사진은 한 단계 위 assets/profile.webp, 이력서는 assets/resume.pdf로 추가하면 홈에 자동 표시됩니다.

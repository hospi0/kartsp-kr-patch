# 아일톤 세나 카트 듀얼 스페셜 (PS1 일본판, SLPS-01659)

- 트랙 1 md5 0fa07cb39d0599e105cfd42d95d42b55. 트랙 2~8 은 음악이라 손대지 않음.
- 메뉴·제목은 원래 영문. 일본어는 `SPR1/CARD.BLK`(카드 안내 12장), `SPR2/VS*.TIM`(세나 대사 4장면), `SENNA1/2.STR`(자막)뿐. 실행 파일에 일본어 문장 없음.

## 한글판 v0.9 (2026-12-27)
- 결과 md5 69c825be96aab6798067086483443fe1
- 2편과 동영상 화면·대사가 같아 같은 번역을 씀(`tools/gfx.py`·`tools/movie.py` 공용).
- 도구 순서: mvsheet.py → movie.py SENNA1·SENNA2 → build.py → check.py → make_dist.py

## 확인 안 된 것
- 실제 화면.

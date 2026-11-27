# 마지막 볕 / The Last Light — 영상 모델용 프롬프트 팩

88초, 16샷, 24 fps, 2.39:1(1920×804를 1920×1080 레터박스에 담음). 이 문서는 Blender로 렌더한 v2 영상
(`out/film.mp4`)을 다른 영상 모델로 고도화할 때 쓰는 원본 설계서다. 수치는 모두 실제 렌더에 쓴 코드
(`film/clock.py`, `film/shots.py`, 각 모듈)에서 뽑았다. 영상에 직접 나오지 않는 배경 이야기와 인물 관계는
**[확장 설정]** 으로 표시했다. 대사와 소리는 영상에 없고, 이 문서에서 타임코드에 맞춰 새로 썼다.

타임코드는 `분:초.백분초`이고 프레임 f는 `(f − 1) / 24`초다. 예: f1512 = 1:02.96.

---

## 0. 사용법

1. **전역 스타일 블록**(§11)을 모든 샷 프롬프트 앞에 붙인다.
2. 샷 프롬프트(§8의 `PROMPT`)와 네거티브(§11)를 넣는다.
3. 이미지→영상 모델이면 `build/frames/`의 해당 샷 첫 프레임과 끝 프레임을 키프레임으로 준다(§8 표에 프레임 번호).
   영상→영상 모델이면 `out/film.mp4`를 샷 구간별로 잘라 넣는다.
4. 길이와 사건 타이밍은 바꾸지 않는다. 이 영화는 **타이밍이 곧 이야기**다(해의 고도, 그림자 길이, 충전량이 모두 시계로 계산됨).
5. 소리는 §9의 큐 시트와 §10 대사 대본을 타임코드에 맞춰 얹는다.

---

## 1. 한 줄과 주제

- **로그라인**: 해가 서쪽 능선 뒤로 넘어가기 전 마지막 24분. 용사 리아는 오늘의 마지막 햇살을 볕유리 검 '새벽날'에 모아,
  색을 먹는 등불의 심지가 된 마왕 셀루안에게 꽂아야 한다.
- **주제**: 빛은 물질이고 시간은 해의 높이다. 지는 해와 타오르는 등불, 두 빛이 만드는 그림자가 대결의 도화선이 된다.
- **핵심 이미지**: 마왕의 불꽃 그림자 속, 햇빛만 받는 **금빛 띠** 위로 파티의 그림자 네 줄이 **검은 손가락**처럼 마왕의 발치로 기어간다.
  리아의 그림자 끝이 마왕의 망토 끝에 닿는 순간(f1512) 모든 것이 움직이기 시작한다.
- **구성**: 규모 S01–S03(16초) → 격돌 S04–S05(14초) → 돌파 S06–S08(14초) → 대치 S09–S13(28초) → 결단 S14–S16(16초).
  대치와 결단이 전체의 절반(44초)이다.

---

## 2. 세계관 — 하일른(Hailn)

### 2.1 세계 규칙 (영상에 보이는 것)
1. **빛은 물질이다.** 거울로 꺾이고, 렌즈로 모이고, **볕유리(sunglass)** 에 담긴다. 인간의 마법은 곧 집광술이다.
2. **볕유리 증폭**: 볕유리는 받은 햇빛을 약 15배로 증폭해 내보낸다. 접시 패싯과 검날이 달아오르는 것으로 보인다.
3. **색을 태우는 불꽃**: 셀루안의 등불은 기름 대신 비추는 것의 **색**을 마시고 보라로 탄다. 그 불빛이 닿은 것은 색을 잃고 그를 따르는
   **빛바랜 무리(the Faded)** 가 된다. 반대로 볕유리로 모은 햇빛을 맞은 빛바랜 자는 **하얀 가루**로 부서진다.
4. **공격 가능 시간**: 등불은 해가 높을 때 돌 속에서 잠든다. 해가 기울면 켜지고, 켜지는 순간에만 서쪽 성문이 열린다.
   점화부터 일몰까지 약 **24분**만 공격할 수 있다.
5. **세 불꽃은 같은 불**: 성문 불꽃, 첨탑 꼭대기 등롱 불꽃, 마왕의 머리 불꽃이 같은 0.8 Hz 숨으로 함께 맥동한다.
6. **흔적은 남는다**: 불탄 길, 골렘 잔해, 그을음, 금빛 발자국, 색이 빠진 회색 돌은 이후 모든 샷에 같은 자리에 남는다.

### 2.2 역사와 상황
- 대륙 서쪽 끝 **그라우벤 소금벌(Grauven Saltmarch)** 은 말라 버린 바다의 바닥이다. 바닷가에는 소금 대상의 밤길을 비추던 등불탑
  **벨크라(Velkra)** 가 있었다.
- 볕유리를 처음 간 유리장인 **셀루안(Seluan)** 은 색을 태우는 불꽃을 찾아냈고, 등불이 비추는 모든 것을 가지려고 자기 몸을 심지로 묶었다.
  등불탑은 그의 몸처럼 자라 높이 440 m의 **벨크라 등롱성(Velkra Lanternhold)** 이 되었다.
- 등불이 닿는 거리는 밤마다 늘어 올해 40 km가 되었다. 마을 셋이 색을 잃었다. 왕도 **아우렌(Auren)** 까지는 80 km가 남았다.
- **태양서약 연합(Sunward Compact)** 은 추분을 택했다. 이날 해는 정서(正西)로 져서 마지막 볕이 성문 축을 따라 들어온다.
- 군대는 미끼이자 길잡이다. 계획은 하나다. **해가 지기 전에 검을 채워 심지에 꽂는다.** 실패하면 오늘 밤 등불은 두 배로 자라 왕도에 닿는다.

### 2.3 [확장 설정] 더 깊은 배경
- 셀루안의 공방은 지금도 '볕유리 길드'로 이어진다. 시엘은 그 길드의 마지막 계승자다. 길드는 200년 동안 창시자의 이름을 지우지 못했다.
- 빛바랜 무리는 죽은 자가 아니다. 색을 빼앗긴 산 사람이다. 숯빛 피부의 보라 균열은 빼앗긴 색이 등불로 흘러가는 길이다.
  그래서 햇빛에 맞으면 피가 아니라 하얀 소금 가루로 부서진다. 연합 병사들은 그것을 '돌려보낸다'고 말한다.
- 소금까마귀는 등롱성의 갈비뼈에 둥지를 튼다. 등불이 켜지면 이음매의 열을 피해 일제히 날아오른다. 소금벌 사람들에게는 해 질 녘 신호다.
- 볕유리 검은 단 한 번 가득 채워 풀어놓을 수 있다. 새벽날은 3년 동안 매일 아침 해를 받아 갈았지만, 오늘 아침까지 한 번도 차지 않았다.

---

## 3. 장소와 지리 (좌표: Z 위, 1 단위 = 1 m, +X 동쪽 = 성 방향)

| 장소 | 위치 / 크기 | 화면에서 보이는 모습 |
|---|---|---|
| 그라우벤 소금벌 | X −4000…+1700, Y ±2500, 기복 1 m 미만 | 창백한 소금 껍질, 다각형 균열, 오래된 물길, 흩어진 돌, 짙은 연무 |
| 서쪽 능선 | X −12,900, 마루 높이 338 m (원점에서 앙각 1.5°) | 해를 가리는 어두운 실루엣(#2A2630), 앞에 낮은 구릉 두 겹 |
| 남쪽 곶 Southspur | 중심 (−147, −300), 윗면 Z 30, 80×50 m, 남쪽 경사로 8 m | 절벽 75–85°, 지층, 버팀벽, 너덜, 윗면 소금 껍질. 집광 접시 12기가 선다 |
| 집광 포대 | 2열 × 6기, 접시 지름 10 m, 중심 높이 35.5 m | 광택 청동 패싯 96면, 녹청 테, 육각 받침 회전대 |
| 연합 진영 | 앞열 X −1030, 중앙 6블록 + 장창 3블록 + 남북 날개 | 크림·청동·청록 사각 대형, 깃발 |
| 불탄 길 | X −347…−7, 폭 24 m (Y ±12) | S04 광선이 남긴 검게 탄 복도. 끝까지 남는다 |
| 충돌선 | 중앙 (−347, 0) | 두 군대가 맞붙는 선 |
| 문턱 광장 | 반원 중심 (65, 0), 반지름 70, 서쪽으로 열림 | 밝은 소금돌(#B9B2A6) 육각 포석 1.2 m, 이음매에 보라 발광 |
| 협곡 고리 | 성 중심 (395, 0)에서 반지름 260–330, 바닥 −180 m | 수직 절벽, 지층, 벽 동굴의 보라 빛 |
| 다리 | X 65…135, 폭 18 m | 1경간 아치, 난간 1.2 m, 이음매가 불의 흐름을 따라 켜진다 |
| 벨크라 등롱성 | 중심 (395, 0), 최고 440 m | §3.1 |

### 3.1 벨크라 등롱성 — 성 전체가 하나의 등롱
- **드럼(기단)**: 반지름 180 m, 높이 70 m, 바깥벽 8° 경사, 짙은 현무암 블록 쌓기. 창 슬릿 772개(0.6×2 m)에서 보라 빛이 샌다.
- **버팀벽 24개**: 각도 7.5°+15°·i. 서쪽 성문 축에는 갈비뼈가 오지 않아 성문이 보인다.
- **돌 갈비뼈 24개**: 드럼 가장자리(r 186, z 70)에서 솟아 바깥으로 살짝 부풀었다가 꼭대기(r 24, z 350)에서 오므라드는 **양파형 우리**.
  단면이 14×10 m에서 5×4 m로 가늘어지고, 7 m마다 홍예석 이음이 있다. 안쪽 홈을 따라 보라 이음매가 흐른다.
- **청동 고리띠** z 150/240/310, 녹청. 고리띠 위에 구부정한 2.1 m 빛바랜 보초 60명(크기 기준점).
- **바늘탑 7개**: 우리 안쪽에 선 가늘고 긴 탑(높이 120–260 m), 끝이 바늘처럼 뾰족하다. 하늘다리로 이어진다.
- **첨탑** z 350–380(팔각), **등롱 우리** z 380–420(육각, 열린 창살 6개), 그 안의 **등롱 불꽃**, 우리를 관통해 z 440에 이르는 **바늘**.
- **서쪽 성문**: 높이 40 m, 폭 24 m의 육각 아치. 문짝이 없고 보라 불꽃(카드 16장)이 문을 채운다.
- **사슬** 24줄이 갈비뼈 사이 z 100–300에 늘어져 있다(고리 1.2 m).
- **회피**: 눈 모양, 단일 검은 가시탑, 꼭대기의 불타는 눈, 고딕 성당, 부유성, 왕관형 첨탑, 동화풍 포탑.

---

## 4. 시간과 빛 — 이 영화의 시계

### 4.1 세계 시계
- 시간 변수 **m** = 해의 윗가장자리가 능선 뒤로 사라지기까지 남은 분. m = 0은 현지 18:06, 점화는 m = 24.
- 한 샷 안에서는 실시간으로 흐르고, 컷 사이에서는 앞으로만 건너뛴다.
- 해 중심 고도 e(m) = 1.235° + 0.25°·m, 원반 반지름 0.265°, 능선 앙각 1.5°. 그림자 길이 = 키 / tan e.
- 해의 색온도 2100 + 54.17·m K (S01 3400 K → S14 2140 K).

| 샷 | m (분) | 해 고도 | 비고 |
|---|---|---|---|
| S01 | 24.03 | 7.24° | 점화 직후, 해가 아직 높다 |
| S02 | 22.0 | 6.74° | 검을 뽑는다. 충전 0 |
| S05 | 15.0 | 4.99° | 격돌 |
| S06 | 11.0 | 3.99° | 연기가 해를 가린다. 충전 0.44에서 멈춤 |
| S09 | 4.2 | 2.29° | 마왕 등장 |
| S11 | 2.49 → 2.357 | 1.86° → 1.82° | f1512에 접촉 |
| S13 | 1.10 | 1.51° | 해가 능선에 반쯤 잠김(보이는 원반 52% → 47%) |
| S14 | 0.70 | 1.41° | 원반 28.8% → 23.3%, 충전 0.76 → 1.00 |
| S15 | 0.033 → 0 | 1.24° | f1921에 해가 완전히 진다(m = 0) |
| S16 | −4.6 | — | 4.6분 뒤. 성 꼭대기(z > 258 m)만 아직 볕을 받는다 |

### 4.2 두 개의 빛
- **해**: 서쪽 정면, 금빛(#F2B35B 계열). 지면 조도가 m = 2.6에서 성문 불꽃과 정확히 1 : 1이 되도록 계산했다. 그 뒤로는 불이 이긴다.
- **성문 불꽃**: (215, 0, 20)의 보라 불(#8A5CFF), 광장에서 해와 같은 밝기가 되도록 12.5 MW로 보정했다. 0.8 Hz로 숨쉰다.
- **마왕 머리 불꽃**: 보라 #9B6BFF, 코어 #E6D6FF.

### 4.3 핵심 그림의 물리
- 마왕은 성문 불꽃과 파티 사이에 서 있다. 그래서 마왕의 **불꽃 그림자** 는 해만 받는 **금빛 띠**(폭 6–9 m)가 되어 파티 쪽으로 90 m를 덮는다.
- 마왕의 **햇빛 그림자** 는 불만 받는 **보라 띠**가 되어 성문 쪽으로 약 220 m 뻗는다.
- 파티의 그림자 네 줄은 금빛 띠 안에서 두 빛을 모두 잃어 **검은 손가락**이 된다. 손가락은 해가 낮아질수록 길어져 마왕의 발치로 기어간다.
- 리아의 머리 그림자 끝이 마왕의 망토 앞자락(X 54.0)에 닿는 순간 = 해 고도 1.8244°, m = 2.357, **f1512**(S11 마지막 프레임).
- 접촉 뒤: 보라 **펄스**가 그림자를 거슬러 40 m/s로 달려 리아에게 닿는다(f1544). 리아의 붉은 망토가 0.5초 회색으로 깜빡인다.
  이어서 폭 1.2 m의 회색 **색 빠짐(drain)** 이 그림자 선을 따라 0.38 m/s로 기어 와, 해가 지는 순간(f1921) 리아가 서 있던 자리(X 0.29)에 닿는다.

### 4.4 세 개의 시계 (관객이 그림만으로 시간을 읽게 하는 장치)
1. **해의 높이**와 능선 위에 남은 원반 비율.
2. **포석 이음매의 보라 발광** = 불이 이기는 정도(해가 질수록 강해짐).
3. **새벽날 충전선**: 칼끝에서 손잡이 쪽으로 차오르는 금빛. 무광 회색(#8D8F94) → #F2B35B → #FFD27A, 가득 차면 순백금 #FFF3D6.
   순백금은 **S14 f1817 전에는 화면 어디에도 쓰지 않는다**.

### 4.5 막별 색 (컬러 스크립트)
| 막 | 키라이트 | 안개 | 강조색 |
|---|---|---|---|
| I 규모 S01–S02 | 해 3400–3290 K | 따뜻한 연무 #C9A27E | 성 이음매 보라 #7A4BD1, 서쪽 지평 #E8A15A |
| II 격돌 S03–S05 | 3075–2905 K | 흙먼지 #A88B6E | 광선 코어 #FFE2A8, 빛바랜 균열 #7A4BD1 |
| III 돌파 S06–S08 | 2700–2420 K | 연기 #5A4A40 | 금빛 림 #F2B35B, 섬광 화살 차가운 흰색 #F4F1FF |
| IV 대치 S09–S13 | 2330–2155 K | 보라 회색 #9A8290 | 금빛 띠 #F2B35B, 보라 불 #8A5CFF, 회색 drain #8C8C8C |
| V 결단 S14–S16 | 2140–2100 K, 이후 해 없음 | 남보라 어둠 #14121F | 순백금 #FFF3D6(f1817부터), 충돌 아크 금 #FFD27A 대 보라 #9B6BFF |

---

## 5. 인물

얼굴은 언제나 가려진다(후드, 투구, 베일, 역광). 머리카락은 없다. 카메라는 얼굴에 4 m보다 가까이 가지 않는다.

### 5.1 리아 탄 (Ria Tann) — 주인공, 새벽날의 주인
- 키 1.72 m, 날씬한 체형. 크림(#EDE3CF) 갑옷에 금 트림(#C9A24A), 가죽(#4A3528). 카울 후드, 왼쪽만 큰 비대칭 견갑,
  **왼어깨에 붉은 반망토**(#A3322A, 1.1 m), 크림 허리띠 겉옷. 등에 칼집.
- **새벽날(Dawnedge)**: 1.3 m 볕유리 검(날 1.0 m). 빈 상태는 무광 회색. 충전되면 칼끝부터 금빛이 차오른다.
- **볕걸음**: 50 m/s 돌진. 2.5 m마다 금빛 발자국을 남기고, 잔상 셋이 따라온다.
- 움직임: 단정하고 짧다. 달릴 때 6 m/s, 걸을 때 1.1 Hz.
- 행동: S02 회색 검을 뽑아 해에 든다 → S06 달린다 → S10 1 m/s로 전진한다 → S12 펄스에 움찔한다 → S14 칼끝을 초점에 댄다 → S15 돌진해 일격.
- [확장 설정] 24세. 소금 대상 길잡이 집안의 딸로, 어릴 적 아직 대상의 등불이던 벨크라를 보며 자랐다. 고향 마을 하란은 색을 잃은 세 마을 중 하나라,
  빛바랜 무리 속에 아는 얼굴이 있다. 그래서 칼을 휘두르는 대신 해를 기다리는 쪽을 택했다. 말수가 적고, 결정은 빠르다.

### 5.2 고르반 (Gorvan) — 방패, 반사막이
- 키 1.98 m, 가장 큰 사각 실루엣. 청록(#1F5C5A) 누비 겉옷과 사슬, 청동(#8C6A3A) 견갑·투구·트림. 가로 시야 틈이 있는 **상자형 풀헬름**.
- **탑방패** 2.1×1.1 m: 앞면은 볼록한 청동 거울(돋을 장식, 육각 테, 녹청), 뒷면은 어두운 판재와 리벳.
- **반사막이**: 방패를 기울여 햇빛을 목표로 꺾는다. 방패 법선 = normalize(목표 방향 − 해 진행 방향).
- 행동: S02 방패를 든다 → S07 반사광으로 골렘 심장을 맞힌다 → S10–S12 무릎을 꿇고 방패를 해에 모로 세운다(그림자가 먼저 닿지 않게)
  → S14 방패를 땅에 박아 첫 반사를 만든다.
- [확장 설정] 41세. 연합 거울방패병 대장. 리아의 아버지와 함께 대상 호위를 서던 전우로, 리아에게는 보호자이자 스승이다.
  이네를 전쟁고아로 거둬 키웠다. 말보다 방패가 먼저 나간다.

### 5.3 시엘 (Siel) — 렌즈
- 키 1.85 m, 중성적. 사프란 로브(#D99A2B)에 세로 주름, 높은 깃, 베일(#E9D7B0), 놋쇠(#B08D57).
- **고리 렌즈 지팡이**: 2.6 m 지팡이 끝에 지름 2.2 m의 얇은 유리 고리 렌즈. 초점은 렌즈 중심에서 1.3 m 앞.
- 행동: S11 렌즈를 천천히 들어 올린다 → S14 초점을 그을음에서 칼끝으로 옮긴다(local 34–52, 0.75초에 걸쳐 부드럽게).
- [확장 설정] 나이를 알 수 없다. 셀루안이 세운 볕유리 길드의 마지막 계승자. 리아와 3년 동안 새벽날을 함께 갈았다.
  창시자의 기술로 창시자를 끝내야 한다는 사실을 안다. 렌즈를 다룰 때만 손이 떨리지 않는다.

### 5.4 이네 (Ine) — 섬광 화살
- 키 1.62 m, 가장 작다. 이끼색(#3E5634)과 가죽(#5C4632), 작은 후드. 1.5 m 리커브 활, 거울 조각 촉.
- **섬광 화살**: 0.5초 동안 차가운 흰빛(400 W 점광원)을 터뜨린다.
- 행동: S06 연기 속에 섬광을 쏜다(f778 발사, f781 폭발) → S15 향로 사슬을 끊는다(f1873 발사, f1895 명중, 54 m, 60 m/s).
- [확장 설정] 19세. 왕도 아우렌의 정찰 궁수. 고르반이 거둔 아이다. 파티에서 가장 어리고 가장 말이 많다. 리아와는 자매처럼 투닥거린다.

### 5.5 마왕 셀루안 (Seluan) — 색을 먹는 등불의 심지
- 키 7.2 m(인간의 4배). 모든 동작은 인간보다 2배 느리고(프루드 스케일링), 1.5초 이상 걸린다.
- 비례: 다리 3.2 m, 몸통 2.0 m, 목과 등롱 머리 1.4 m. 팔 3.4 m로 허벅지 중간까지 온다. 손가락은 0.6 m의 단단한 마디.
- **깃 우리**: 어깨 위로 30–40° 바깥으로 휜 쇠 갈비 6개(폭 4.6 m, 높이 1.8 m). 성 갈비뼈의 축소판이고 보라 가장자리 빛이 난다.
- **머리**: 육각 쇠 우리(높이 1.4 m, 폭 1.0 m) 안에서 보라 불꽃이 탄다. 깃과 머리 사이에 0.4 m 목 틈이 있다.
- **망토**: 어깨 4 m에서 밑단 9 m로 넓어지는 종 모양, 길이 14 m(뒤로 6.8 m가 끌린다). 가슴 아래로 앞이 갈라져 긴 다리가 보인다.
  슬레이트 비늘 3,200장(#2C2A33, 가장자리 #7A4BD1)이 덮고, 비늘 물결이 2 m/s로 아래로 흐른다.
- **지팡이와 향로**: 오른손에 꼬인 9 m 지팡이. 머리 아래 3 m 사슬에 축소 등롱(향로)이 주기 3.475초로 흔들린다.
  흔들림 끝점마다 마왕 앞에 반지름 6 m의 **보라 호 결계**가 0.3초 켜진다.
- 움직임: 가슴이 0.2 Hz로 1% 숨쉰다. 고개 8° 기울이기, 오른손 들기(1.5초), 지팡이 막기. 이것이 전부다.
- 등장(S09): 성문 불꽃이 안으로 빨려 들어 다리를 건너오고, 그 자리에서 아래부터 위로 응축된다. 응축 경계선이 보라-흰빛으로 빛난다.
- **회피**: Siren Head류 크리처, 소울류 보스, 사우론. 무릎까지 오는 팔, 거대한 눈 모양은 쓰지 않는다.
- [확장 설정] 200년 전 볕유리를 처음 간 유리장인. 아름다운 것을 영원히 비추고 싶어 했다. 지금은 비추는 것을 마시지 않으면 꺼진다.
  목소리는 그가 삼킨 사람들의 목소리가 겹친 낮은 합창이다. 시엘의 렌즈에서 자기 손기술을 알아본다.

### 5.6 관계도 [확장 설정]
```
             (전우의 딸 / 보호)                (거둔 아이)
  고르반 ───────────────────── 리아        고르반 ──────── 이네
                                │                            │
                (3년 함께 검을 갈다)                  (자매 같은 동료)
                                │                            │
                              시엘 ──────────────────────── 리아
                                │
              (길드 창시자 ↔ 마지막 계승자, 같은 기술)
                                │
                             셀루안 ── (등불이 리아의 고향 하란의 색을 마셨다) ── 리아
```

---

## 6. 군대와 괴물

| 진영 / 유닛 | 수 | 모습 | 하는 일 |
|---|---|---|---|
| 연합 거울방패병 | 2,400 | 1.75 m 사슬갑옷, 볼록한 원형 청동 거울방패 1.1 m | S02 뒷줄부터 0.15초 간격으로 방패를 머리 위로 해 쪽 14° 기울여 든다(번쩍임) |
| 장창병 | 1,200 | 4.5 m 창 | 장창 3블록 |
| 남·북 날개 | 1,600 + 1,600 | 창과 방패 혼성 | 측면 |
| 기병 쐐기 | 200 × 2 | 말과 기수 | 11 m/s, 북쪽 쐐기가 f625에 (−330, +260)으로 측면 돌입 |
| 포대 승무원·기수 | 72 + 40 | 깃발 4 m: 크림 바탕, 청록 수평선 위 청동 반원(빛살 없음) | 깃발은 늘 +X(동쪽)로 휜다 |
| 빛바랜 종 | 6,400 | 2.1 m, 구부정, 팔은 허벅지 중간까지, 숯빛 피부(#1E1C22)에 보라 균열 | 협곡 서쪽 호를 넘어 쏟아져 서쪽으로 퍼진다 |
| 슬래그 사냥개 | 400 | 1.4 m 사족 | 질주 |
| 돌무덤 골렘 | 5 | 18 m, 각진 현무암 바위 30개를 보라 사슬 심장이 묶는다. 윗면에 소금 껍질 | 동작 3.16배 느림. G1이 S07에서 쓰러진다 |
| 소금까마귀 | 1,500 | 어두운 새(#2A2630), 날개폭 3 m | 갈비뼈에 앉아 있다가 이음매가 지나가는 순간 무리로 이륙한다 |

- **사망**: 햇빛 광선에 맞은 빛바랜 자는 2초 뒤 아래에서 위로 12프레임 동안 디졸브되고, 가루 분출과 함께 **재 더미**가 영구히 남는다.
- **정지 파면**: S12에서 마왕이 손을 들면(f1537) 200 m/s로 정지 파면이 퍼진다. 충돌선(−347)의 빛바랜 무리는 f1585에, 연합은 0.5초 뒤 f1597에 멈춘다.
  빛바랜 자는 모두 돌아서서 광장을 본다. S13·S16에서 양군은 얼어붙은 채 문턱을 향해 있다.

---

## 7. 스토리 (비트별 인과)

1. **점화 (S01)**: 해가 7°일 때 첨탑의 등롱이 켜진다(f40). 보라 이음매가 갈비뼈를 따라 98 m/s로 내려오고, 지나가는 높이마다 소금까마귀가 날아오른다.
   이음매가 드럼에 닿은 다음 프레임(f134)에 서쪽 성문 불꽃이 켜진다. 성문이 열렸다. 화면 아래 연합 7천은 점일 뿐이다.
2. **빈 칼 (S02)**: 리아가 텅 빈 회색 새벽날을 뽑아 해에 든다. 칼끝에 첫 금빛이 맺힌다(충전 0.004). 뒤에서 방패벽이 뒷줄부터 해를 향해 들린다.
3. **쏟아짐 (S03)**: 협곡 서쪽 가장자리를 넘어 빛바랜 무리가 넘친다. 골렘 머리 다섯이 솟는다.
4. **집광 (S04)**: 남쪽 곶의 접시 12기가 동시에 돌아 광선 12줄이 한 점으로 모인다(f409). 그 점이 102 m/s로 (−7, 0)에서 (−347, 0)까지 쓸고 간다.
   맞은 자는 2초 뒤 가루 더미가 되고, **불탄 길**이 남는다. 광선은 마지막 10프레임에 걸쳐 잦아든다(f489).
5. **격돌 (S05)**: 크레인이 선회하는 가운데 중앙에서 두 군대가 맞붙는다(f529). 먼지는 맞닿은 곳에서만 일어나 양 끝으로 번진다.
   불탄 길이 검은 복도로 적을 가른다. f625에 북쪽 기병 쐐기가 측면을 친다.
6. **연기와 섬광 (S06)**: 파티가 불탄 길을 달린다. 연기 기둥이 해를 가리자(f751) 충전선이 0.44에서 멈추고 칼끝의 일렁임이 꺼진다.
   이네가 연기 속으로 섬광 화살을 쏘아(f778) 연기를 안에서 밝힌다(f781).
7. **첫 증명 (S07)**: 골렘 G1이 주먹을 내리친다(f875 착지). 고르반이 방패를 기울여 햇빛을 심장에 꽂는다(f896). 보라 사슬 고리 24개가 차례로 백열하고,
   사슬이 끊어진다(f955). 바위 30개가 쏟아진다. **햇빛이 보라를 이긴다는 첫 증명.**
8. **문턱 (S08)**: 골렘 잔해 옆을 지나 연기를 벗어나자 해가 돌아오고 충전선이 다시 차오른다(0.57). 크레인이 올라 드럼·갈비뼈·등롱이 한 화면에 선다.
9. **마왕 (S09)**: 성문 불꽃이 안으로 빨려 든다(f1069–1093). 광장이 해만 받는 금빛으로 바뀐다. 불의 흐름이 다리를 건너와(f1081–1153)
   그 자리에서 마왕이 아래부터 응축된다(f1153–1189). 성문 불꽃이 다시 켜진다(f1177–1201). 파티 그림자 끝은 아직 마왕 22 m 앞.
10. **손가락 (S10)**: 수직 부감. 금빛 띠 안 검은 손가락 넷이 1 m/s로 전진한다. 남은 간격 11.2 m → 5.7 m. 마왕 동쪽으로 보라 띠.
11. **정적과 접촉 (S11)**: 8초의 정적. 세 불꽃이 함께 숨쉬고 결계 호가 1.74초마다 켜진다. 시엘이 렌즈를 든다. 리아의 그림자 끝이 0.96 m를 기어
    마지막 프레임(**f1512**)에 망토 끝에 닿는다. 접촉 직전 결계는 꺼져 있어 접촉만 보인다.
12. **반응 (S12)**: 보라 펄스가 그림자를 거슬러 달려 리아에게 닿는다(f1544). 망토가 회색으로 깜빡이고 리아가 움찔한다. 회색 drain이 기어 오기 시작한다.
    마왕이 오른손을 든다(f1537–1573). 정지 파면이 전장을 지나가 모든 빛바랜 자가 멈추고 광장을 본다.
13. **반쯤 잠긴 해 (S13)**: 180 mm 망원. 능선에 반쯤 잠긴 해가 고르반의 방패와 리아의 칼 사이, 가슴 높이에 걸린다. 넷은 완전한 실루엣이다.
    화면 하단에 회색 drain이 리아에게 기어 온다(X 25.4 → 23.5).
14. **릴레이 (S14)**: 고르반이 방패를 박는다. 해 → 방패 → 시엘의 렌즈 → 칼끝. 초점이 땅을 그을리며 지나가다(f1745–1769) 칼날을 타고 칼끝으로 올라간다.
    충전 0.76 → 1.00(f1769–1817). **f1817, 처음으로 순백금.**
15. **결단 (S15)**: 이네의 화살이 향로 사슬을 끊는다(f1895). 향로가 3.4 m 떨어져 착지(f1915)하고 결계가 무너진다. 같은 순간 리아가 볕걸음으로 돌진한다
    (f1895–1919, 금빛 발자국과 잔상). f1921, 새벽날이 지팡이와 부딪치는 순간 **해가 완전히 진다**(m = 0). 백색 섬광(+4 EV), 세 불꽃이 2초 동안 꺼질 듯 흔들린다.
    drain은 리아가 떠난 자리에 닿는다. 암전.
16. **4.6분 뒤 (S16)**: 검정에서 페이드인. 평원은 어둡고 양군은 문턱을 향해 얼어 있다. 성 아래는 푸른 그늘, z 258 m 위만 금빛이다.
    성문에서 금빛 균열이 120 m/s로 오른다(f1993). 볕 경계선을 지나며 세 배로 밝아지고(f2041), 등롱 우리에 닿는다(f2065). 첨탑 불꽃이 격렬히 흔들린다.
    **불이 꺼졌는지는 보여 주지 않는다.** 암전(f2101–2112).

---

## 8. 샷별 상세

각 샷: 프레임·타임코드·길이, 카메라(위치 → 바라보는 점, 렌즈, 움직임), 사건(전역 프레임), 영상 모델용 영어 프롬프트, 소리, 대사.
카메라 화면 방향 규칙: 대치 샷의 측면 카메라는 늘 남쪽(−Y)에 있어 **파티는 화면 왼쪽, 마왕은 오른쪽**이다.

### S01 — 점화 | f1–144 | 0:00.00–0:06.00 (6.0초) | 막 I
- 카메라: (−4100, −300, 40) → (395, 0, 210), 135 mm, 6초 동안 18 m 천천히 전진하며 살짝 틸트업. 성까지 약 4.5 km.
- 사건: f40 등롱 점화 → 보라 이음매가 갈비뼈를 타고 내려옴(f40–133), 까마귀 이륙 → f134 성문 불꽃. 화면 하단에 연합 진영이 크림색 점 막대로 보인다.
- 빛: 해 7.2°, 3400 K. 성은 4.5 km 대기 속 어두운 보라-흑 실루엣, 하늘은 라벤더→복숭아.
```
PROMPT: Extreme telephoto establishing shot across a pale salt plain at dusk. On the horizon, 4.5 km away, a colossal
onion-shaped cage of 24 dark basalt stone ribs rising from a massive drum fortress, 440 m tall, a hexagonal lantern
cage at its top. Atmospheric haze, lavender-to-peach sky, sun behind the camera low in the west. The lantern ignites
violet; a violet glowing seam runs down every rib like liquid light; flocks of dark salt-crows burst off the ribs as
the seam passes them; at the very end a violet flame fills the hexagonal gate at the base. Tiny cream-coloured army
blocks along the bottom of frame. Slow push-in, locked horizon, anamorphic 2.39:1.
```

### S02 — 빈 칼 | f145–288 | 0:06.00–0:12.00 (6.0초) | 막 I
- 카메라: 리아 9 m 뒤, 해를 향한 축 위 (−981, −32.5, 1.3) → (−1100, −26.5, 12.6), 28 mm. local 66(f211)부터 크레인 업 → (−975, −40, 45), 연합 방패 블록을 내려다본다. 모션블러.
- 사건: f148–168 리아가 칼집에서 검을 밀어 올려 뽑고 오른쪽으로 크게 돌려 세운다 → 해를 향해 35–45°로 든다. f196–236 칼끝에 첫 금빛 별(충전 0.004).
  뒤의 방패벽이 뒷줄부터 0.15초 간격으로 들린다. 크레인이 오르면 청동 방패 수백 개가 해를 받아 번쩍인다.
- 빛: 역광 실루엣 넷, 해 6.7°, 긴 그림자가 카메라 쪽으로 뻗는다.
```
PROMPT: Backlit wide shot from behind four armoured heroes standing on a salt plain, facing a low setting sun in the
west; in front of them a vast army in square blocks raises convex bronze mirror shields overhead, row by row from the
back, flashing in the sun. The hooded swordswoman draws a long matte-grey crystal sword from her back, swings it out to
her right and lifts it toward the sun disc; a tiny first spark of gold ignites at the very tip. A tall square-helmed
shield bearer, a robed figure with a staff carrying a large ring lens held edge-on, a small hooded archer. Long shadows
stretch toward the camera. Then the camera cranes up 45 m and tilts down over glinting shield blocks and banners
leaning east in the wind.
```

### S03 — 쏟아짐 | f289–384 | 0:12.00–0:16.00 (4.0초) | 막 II
- 카메라: (−270, −840, 60) → (105, −110, 22), 135 mm 고정, 손떨림 0.05°.
- 사건: 협곡 서쪽 가장자리가 화면을 가로지르고, 숯빛 빛바랜 무리가 가장자리를 넘어 평원으로 쏟아진다. 골렘 머리 다섯이 가장자리 위로 솟아(f289) 어깨까지 올라온다(f384). 배경에 드럼과 보라 성문.
```
PROMPT: Telephoto view of a canyon rim curving across the frame at dusk; a flood of stooped charcoal-skinned humanoids
with glowing violet cracks pours over the rim onto a pale salt plain; five 18 m golems made of angular basalt boulders
bound by violet chain hearts heave themselves up over the edge; behind them the curved wall of a giant fortress drum
with a violet-lit hexagonal gate. Dusty amber haze, slight handheld drift.
```

### S04 — 집광 | f385–504 | 0:16.00–0:21.00 (5.0초) | 막 II
- 카메라: 접시 뒤 높은 곳 (−160, −345, 58) → (−177, 0, 0), 35 mm 고정. f409에 0.1° 흔들림. 모션블러.
- 사건: f409 접시 12기가 동시에 돈다 → 광선 12줄이 한 점으로 모여 (−7, 0)에서 (−347, 0)으로 102 m/s로 쓸고 간다. 맞은 자리 2초 뒤 하얀 가루 분출과 재 더미.
  연기가 동쪽으로 기운다. 광선은 f479–489에 서서히 꺼지고, 불탄 길이 남는다.
- 계산: 입사각 57.7° → 28.6°, 유효 개구 0.53 → 0.88.
```
PROMPT: From behind and above a battery of twelve 10 m concave mirror dishes of polished bronze facets on a cliff-top
plateau, at dusk. The dishes turn in unison and twelve blazing sunbeams converge onto one white-hot spot on the plain
below, which sweeps right to left across a horde of dark figures; where it passes, figures burst into white powder
and leave a straight scorched black corridor 24 m wide; smoke leans east. The beams fade over the last half second.
```

### S05 — 격돌 | f505–720 | 0:21.00–0:30.00 (9.0초) | 막 II
- 카메라: 크레인 선회. 중심 (−347, 0), 반지름 240 m, 높이 120 m, 방위 −110° → −74°(초당 4°), 바라보는 점 (−340, 120, 0). 35 mm, 모션블러.
- 사건: f529 중앙에서 두 군대가 맞닿고, 반투명 흙먼지가 맞닿는 곳에서만 일어나 6.2 m/s로 양 끝으로 번진다. 불탄 길이 검은 복도로 적을 가른다.
  f625 북쪽 기병 쐐기가 먼지 꼬리를 끌며 측면에 돌입한다. 골렘이 무리 속을 걷는다.
```
PROMPT: High aerial crane orbit over a vast salt plain battlefield at dusk: on the left, square blocks of cream and
bronze infantry and pikes; on the right, a sprawling dark horde with violet cracks; a straight black scorched corridor
splits the horde. The two lines collide at the centre and translucent dust rises only where they touch, spreading
outward along the front. A wedge of cavalry trailing dust strikes the northern flank. Two 18 m stone golems stride
through the horde casting long shadows. Slow continuous orbit, warm amber haze.
```

### S06 — 연기와 섬광 | f721–840 | 0:30.00–0:35.00 (5.0초) | 막 III
- 카메라: 파티 앞에서 6 m/s로 뒷걸음질하며 추적. (−252, 0.5, 1.6) → (−222, 0.5, 1.6), 바라보는 점은 파티 중심 높이 1.2 m. 40 mm, 모션블러.
- 사건: 파티가 불탄 길을 카메라 쪽으로 달린다(X −260 → −230). f751 거대한 연기 기둥이 해를 덮는다(충전 0.44에서 멈춤). f778 이네가 위로 쏘고,
  f781 연기 기둥 오른쪽 덩어리 안에서 섬광이 터져 연기를 안에서 차갑게 밝힌다(4갈래 반짝임). 양옆으로 싸우는 군대.
```
PROMPT: Tracking backward in front of four armoured heroes running straight toward the camera along a scorched black
corridor through a battlefield; a towering column of brown smoke behind them swallows the setting sun and the light
drops. The small archer looses an arrow upward into the smoke and a cold white star-shaped flare bursts inside the
smoke column, lighting it from within. Silhouettes, dust, motion blur, low amber light.
```

### S07 — 첫 증명 | f841–960 | 0:35.00–0:40.00 (5.0초) | 막 III
- 카메라: (−55, −10, 0.6) 낮은 고정, (−30, −6, 6)을 보다가 f897–911에 빠르게 틸트업 → (−27, 0, 11). 28 mm, 모션블러.
- 사건: 골렘 G1(18 m)이 주먹을 내리쳐 f875에 파티 앞 땅을 친다. 몸을 일으켜 심장이 높이 12 m에 선다. 고르반이 (−29, −16)에서 방패를 기울여
  f896에 햇빛을 심장에 꽂는다(입사각 47°). 사슬 고리 24개가 0.1초씩 백열하고, 심장이 떨리다 f955에 사슬이 끊어지며 바위 30개가 쏟아진다.
  배경에 거대한 우리 성과 바늘탑.
```
PROMPT: Low wide angle from the ground: an 18 m golem of dark angular basalt boulders bound by a glowing violet chain
heart slams its fist into the ground in front of three small heroes, then rears up; a shield bearer tilts a polished
bronze mirror shield and a dazzling reflected sunbeam crosses the frame into the golem's chained heart; the camera
whips up as the chain links glow white one by one, the golem shudders, the chains snap and boulders burst outward.
Behind: the colossal stone-rib cage fortress with needle towers, violet seams. Dusk, motion blur.
```

### S08 — 문턱 | f961–1056 | 0:40.00–0:44.00 (4.0초) | 막 III
- 카메라: 파티 옆 3/4 뷰 (−36, −7.5, 1.7)에서 1.5초 따라가다 크레인 업 → (−26, −6, 14), 끝 시선 (395, 0, 200). 18 mm 광각, 모션블러.
- 사건: 파티가 골렘 잔해 옆을 지나 연기에서 빠져나와 광장으로 들어선다. 해가 돌아오고 충전선이 다시 차오른다(0.57).
  크레인이 오르면 드럼, 갈비뼈, 바늘탑, 등롱 우리가 한 화면에 선다. 광장 경계에서 연무가 옅어진다.
```
PROMPT: Wide-angle camera walking beside four heroes as they step out of drifting smoke past scattered rubble onto a
vast hexagonal-paved plaza, then craning up to reveal the full colossal fortress: a 180 m-radius basalt drum with a
violet-lit hexagonal gate, 24 enormous curving stone ribs forming an onion-shaped cage, thin needle towers inside, and
a hexagonal lantern cage 440 m up. The sun breaks through again, warm gold light, the sword in the swordswoman's hand
glows faintly gold from its tip.
```

### S09 — 마왕 | f1057–1200 | 0:44.00–0:50.00 (6.0초) | 막 IV
- 카메라: 파티 뒤 (−23, −7, 1.8) → (50.1, 25.5, 3), 35 mm. local 60부터 0.5 m 달리 인.
- 사건: f1069–1093 성문 불꽃이 안으로 빨려 들어 성문이 어두워지고, 광장이 해만 받는 주황-금빛으로 바뀐다. 불의 흐름(3–5 m 높이의 보라 불꽃 리본)이
  다리를 40 m/s 남짓으로 건너와 f1153에 (55, 0)에 닿는다. 그 자리에서 마왕이 아래부터 응축된다(f1153–1189, 보라-흰 경계선이 위로 오른다).
  f1177–1201 성문 불꽃 재점화. 이동하는 불빛 때문에 모든 그림자가 돈다. 다리 이음매가 흐름을 따라 켜진다.
```
PROMPT: Over the shoulders of four heroes standing on a sunlit hexagonal plaza, facing a giant fortress gate 160 m
away. The violet flame filling the gate is sucked inward and the gate goes dark; a rolling ribbon of violet fire pours
out across a stone bridge toward the plaza, shadows swinging as it moves; where it stops, a 7.2 m figure condenses from
the ground up with a glowing violet-white edge: long legs under a split bell-shaped cloak of slate scales, a high
collar of six outward-curving iron ribs, a hexagonal iron cage for a head with violet fire inside, a 9 m twisted staff
with a small lantern censer hanging from it. The gate flame reignites behind him.
```

### S10 — 손가락 (대표 이미지) | f1201–1320 | 0:50.00–0:55.00 (5.0초) | 막 IV
- 카메라: 수직 부감 (40, 0, 165) 고정, 50 mm. 화면이 X −19…99, Y ±25 m를 덮는다.
- 사건: 파티가 X −5 → 0으로 1 m/s 전진한다. 금빛 띠(X −35…55) 안에 검은 손가락 넷, 마왕 동쪽 다리 위로 보라 띠. 그림자 길이 47.8 → 48.3 m,
  남은 간격 11.2 → 5.7 m. 띠 가장자리가 불꽃의 숨에 맞춰 떨린다. 고르반은 몸을 낮추고 방패를 해에 모로 세운다.
```
PROMPT: Perfectly top-down graphic view of a pale hexagonal-paved plaza: a long glowing gold band of sunlight runs from
the left edge to a dark bell-shaped giant on the right; inside the gold band four thin pitch-black shadow fingers
stretch from four tiny figures at the left toward the giant's feet and slowly creep forward; east of the giant a
violet band of firelit ground runs over a stone bridge into darkness. Static camera, minimal, graphic, two-colour light.
```

### S11 — 정적과 접촉 | f1321–1512 | 0:55.00–1:03.00 (8.0초) | 막 IV
- 카메라: 남쪽 높은 측면 (27, −44, 35) → (27, 0, 2), 28 mm 고정, 37° 내려다봄. 파티 왼쪽, 마왕 오른쪽.
- 사건: 정적. 세 불꽃이 0.8 Hz로 함께 숨쉰다. 망토가 성문 쪽으로 움찔한다. 시엘이 렌즈 고리를 천천히 든다. 결계 호가 1.74초마다 켜진다
  (f1344, 1386, 1427, 1469. f1498–1516은 꺼짐). 리아의 손가락 끝이 0.96 m를 기어 **f1512, 마지막 프레임에 망토 끝에 닿는다.**
  다른 손가락은 아직 닿지 않았다.
```
PROMPT: High side view of a vast plaza at the last minutes of sunset: on the left four small heroes, on the right a
7.2 m bell-shaped giant with a caged violet flame for a head; between them a gold band of sunlight with four black
shadow fingers almost touching the giant's cloak hem. Utter stillness; three violet flames (gate, tower top, the
giant's head) breathe together; a violet arc ward flickers in front of the giant every couple of seconds; the robed
figure slowly raises a large ring lens. In the final frame the longest black shadow tip touches the hem.
```

### S12 — 반응 | f1513–1608 | 1:03.00–1:07.00 (4.0초) | 막 IV
- 카메라: 마왕 뒤 높은 앵글 (90, 8, 22) → (17.6, 1.6, 0), 24 mm, 1 m 푸시 인.
- 사건: f1513부터 보라 펄스가 검은 손가락을 거슬러 달려 f1544에 리아에게 닿는다. 리아의 붉은 망토가 f1544–1556 회색으로 깜빡이고, 넷이 차례로 움찔한다.
  망토 끝에서 회색 drain이 시작된다. f1537–1573 마왕이 오른팔을 약 100°로 든다. 정지 파면이 퍼져 지평선의 골렘과 무리가 멈춘다(f1585).
  원경에 불탄 길과 골렘 잔해.
```
PROMPT: High reverse angle from behind and above the giant's caged head and slate-scaled shoulders, looking down the
plaza toward four tiny heroes: a violet pulse races back along the black shadow fingers toward them; the swordswoman's
red half-cape flashes grey; the giant slowly raises his right arm; far away on the darkening battlefield, golems and the
horde freeze and turn toward the plaza. A scorched corridor and rubble fields in the distance.
```

### S13 — 반쯤 잠긴 해 | f1609–1728 | 1:07.00–1:12.00 (5.0초) | 막 IV
- 카메라: (40, −1.2, 0.2) 땅바닥 높이 → (0, −1.2, 1.0), 180 mm f/2.8, 초점 40 m. 고정.
- 사건: 능선에 반쯤 잠긴 해(보이는 원반 52% → 47%, 화면 폭 89 px)가 고르반의 방패와 리아의 칼 사이, 가슴 높이에 걸린다. 이네는 (−3, 2.4).
  넷은 마왕의 불꽃 그림자 안이라 정면이 완전한 실루엣이다. 칼은 72% 금빛, 손잡이 쪽은 회색. 화면 하단에 회색 drain이 리아 쪽으로 기어 온다.
  지평선 띠에 아지랑이, 멀리 얼어붙은 군대의 띠.
```
PROMPT: Ground-level 180 mm telephoto, shallow depth of field: four pure black silhouettes of armoured heroes stand
against a huge half-sunk orange sun resting on a dark distant ridge; the sun sits exactly between a tall tower shield
and the swordswoman's raised sword, at chest height; the sword glows gold along most of its blade; heat shimmer on the
horizon, a band of frozen distant armies; along the bottom of frame a grey strip of colourless stone creeps toward
them. Static, silent, majestic.
```

### S14 — 릴레이 | f1729–1872 | 1:12.00–1:18.00 (6.0초) | 막 V
- 카메라: (1.6, −20, 1.6) → (1.6, 0, 2.05), 50 mm 고정. 노출 −0.8 EV.
- 사건: 고르반이 방패를 (2.0, −3.0, 0.7)에 박는다(입사각 26°). 해 → 방패 → 시엘의 렌즈 (0.8, −2.2, 2.1) → 칼끝 (0.02, −1.68, 3.01).
  f1745–1769 초점이 땅을 그을리며 지나간다(그을음 영구). f1763–1781 렌즈가 초점을 칼날을 따라 칼끝으로 올린다. 충전 0.76 → 1.00(f1769–1817).
  **f1817 칼이 처음으로 순백금(#FFF3D6)으로 피어난다**(4프레임에 걸쳐). 광선 굵기와 밝기는 해 원반 비율(28.8% → 23.3%)에 비례한다.
```
PROMPT: Medium-wide side view at dusk on a violet-lit plaza: a kneeling knight plants a convex bronze mirror shield in
the ground; a thin shaft of the last sunlight hits it and reflects into a large glass ring lens held up on a staff by a
robed figure; the lens focuses the light into a burning point that scorches a line across the stone, then climbs along
the raised sword's blade to its tip; the sword fills with gold from tip to hilt and finally blooms pure white-gold.
Deep indigo shadows, the only highlights are the beam and the blade.
```

### S15 — 결단 | f1873–1968 | 1:18.00–1:22.00 (4.0초) | 막 V
- 카메라: (20, −18, 0.6) 낮은 앵글, (35, 0, 3)에서 f1921까지 (55, 0, 4)로 약한 팬. 24 mm, 모션블러.
- 사건: f1873 이네가 쏜다 → f1895 향로 사슬이 끊어진다(54 m) → 향로가 3.4 m 떨어져 f1915 착지, 결계가 무너진다.
  f1895–1919 리아가 50 m/s 볕걸음 돌진(금빛 발자국 2.5 m마다, 잔상 셋, 은은한 금빛 윤곽) → **f1921 새벽날이 지팡이와 부딪친다. 해가 완전히 진다.**
  금빛 대 보라 아크, 백색 섬광(f1921–1926, 화면이 #FFF3D6로 탄다), 충격 먼지 고리 120 m/s, 세 불꽃이 공통 맥동을 잃고 2초 동안 꺼질 듯 흔들린다.
  f1933–1957 암전, 이후 검정.
```
PROMPT: Low wide angle beside a giant fortress gate at the moment of sunset: an arrow cuts the chain of a hanging
lantern censer, which drops and shatters a violet ward; a swordswoman dashes across the plaza at impossible speed,
leaving golden footprints and three fading golden afterimages, and strikes the giant's lowered staff with a white-gold
sword: a gold-versus-violet arc, a blinding white flash, a ring of dust blasting outward, the violet flames guttering.
Fade to black.
```

### S16 — 4.6분 뒤 | f1969–2112 | 1:22.00–1:28.00 (6.0초) | 막 V
- 카메라: (−2300, −300, 25) → (395, 0, 200), 80 mm 고정. 노출 +1 EV.
- 사건: f1969–1981 검정에서 페이드인. 어두운 평원, 문턱을 향해 얼어붙은 양군, 원경의 검은 불탄 길. 성 아래는 푸른 그늘, z 258 m 위의 갈비뼈만 금빛.
  f1993 성문에서 금빛 균열이 120 m/s로 오른다 → f2041 볕 경계선(z ≈ 259)을 지나며 세 배로 밝아진다 → f2065 등롱 우리(z 380)에 닿는다 →
  첨탑 불꽃이 격렬히 흔들린다. f2101–2112 암전.
```
PROMPT: Distant telephoto of the colossal onion-shaped stone-rib cage fortress in deep blue twilight after sunset; the
plain is dark, two vast armies stand frozen facing it; only the top of the cage still catches the last sunlight in pale
gold above a sharp boundary. From the gate at the base, a bright golden crack races upward through the stones, flares
brighter as it crosses into the sunlit band, reaches the hexagonal lantern cage at the top, and the violet flame inside
thrashes violently. Fade to black before we learn whether it went out.
```

---

## 9. 사운드 디자인 (프레임 동기)

### 9.1 원칙
- 이 영화의 소리는 **두 개의 빛을 소리로 옮긴 것**이다.
  - **볕의 음(Sun tone)**: 맑은 유리 하모닉스 + 높은 현 하모닉. 해가 낮아질수록 음역이 내려가고 얇아진다. 충전선이 오를 때 같이 오른다.
  - **등불의 숨(Lantern breath)**: 낮은 보라 드론 + 숨소리 같은 공기음. **0.8 Hz(48 BPM)** 로 부풀었다 가라앉는다. 세 불꽃의 시각 맥동과 정확히 맞춘다.
- 바람은 서풍 6 m/s로 영화 내내 같다(깃발, 망토, 연기가 모두 동쪽으로 기운다). 바람 소리가 공간의 바닥이다.
- 대치(S09–S13)는 거의 침묵이다. 소리를 덜어 낼수록 접촉(f1512)의 한 음이 커진다.
- 충돌(f1921)에서는 **모든 소리가 끊긴다**. 섬광 동안 무음, 암전 뒤 S16에서 바람만 돌아온다.

### 9.2 불꽃 숨 정점 프레임 (등불의 숨을 여기에 맞춘다)
| 샷 | 맥동 정점(전역 프레임) |
|---|---|
| S01 | 19, 49, 79, 109, 139 (성문 불꽃은 f134부터 보임) |
| S09 | 1082, 1113, 1143, 1172 |
| S10 | 1221, 1250, 1280, 1311 |
| S11 | 1344, 1374, 1404, 1434, 1464, 1494 |
| S12 | 1524, 1554, 1584 |
| S13 | 1611, 1641, 1670, 1701 |
| S14 | 1754, 1785, 1815, 1844 |
| S15 | 1898 (f1921 뒤로는 맥동이 깨져 불규칙하게 흔들림) |

결계 호가 켜지는 프레임(향로 끝점): S10 1223, 1265, 1306 / S11 1344, 1386, 1427, 1469 (1511은 접촉 때문에 꺼짐) / S12 1553, 1594 / S13 1632, 1673, 1715.
각 결계에 짧은 유리 떨림 + 낮은 '웅' 한 번(0.3초).

### 9.3 샷별 큐 시트
| 타임코드 (프레임) | 소리 |
|---|---|
| **S01** 0:00.00 (f1) | 넓은 소금벌 바람, 먼 연합군의 낮은 웅성거림. 음악: 낮은 현 드론, 볕의 음 높은 하모닉 |
| 0:01.62 (f40) | 등롱 점화: 먼 곳의 깊은 유리 '쿵'과 함께 보라 드론이 켜진다 |
| 0:01.62–0:05.50 (f40–133) | 이음매가 내려오는 소리: 유리 하모닉이 아래로 미끄러지는 글리산도. 까마귀 무리가 이음매를 따라 여러 번 터져 오른다(날갯짓 + 울음 덩어리) |
| 0:05.54 (f134) | 성문 불꽃: 낮은 '훅' 하는 점화음. 등불의 숨이 0.8 Hz로 시작 |
| **S02** 0:06.00 (f145) | 바로 가까운 바람, 천 펄럭임, 갑옷 삐걱임, 수천 명의 숨죽인 기척 |
| 0:06.13–0:07.00 (f148–168) | 칼을 뽑는 소리: 칼집을 미끄러지는 볕유리의 길고 맑은 마찰음 → 크게 돌리는 공기 가르는 소리 |
| 0:07.40–0:08.70 | 방패벽이 뒷줄부터 들리는 청동 소리의 물결(0.15초 간격으로 다가옴) |
| 0:08.13 (f196) | 칼끝의 첫 금빛: 아주 작은 유리 '띵'. 볕의 음이 한 음 켜진다 |
| 0:08.75 (f211) | 크레인 시작: 음악이 열리며 북(낮은 프레임 드럼) 한 번 |
| 0:09.50–0:12.00 | 방패의 번쩍임마다 짧은 금속 반짝임 소리, 깃발 펄럭임 |
| **S03** 0:12.00 (f289) | 먼 곳의 웅성거림이 쏟아지는 물 같은 소리로 커진다(빛바랜 무리의 마른 발소리, 숨소리 없는 군중). 골렘이 일어서는 바위 갈림음 다섯 번. 음악: 전쟁 북 96 BPM(= 불꽃 숨의 2배) |
| **S04** 0:16.00 (f385) | 고원의 바람, 접시 회전대의 거대한 기어음 준비 |
| 0:17.00 (f409) | 접시 12기가 동시에 돈다: 청동이 갈리는 '그르릉' + 광선 점화의 날카로운 '쉬익' |
| 0:17.00–0:20.33 (f409–489) | 광선 소리: 공기가 타는 지속음(지글거림 + 높은 볕의 음). 점이 지나가는 곳마다 가루 분출의 '파삭' 소리가 연쇄로 오른쪽에서 왼쪽으로 |
| 0:19.90–0:20.33 (f479–489) | 광선이 잦아들며 음이 내려간다 |
| **S05** 0:21.00 (f505) | 높은 곳의 바람, 아래에서 올라오는 전장의 큰 함성 |
| 0:22.00 (f529) | 충돌: 방패와 몸이 부딪치는 거대한 '쾅'이 중앙에서 양쪽으로 번진다(스테레오로 퍼지게) |
| 0:26.00 (f625) | 기병 돌입: 말발굽 천둥 + 충돌. 음악 최고조 |
| **S06** 0:30.00 (f721) | 가까운 달리기: 발소리, 숨, 갑옷, 망토. 옆으로 스치는 싸움 소리 |
| 0:31.25 (f751) | 연기가 해를 덮는다: 볕의 음이 뚝 끊기고 소리가 먹먹해진다(저역만 남음) |
| 0:32.38 (f778) | 활 시위 '팅' + 화살이 위로 휘파람 |
| 0:32.50 (f781) | 섬광: 차가운 유리 '핑!' + 연기 안에서 번지는 흰 소리(하이패스된 바람) |
| **S07** 0:35.00 (f841) | 골렘의 바위 몸이 움직이는 깊은 마찰음, 보라 사슬의 금속 웅웅 |
| 0:36.42 (f875) | 주먹이 땅을 친다: 지면 충격 + 소금 파편 |
| 0:37.29 (f896) | 반사광이 심장에 꽂힌다: 볕의 음 강한 지속음 + 고리가 하나씩 백열하는 유리 '팅-팅-팅'(0.1초 간격) |
| 0:37.33–0:37.92 (f897–911) | 카메라 틸트: 바람 휘익 |
| 0:39.75 (f955) | 사슬이 끊어진다: 굵은 금속 파열 + 바위 쏟아지는 굉음 |
| **S08** 0:40.00 (f961) | 연기를 빠져나오는 순간 소리가 트인다. 바람, 발소리 |
| 0:41.50 | 해가 돌아온다: 볕의 음이 다시 켜지고, 충전선이 오르는 가는 상승음 |
| 0:42.50–0:44.00 | 크레인 업: 성의 규모를 알리는 깊은 저음 패드 |
| **S09** 0:44.00 (f1057) | 거의 침묵. 바람, 멀리 성문 불꽃의 숨(정점 f1082, 1113, 1143, 1172) |
| 0:44.50–0:45.50 (f1069–1093) | 성문 불꽃이 빨려 든다: 거꾸로 재생한 불길 소리, 들이마시는 숨 |
| 0:45.00–0:48.00 (f1081–1153) | 불의 흐름이 다리를 건너온다: 낮게 구르는 불의 굉음이 오른쪽에서 가까워진다 |
| 0:48.00–0:49.50 (f1153–1189) | 마왕 응축: 수많은 목소리가 겹친 낮은 합창이 아래에서 위로 쌓이며 하나로 모인다. 비늘이 맞물리는 마른 소리 |
| 0:49.50 (f1189) | 완성: 깊은 저음 한 번 |
| 0:49.00–0:50.00 (f1177–1201) | 성문 불꽃 재점화 '훅' |
| **S10** 0:50.00 (f1201) | 바람만. 등불의 숨(정점 1221, 1250, 1280, 1311). 파티의 발소리가 아주 작게 1 m/s 박자로 |
| **S11** 0:55.00 (f1321) | 8초의 정적. 바람이 서서히 줄어든다. 등불의 숨 여섯 번(정점 1344…1494). 결계 웅웅 네 번(1344, 1386, 1427, 1469) |
| 0:58.0–1:02.9 | 가는 긴장음(높은 현 하모닉)이 아주 천천히 음높이를 올린다. 그림자 간격이 줄어드는 것과 같은 속도로 |
| **1:02.96 (f1512)** | **접촉: 마른 유리 '틱' 한 번.** 직전 0.5초는 완전한 무음(결계도 꺼져 있다) |
| **S12** 1:03.00 (f1513) | 보라 펄스: 저역에서 고역으로 휙 달려오는 소리, 포석 이음매가 차례로 '틱틱틱' 켜진다 |
| 1:04.29 (f1544) | 펄스가 리아에게 닿는다: 짧은 들숨, 천이 마르는 듯한 '사아' 소리(망토가 회색이 됨) |
| 1:04.00–1:05.50 (f1537–1573) | 마왕이 손을 든다: 합창이 한 음으로 낮게 지속 |
| 1:05.00–1:06.50 (f1561–1597) | 정지 파면: 먼 전장의 함성이 앞쪽부터 차례로 끊긴다(1585에 빛바랜 무리, 1597에 연합). 끝나면 전장 전체가 조용하다 |
| **S13** 1:07.00 (f1609) | 아지랑이의 아주 낮은 웅웅. 등불의 숨 네 번. 회색 drain이 기어 오는 마른 모래 흐르는 소리(아주 작게, 오른쪽 아래) |
| 1:09.0–1:12.0 | 볕의 음이 얇게, 반쯤 잠긴 해처럼 반만 남은 화음 |
| **S14** 1:12.00 (f1729) | 방패를 박는 금속-돌 '쿵' |
| 1:12.67–1:13.67 (f1745–1769) | 초점이 땅을 그을린다: 지글거리는 열의 선 |
| 1:13.4–1:14.2 (f1763–1781) | 렌즈가 초점을 칼끝으로 옮긴다: 유리 고리의 낮은 공명 |
| 1:13.67–1:15.67 (f1769–1817) | 충전 0.76 → 1.00: 볕의 음과 합창이 함께 상승(2초 크레셴도) |
| **1:15.67 (f1817)** | **순백금: 맑은 종소리 같은 유리 화음 한 번.** 이 영화에서 가장 밝은 소리 |
| **S15** 1:18.00 (f1873) | 활 시위 '팅', 화살 휘파람 |
| 1:18.92 (f1895) | 사슬이 끊어진다 '창' + 리아의 볕걸음 시작: 공기를 찢는 금빛 쉬익, 2.5 m마다 발자국 '탁'(빠른 연타) |
| 1:19.75 (f1915) | 향로 착지: 금속 등롱이 부서지는 소리 + 결계 유리가 깨지는 소리 |
| **1:20.00 (f1921)** | **충돌: 단 한 프레임의 거대한 타격음 → 즉시 완전한 무음.** (섬광 f1921–1926 동안 소리 없음) |
| 1:20.25–1:21.50 (f1927–1957) | 무음 속에서 아주 낮은 이명이 생겼다 사라진다. 암전 |
| **S16** 1:22.00 (f1969) | 페이드인과 함께 바람만 돌아온다. 차갑고 넓은 저녁 바람 |
| 1:23.00 (f1993) | 균열 시작: 돌 속에서 금이 가는 낮은 소리 + 위로 오르는 금빛 상승음(120 m/s 속도감) |
| 1:25.00 (f2041) | 볕 경계선 통과: 상승음이 세 배로 밝아진다(볕의 음 마지막 귀환) |
| 1:26.00 (f2065) | 등롱 우리에 닿는다: 첨탑 불꽃이 격렬히 몸부림치는 불길 + 합창의 비명 같은 불협 |
| 1:27.50–1:28.00 (f2101–2112) | 암전과 함께 모든 소리가 끊긴다. 마지막 한 박자는 무음 |

### 9.4 음악 큐
| 구간 | 내용 |
|---|---|
| M1 0:00–0:12 (S01–S02) | 저현 드론 + 유리 하모닉(볕의 음). 점화에서 보라 드론이 합류. 크레인에서 열림 |
| M2 0:12–0:30 (S03–S05) | 전쟁 북 96 BPM, 금관 없이 현과 타악. 충돌(0:22)과 기병(0:26)이 두 정점 |
| M3 0:30–0:44 (S06–S08) | 숨가쁜 현 오스티나토. 연기(0:31.25)에서 뚝 끊기고 섬광에서 차가운 고음. 골렘 사슬 파열 뒤 문턱 공개에서 넓은 저음 패드 |
| M4 0:44–1:12 (S09–S13) | 거의 음악 없음. 등불의 숨(48 BPM)과 긴장 고음만. 마왕의 합창 주제(낮은 겹 목소리)가 S09에서 처음 나온다. 접촉 직전 무음 |
| M5 1:12–1:20 (S14–S15) | 볕의 음 + 합창이 충전과 함께 상승, f1817 종소리. 돌진에서 최고조 → f1921에서 완전 차단 |
| M6 1:22–1:28 (S16) | 바람과 균열 상승음, 마지막에 볕의 음 한 번, 그리고 무음 |

---

## 10. 대사 대본 (타임코드 동기)

대사는 적게, 숨처럼. 영화의 대부분은 침묵이 말한다. 얼굴이 보이지 않으므로 모두 후드·투구 안의 목소리 또는 화면 밖 목소리다.
한국어가 기준이고 영어는 자막·더빙용이다.

| 타임코드 (프레임) | 화자 | 대사 (한국어) | English | 연기 지시 |
|---|---|---|---|---|
| 0:08.13 (f196) | 리아 | 마지막 볕이야. 전부 마셔. | Last light. Drink all of it. | 칼끝에 첫 금빛이 맺힐 때, 해를 보며 속삭임 |
| 0:09.50 (f229) | 고르반 | 방패, 들어라. | Shields. Up. | 크레인이 오르기 직전, 낮고 짧게. 뒤의 군대가 따라 외친다(웅성임) |
| 0:22.00 (f529) | (군중) | — | — | 대사 없음, 충돌의 함성 |
| 0:31.25 (f751) | 시엘 | 볕이 끊겼어. | The light's cut. | 연기가 해를 덮는 순간, 숨차게 |
| 0:32.08 (f771) | 이네 | 눈 감아요! | Eyes shut! | 활을 당기며, 빠르게 |
| 0:37.08 (f891) | 고르반 | 심장… 보인다. | The heart… I see it. | 방패를 기울이며 이를 악물고 |
| 0:41.50 (f997) | 리아 | 다시 차오른다. | It's filling again. | 해가 돌아올 때, 칼을 보며 거의 혼잣말 |
| 0:49.71 (f1194) | 셀루안 | …빛을 가져왔구나. | …You brought me light. | 응축이 끝난 직후, 겹친 목소리의 낮은 합창. 느리게 |
| 0:58.50 (f1405) | 고르반 | 움직이지 마. | Don't move. | 무릎을 꿇은 채, 숨소리보다 작게 |
| 1:00.79 (f1460) | 시엘 | 한 뼘. | One hand's breadth. | 렌즈를 들며, 거의 들리지 않게 |
| 1:02.96 (f1512) | — | — | — | 접촉. 대사 없음 |
| 1:04.29 (f1544) | 리아 | (들숨) | (a sharp breath) | 펄스가 닿는 순간, 망토가 회색으로 |
| 1:04.79 (f1556) | 셀루안 | 닿았다. 이제 그 색도 내 것이다. | It touched. Now its colour is mine. | 손을 들기 시작하며, 아주 느리게 |
| 1:09.50 (f1669) | 리아 | 반 남았어. 충분해. | Half a sun. It's enough. | 해를 보며, 흔들림 없이 |
| 1:12.08 (f1731) | 고르반 | 받아! | Take it! | 방패를 땅에 박으며 |
| 1:13.71 (f1770) | 시엘 | 칼끝에 맞춘다. | Onto the tip. | 렌즈를 돌리며, 집중해서 |
| 1:15.67 (f1817) | — | — | — | 순백금. 대사 없이 종소리만 |
| 1:17.50 (f1861) | 리아 | 이네. | Ine. | 이름만, 신호로 |
| 1:18.00 (f1873) | 이네 | (시위 소리) | (bowstring) | — |
| 1:18.92 (f1895) | 리아 | 하— | Ha— | 돌진의 짧은 기합, 숨을 뱉으며 |
| 1:20.00 (f1921) | — | — | — | 충돌. 완전한 무음 |
| 1:22.00–1:28.00 | — | — | — | S16 대사 없음. 바람만 |

[확장 설정] 셀루안의 두 대사는 같은 문장을 여러 목소리가 반 박자씩 어긋나게 따라 하는 방식으로 녹음한다. 그 목소리 중 하나는 젊은 여자의 목소리다(리아의 고향 사람).

---

## 11. 전역 스타일 블록과 네거티브

### 11.1 전역 스타일 블록 (모든 샷 앞에)
```
STYLE: Original dark-fantasy short film, cinematic stylised realism (procedural CG refined to film quality), anamorphic
2.39:1, 24 fps, filmic AgX tone mapping with medium-high contrast, subtle film grain, slight lens dispersion and soft
bloom, no lens-flare streaks. World: a dried sea bed of white salt at the last minutes of an equinox sunset; the sun
sets due west, very low (1-7 degrees), casting extremely long raking shadows. Two light sources tell the story: warm
gold sunlight (#F2B35B) versus violet colour-eating firelight (#8A5CFF). Wind blows steadily from the west: every
banner, cape, smoke plume and dust cloud leans east. Faces are always hidden by hoods, helms, veils or backlight.
Pure white-gold (#FFF3D6) appears nowhere until the sword is fully charged.
```

### 11.2 네거티브 (모든 샷)
```
NEGATIVE: visible faces, hair, text, subtitles, logos, watermarks, modern objects, guns, glass windows, eye-shaped
towers, a single black spike tower, a burning eye on a tower, gothic cathedral, floating castle, crown spires, fairy-tale
turrets, ray-burst sun emblems, Siren-Head-like creatures, knees-length arms on the giant, Souls-style bosses, Sauron,
lens flare streaks, extra limbs, characters looking at the camera, daylight blue sky, rain, snow.
```

### 11.3 일관성 체크리스트 (영상 모델 결과를 검수할 때)
- 해는 늘 서쪽(화면에서 파티 뒤 또는 왼쪽), 그림자는 늘 동쪽으로.
- 측면 샷에서 파티는 왼쪽, 마왕은 오른쪽.
- 충전량: S02 0 → S06 0.44(정지) → S08 0.57 → S11 0.71 → S13 0.76 → S14 끝 1.00. 칼의 금빛 길이가 거꾸로 줄면 안 된다.
- 불탄 길, 골렘 잔해(낮은 돌무더기 두 곳), 그을음, 금빛 발자국, 회색 drain은 생긴 뒤 계속 남는다.
- 접촉은 S11의 마지막 프레임 한 번뿐이다. 그 전에 어떤 그림자도 망토에 닿지 않는다.

---

## 12. 이 영화를 얼마나 정밀하게 짰는가

이 영상은 키프레임을 손으로 찍은 애니메이션이 아니다. **세계의 시계 하나**에서 모든 것이 계산된다.

### 12.1 설계
- 세계관과 샷 리스트는 서로 다른 관점(스펙터클 우선, 대치 우선, 제작 우선)의 제안 3개를 심사 2명이 채점해 합친 바이블(`film/BIBLE.md`)에서 나왔다.
  심사는 각 안의 물리 오류를 계산으로 지적했다(예: 집광 입사각 87°로는 빛이 모이지 않는다, 고도 2°의 해는 수평 지면을 거의 비추지 못한다).
- 원작성 검토: 기존 게임·영화와 닮은 어휘와 실루엣(예: 꺼진 자·잿빛 계열 단어, 불타는 눈 탑)을 제거 목록으로 관리했다.

### 12.2 세계 시계 (`film/clock.py`, 765줄)
- 해 고도, 원반 가시 비율, 지면 조도, 색온도, 그림자 길이를 공식으로 계산한다. 자가 검사 27개가 통과해야 렌더가 시작된다.
- 예: 접촉은 `atan(1.72 / 54.0) = 1.8244°` → m = 2.3574 → f1512. 정지 파면이 충돌선까지 2.01초. 향로 주기 2π√(3/9.81) = 3.475초.
- 충전량은 연기가 해를 가린 구간(m 10.98–9.2)을 빼고 `0.04 · ∫ v(m) dm`으로 적분한다.
- 성문 불꽃 세기는 광장 중점에서 해와 같은 지면 밝기가 되도록 흰 판으로 렌더해 비교해 12.5 MW로 보정했다.
- "리아의 그림자가 가장 먼저 닿는다"가 자가 검사에 들어 있다(고르반은 무릎, 시엘은 뒤로 물러서야 통과).

### 12.3 규모
| 항목 | 수 |
|---|---|
| 샷 / 프레임 | 16 / 2,112 (88초) |
| 코드 | 약 21,000줄(Python, bpy). 모듈: 지형 1,768 · 성 2,173 · 군대 3,910 · 인물 4,242 · 마왕 2,422 · 효과 3,088 |
| 군대 | 연합 7,200 + 기수·승무원 112, 빛바랜 무리 6,800 + 골렘 5. 포즈 뱅크, 거리별 LOD, 결정적 애니메이션(핸들러 없음) |
| 성 | 갈비뼈 24, 버팀벽 24, 바늘탑 7, 창 슬릿 772, 보초 60, 사슬 24줄 |
| 마왕 | 망토 천 시뮬 40×60, 슬레이트 비늘 3,200장, 향로 진자, 그림자 전용 실루엣 |
| 인물 | MakeHuman 기본 인체 4명 + 강체 갑옷, 망토·베일 천 시뮬을 샷마다 굽기 |
| 효과 | 집광 접시 12, 광선, 불의 흐름, 펄스, 회색 drain, 렌즈 릴레이, 잔상, 섬광, 까마귀 1,500 |
| 검수 | 스틸 검수 3회(문제 66개 → 수정 과제 41개), 움직임 검수 1회(문제 23개 → 수정 18개), 수치 측정(히스토그램, 픽셀 프로브, 프레임 차이) |
| 렌더 | EEVEE, 최종 품질 프레임당 5–30초, 두 줄 병렬로 전체 약 2.5–3시간 |

### 12.4 알려진 한계 (고도화할 때 손볼 곳)
- 인물은 절차적 갑옷을 입힌 기본 인체라 근접에서는 장난감 같은 질감이 남는다. 얼굴은 설계상 늘 가린다.
- S02의 칼 뽑기는 칼집이 등에 고정돼 칼이 끝까지 미끄러져 나오지 않는다(2프레임, 모션블러로 가림).
- S08 첫 0.5초에 망토가 흔들리다 가라앉는다.
- S10의 그림자 손가락 끝은 그림자 맵 해상도의 한계로 포석 셰이더의 보조 줄무늬로 안정시켰다.
- 해 질 녘 하늘이 가장 밝은 영역이라 넓은 샷의 하이라이트가 낮다.
- 소리와 대사가 없다(이 문서 §9–§10이 그 설계다).

---

## 13. 다른 영상 모델로 고도화할 때의 요령
- **이미지→영상**: `build/frames/`에서 샷의 첫·중간·끝 프레임을 키프레임으로 쓰고, §8의 사건 프레임을 길이에 맞춰 시간 지시로 넣는다.
  예: S11은 8초, "마지막 0.04초에 그림자 끝이 망토에 닿는다".
- **영상→영상**: 구도와 타이밍은 원본을 유지하고, 재질(인물 갑옷, 비늘, 돌), 천, 연기, 불꽃의 질감만 올리도록 강도를 낮게 쓴다.
- 한 샷씩 생성하고, §11.3 체크리스트로 해 방향, 그림자 방향, 화면 방향, 충전량을 확인한다.
- 소리는 영상 모델 결과의 길이가 원본과 같을 때 §9의 프레임 번호를 그대로 쓸 수 있다. 길이가 달라지면 샷 시작 기준 상대 시간으로 옮긴다.
- 라이선스: 이 프로젝트는 MIT다. 코드, 문서, 렌더 결과 모두 상업적 이용과 재사용을 허용한다.

# seoultech-computervision-camera-pose-estimation-ar

(컴퓨터비전 6주차 과제) 카메라 캘리브레이션과 포즈 추정을 기반으로 체스보드 평면 위에 AR 이미지를 투영하는 프로젝트

## 개요

본 프로젝트는 체스보드 패턴을 이용해 카메라 캘리브레이션을 수행하고, 추정된 카메라 포즈를 바탕으로 체스보드 평면 위에 이미지를 증강현실(AR) 형태로 투영하는 것을 목표로 한다. 또한 AR 객체의 위치와 크기를 실시간으로 조절하며 결과를 확인할 수 있다.

## 사용법

1) [체스보드 이미지](https://markhedleyjones.com/projects/calibration-checkerboard-collection)를 인쇄 후 바닥 또는 벽면과 같이 평평만 곳에 부착한다. 이 때 인쇄된 종이가 휘어지거나 구겨지지 않도록 한다.

2) 휴대폰 카메라 등을 사용하여 다음과 같은 주의사항에 따라 동영상 촬영한다.
    - 촬영 중에 카메라의 위치 또는 체스보드의 위치 중 하나는 고정한다.
    - 체스보드의 패턴이 넓은 영역을 차지하도록 한다.

3) `video` 폴더에 저장 후 `config.py`의 `App.VIDEO_FILENAME`을 해당 파일명으로 수정한다.

4) `app.py` 파일을 실행한다.

5) 콘솔에 `1`을 입력하여 Camera Calibration 프로그램을 실행한다.

6) 카메라 캘리브레이션에 사용할 이미지를 `A`키를 통해 추가한다. 이 때 정확도를 위해 10장 이상이 권장된다. 또한 `R`키를 통해 저장된 모든 이미지를 초기화할 수 있다.

7) `Enter`키를 입력하여 이전에 추가한 이미지를 사용하여 카메라 캘리브레이션 연산을 수행 후 결과를 저장 및 콘솔에 출력한다.

8) `ESC`키를 입력하여 Camera Calibration 프로그램을 종료 후 콘솔에 `2`를 입력하여 AR Simulation 프로그램을 실행 후 AR로 구현할 이미지 파일을 선택한다.

9) 조작키를 통해 AR 이미지 켜기/끄기와 크기 및 위치 조절을 수행하여 나온 결과를 확인한다.

## 조작키

### Console

- `0`: 프로그램 종료
- `1`: Camera Calibration 프로그램 실행
- `2`: Distortion Correction 프로그램 실행

### Camera Calibration

- `ESC`: 현재 프로그램 종료
- `Space`: 비디오 정지/재생
- `Enter`: 카메라 캘리브레이션 연산 및 결과 출력
- `A`: 이미지 리스트에 현재 프레임 추가
- `R`: 이미지 리스트 초기화

### AR Simulation

- `ESC`: 현재 프로그램 종료
- `SPACE`: 비디오 정지/재생
- `Enter`: AR 이미지 켜기/끄기
- `[`, `]`: AR 이미지 크기 조절
- `방향키`: AR 이미지 위치 조절

## 결과

`카메라 캘리브레이션 및 카메라 포즈` / `AR 구현` 각각의 결과

### 카메라 캘리브레이션 및 카메라 포즈

캘리브레이션 연산 결과는 아래 파일에 저장된다.

- 파일 경로: `data/camera_calibration_data.json`
- 저장 항목: `Reprojection Error (RMSE)`, `Camera Matrix (K)`, `Distortion Coefficients (d)`, `Rotation Vector (rvec)`, `Translation Vector (tvec)`

실제 연산 결과는 다음과 같다.

#### Reprojection Error (RMSE)

`0.8152`

#### Camera Matrix (K, 3x3)

```text
+-----+-----------+-----------+----------+
|     | c1        | c2        | c3       |
+-----+-----------+-----------+----------+
| r1  | 1281.0934 | 0.0000    | 963.8850 |
| r2  | 0.0000    | 1280.5051 | 542.9236 |
| r3  | 0.0000    | 0.0000    | 1.0000   |
+-----+-----------+-----------+----------+
```

#### Distortion Coefficients (d)

```text
+---------+--------+
| k1      | 0.0233 |
| k2      | 0.0428 |
| p1      | 0.0013 |
| p2      | -0.0011 |
| k3      | 0.0326 |
+---------+--------+
```

#### Rotation Vector (rvec, 3x1)

```text
+---------+---------+
| rx      | 0.1925  |
| ry      | -0.3903 |
| rz      | -0.0207 |
+---------+---------+
```

#### Translation Vector (tvec, 3x1)

```text
+---------+----------+
| tx      | -24.0218 |
| ty      | -57.8691 |
| tz      | 328.6948 |
+---------+----------+
```

### AR 구현

#### 기본 이미지

![AR Default 1](docs/ar-default-1.png)
![AR Default 2](docs/ar-default-2.png)
![AR Default 3](docs/ar-default-3.png)
![AR Default 4](docs/ar-default-4.png)

#### 위치 조정 이미지

![AR Position 1](docs/ar-pos-1.png)
![AR Position 2](docs/ar-pos-2.png)

#### 크기 조절 이미지

![AR Scale 1](docs/ar-scale-1.png)
![AR Scale 2](docs/ar-scale-2.png)
![AR Scale 3](docs/ar-scale-3.png)






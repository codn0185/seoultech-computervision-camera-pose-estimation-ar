import os


class App:
    # OS Config
    ROOT_DIRECTORY: str = os.path.dirname(os.path.abspath(__file__))

    VIDEO_DIRECTORY: str = "video"
    CALIBRATION_VIDEO_FILENAME: str = "Checkerboard-A4-25mm-10x7.mp4"
    CALIBRATION_VIDEO_PATH: str = os.path.join(
        ROOT_DIRECTORY, VIDEO_DIRECTORY, CALIBRATION_VIDEO_FILENAME
    )
    AR_VIDEO_FILENAME: str = "AR-Video.mp4"
    AR_VIDEO_PATH: str = os.path.join(
        ROOT_DIRECTORY, VIDEO_DIRECTORY, AR_VIDEO_FILENAME
    )

    DATA_DIRECTORY: str = "data"
    CAMERA_DATA_FILENAME = "camera_calibration_data"
    CAMERA_DATA_PATH = os.path.join(
        ROOT_DIRECTORY, DATA_DIRECTORY, CAMERA_DATA_FILENAME
    )

    AR_DIRECTORY: str = "ar"

    # GUI Config
    CAMERA_CALIBRATION_WINDOW_TITLE: str = "Camera Calibration"
    AR_SIMULATION_WINDOW_TITLE: str = "AR Simulation"
    MAIN_INITIAL_SIZE: tuple[int, int]

    POSITION_SLIDER_WINDOW_TITLE: str = "Position Slider"
    POSITION_SLIDER_WINDOW_SIZE: tuple[int, int]

    SCALING_SLIDER_WINDOW_TITLE: str = "Scaling Slider"
    SCALING_SLIDER_WINDOW_SIZE: tuple[int, int]


class Keycode:
    ESC: int = 27
    SPACE: int = 32
    ENTER: int = 13

    A: int = 65
    a: int = 97
    R: int = 82
    r: int = 114

    LEFT_BRACKET: int = 91  # [
    RIGHT_BRACKET: int = 93  # ]

    LEFT_ARROW: int = 2424832
    UP_ARROW: int = 2490368
    RIGHT_ARROW: int = 2555904
    DOWN_ARROW: int = 2621440


class ChessBoard:
    PATTERN: tuple[int, int] = (10, 7)  # Vertices Pattern (w, h)
    CELL_SIZE: int = 25  # Cell Size (mm)


class AR:
    POSITION_RATIO_MIN: float = 0.0
    POSITION_RATIO_MAX: float = 1.0

    SCALE_RATIO_MIN: float = 0.1
    SCALE_RATIO_MAX: float = 5.0

from config import App, Keycode, AR, ChessBoard
from utils import JsonUtils, OSUtils
from core.base_video_app import BaseVideoApp

import os
import numpy as np
import cv2 as cv

try:
    from PIL import Image, ImageSequence
except ImportError:
    Image = None
    ImageSequence = None


class ARSimulation(BaseVideoApp):
    # Constants
    WINDOW_TITLE: str = App.AR_SIMULATION_WINDOW_TITLE
    VIDEO_PATH: str = App.AR_VIDEO_PATH

    # etc.
    camera_data: dict

    ar_images: list[np.ndarray] = []
    ar_image_index: int = -1
    """ 
    체스보드의 이미지의 좌상단을 (0, 0), 우하단을 (h,w)라 할 때
    비율을 사용하여 AR을 구현할 위치 지정 (h_ratio, w_ratio) [0, 1]
        체스보드 위의 AR 물체 위치: (h * h_ratio, w * w_ratio)

    AR 물체의 크기 비율 (scale_ratio): [0.1, 5]
    default scale: 1
    원본 이미지에 scale을 곱한 크기 구현
    """
    ar_pos_h_ratio: float = 0.5  # [0, 1]
    ar_pos_w_ratio: float = 0.5  # [0, 1]
    ar_scale_ratio: float = 1  # [0.1, 5]

    ar_pos_ratio_interval = 0.05
    ar_scale_ratio_interval = 0.05

    enable_ar: bool = False

    def run(self):
        self._load_camera_data()
        self._load_ar_image()
        super().run()

    def _load_ar_image(self):
        image_path = OSUtils.select_image_file(App.AR_DIRECTORY)
        self.ar_images = []
        self.ar_image_index = -1

        if not image_path:
            return

        file_ext = os.path.splitext(image_path)[1].lower()

        if file_ext == ".gif":
            if Image is not None and ImageSequence is not None:
                try:
                    with Image.open(image_path) as gif:
                        for frame in ImageSequence.Iterator(gif):
                            rgba = frame.convert("RGBA")
                            bgra = cv.cvtColor(np.array(rgba), cv.COLOR_RGBA2BGRA)
                            self.ar_images.append(bgra)
                except Exception:
                    self.ar_images = []

            if not self.ar_images:
                try:
                    frame_count = cv.imcount(image_path)
                except cv.error:
                    frame_count = 0

                if frame_count > 1:
                    ok, images = cv.imreadmulti(image_path, 0, frame_count)
                    if ok and images:
                        self.ar_images = [img for img in images if img is not None]

        if not self.ar_images:
            image = cv.imread(image_path, cv.IMREAD_UNCHANGED)
            if image is not None:
                self.ar_images = [image]

    # 카메라 데이터 불러오기
    def _load_camera_data(self):
        data = JsonUtils.load(App.CAMERA_DATA_PATH)
        self.camera_data = {
            "rvec": np.asarray(data["rvec"], dtype=np.float32),
            "tvec": np.asarray(data["tvec"], dtype=np.float32),
            "mtx": np.asarray(data["mtx"], dtype=np.float32),
            "dist": np.asarray(data["dist"], dtype=np.float32),
        }

    # 오브젝트를 2d로 투영한 좌표 반환
    def _project_points(self, object_points):
        image_points, jac = cv.projectPoints(
            object_points,
            rvec=self.camera_data["rvec"],
            tvec=self.camera_data["tvec"],
            cameraMatrix=self.camera_data["mtx"],
            distCoeffs=self.camera_data["dist"],
        )
        return image_points.reshape(-1, 2)  # (N, 2)

    def _project_image(self, image):
        if self.last_frame is None or image is None:
            return self.last_frame

        frame = self.last_frame.copy()
        img_h, img_w = image.shape[:2]
        if img_h <= 0 or img_w <= 0:
            return frame

        board_w = (ChessBoard.PATTERN[0] - 1) * ChessBoard.CELL_SIZE
        board_h = (ChessBoard.PATTERN[1] - 1) * ChessBoard.CELL_SIZE

        h_ratio = float(
            np.clip(
                self.ar_pos_h_ratio,
                AR.POSITION_RATIO_MIN,
                AR.POSITION_RATIO_MAX,
            )
        )
        w_ratio = float(
            np.clip(
                self.ar_pos_w_ratio,
                AR.POSITION_RATIO_MIN,
                AR.POSITION_RATIO_MAX,
            )
        )
        scale_ratio = float(
            np.clip(
                self.ar_scale_ratio,
                AR.SCALE_RATIO_MIN,
                AR.SCALE_RATIO_MAX,
            )
        )

        bottom_center_x = board_w * w_ratio
        bottom_center_y = board_h * h_ratio

        # 체스보드 위에서 세워진 이미지의 실제 3D 크기
        # 높이 방향은 카메라 쪽으로 튀어나오도록 음수로 둔다.
        image_height = 4.0 * ChessBoard.CELL_SIZE * scale_ratio
        image_width = image_height * (img_w / img_h)
        half_width = image_width / 2.0

        object_points = np.array(
            [
                [bottom_center_x - half_width, bottom_center_y, 0.0],
                [bottom_center_x + half_width, bottom_center_y, 0.0],
                [bottom_center_x + half_width, bottom_center_y, -image_height],
                [bottom_center_x - half_width, bottom_center_y, -image_height],
            ],
            dtype=np.float32,
        )

        dst_pts = self._project_points(object_points).astype(np.float32)
        src_pts = np.array(
            [
                [0.0, float(img_h - 1)],
                [float(img_w - 1), float(img_h - 1)],
                [float(img_w - 1), 0.0],
                [0.0, 0.0],
            ],
            dtype=np.float32,
        )

        H = cv.getPerspectiveTransform(src_pts, dst_pts)

        # Preserve transparent areas when source has alpha channel (e.g. PNG/GIF RGBA).
        if image.ndim == 3 and image.shape[2] == 4:
            src_bgr = image[:, :, :3]
            src_alpha = image[:, :, 3]

            # Premultiply RGB by alpha first to avoid dark fringe artifacts on edges.
            alpha_src = (src_alpha.astype(np.float32) / 255.0)[:, :, None]
            src_premult = (src_bgr.astype(np.float32) * alpha_src).astype(np.float32)

            warped_premult = cv.warpPerspective(
                src_premult,
                H,
                (frame.shape[1], frame.shape[0]),
                flags=cv.INTER_LINEAR,
            )
            warped_alpha = cv.warpPerspective(
                src_alpha,
                H,
                (frame.shape[1], frame.shape[0]),
                flags=cv.INTER_LINEAR,
            )

            alpha = (warped_alpha.astype(np.float32) / 255.0)[:, :, None]
            blended = warped_premult + frame.astype(np.float32) * (1.0 - alpha)
            return blended.astype(np.uint8)

        warped = cv.warpPerspective(image, H, (frame.shape[1], frame.shape[0]))

        mask = np.zeros((frame.shape[0], frame.shape[1]), dtype=np.uint8)
        cv.fillConvexPoly(mask, np.int32(dst_pts), 255)

        inv_mask = cv.bitwise_not(mask)
        background = cv.bitwise_and(frame, frame, mask=inv_mask)
        foreground = cv.bitwise_and(warped, warped, mask=mask)
        return cv.add(background, foreground)

    def _update_camera_pose(self):
        if self.last_frame is None:
            return False

        gray = cv.cvtColor(self.last_frame, cv.COLOR_BGR2GRAY)
        found, corners = cv.findChessboardCorners(
            gray,
            ChessBoard.PATTERN,
            flags=cv.CALIB_CB_ADAPTIVE_THRESH | cv.CALIB_CB_NORMALIZE_IMAGE,
        )

        if not found:
            return False

        corners = cv.cornerSubPix(
            gray,
            corners,
            winSize=(11, 11),
            zeroZone=(-1, -1),
            criteria=(
                cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER,
                30,
                0.001,
            ),
        )

        obj_pts = np.array(
            [
                [c, r, 0.0]
                for r in range(ChessBoard.PATTERN[1])
                for c in range(ChessBoard.PATTERN[0])
            ],
            dtype=np.float32,
        )
        obj_pts *= float(ChessBoard.CELL_SIZE)

        success, rvec, tvec = cv.solvePnP(
            obj_pts,
            corners,
            self.camera_data["mtx"],
            self.camera_data["dist"],
        )

        if not success:
            return False

        self.camera_data["rvec"] = rvec.astype(np.float32)
        self.camera_data["tvec"] = tvec.astype(np.float32)
        return True

    # 프레임 가공
    def process_frame(self):
        if self.last_frame is None:
            return None

        self._update_camera_pose()

        if self.enable_ar and self.ar_images:
            if self.state_machine.is_playing():
                self.ar_image_index = (self.ar_image_index + 1) % len(self.ar_images)
            current_image = self.ar_images[self.ar_image_index]
            projected_frame = self._project_image(current_image)
            return projected_frame

        return self.last_frame

    # 키 입력 처리
    def handle_key_input(self, keycode):
        match keycode:
            # 프로그램 종료
            case Keycode.ESC:
                self.state_machine.to_exit()
                print("Exit Program.")
            # 비디오 정지/재생
            case Keycode.SPACE:
                if self.state_machine.is_idle() or self.state_machine.is_paused():
                    self.state_machine.to_playing()
                elif self.state_machine.is_playing():
                    self.state_machine.to_paused()
            # 화면에 AR 구현 on/off
            case Keycode.ENTER:
                if self.enable_ar:
                    self.enable_ar = False
                    self.disable_process()
                else:
                    self.enable_ar = True
                    self.enable_process()
                self.show_frame()
            # 키 입력으로 ar 위치 이동
            case Keycode.LEFT_ARROW:
                self.ar_pos_w_ratio = float(
                    np.clip(
                        self.ar_pos_w_ratio - self.ar_pos_ratio_interval,
                        AR.POSITION_RATIO_MIN,
                        AR.POSITION_RATIO_MAX,
                    )
                )
            case Keycode.RIGHT_ARROW:
                self.ar_pos_w_ratio = float(
                    np.clip(
                        self.ar_pos_w_ratio + self.ar_pos_ratio_interval,
                        AR.POSITION_RATIO_MIN,
                        AR.POSITION_RATIO_MAX,
                    )
                )
            case Keycode.UP_ARROW:
                self.ar_pos_h_ratio = float(
                    np.clip(
                        self.ar_pos_h_ratio - self.ar_pos_ratio_interval,
                        AR.POSITION_RATIO_MIN,
                        AR.POSITION_RATIO_MAX,
                    )
                )
            case Keycode.DOWN_ARROW:
                self.ar_pos_h_ratio = float(
                    np.clip(
                        self.ar_pos_h_ratio + self.ar_pos_ratio_interval,
                        AR.POSITION_RATIO_MIN,
                        AR.POSITION_RATIO_MAX,
                    )
                )

            # 키 입력으로 ar 사이즈 조절
            case Keycode.LEFT_BRACKET:
                self.ar_scale_ratio = float(
                    np.clip(
                        self.ar_scale_ratio - self.ar_scale_ratio_interval,
                        AR.SCALE_RATIO_MIN,
                        AR.SCALE_RATIO_MAX,
                    )
                )
            case Keycode.RIGHT_BRACKET:
                self.ar_scale_ratio = float(
                    np.clip(
                        self.ar_scale_ratio + self.ar_scale_ratio_interval,
                        AR.SCALE_RATIO_MIN,
                        AR.SCALE_RATIO_MAX,
                    )
                )

from config import App, Keycode
from utils import Json
from core.base_video_app import BaseVideoApp

import numpy as np
import cv2 as cv


class ARSimulation(BaseVideoApp):
    # TODO
    def run(self):
        print(f"{__name__} is running")
        super().run()

from config import App


import os
import json
import numpy as np
import tkinter as tk
from tkinter import filedialog


class JsonUtils:
    FILE_EXTENSION: str = "json"

    @staticmethod
    def _to_serializable(data):
        if isinstance(data, np.ndarray):
            return data.tolist()
        if isinstance(data, np.generic):
            return data.item()
        if isinstance(data, dict):
            return {k: JsonUtils._to_serializable(v) for k, v in data.items()}
        if isinstance(data, (list, tuple)):
            return [JsonUtils._to_serializable(v) for v in data]
        return data

    @staticmethod
    def _to_file_path(file_name: str) -> str:
        if file_name.endswith(f".{JsonUtils.FILE_EXTENSION}"):
            return file_name
        return f"{file_name}.{JsonUtils.FILE_EXTENSION}"

    @staticmethod
    def save(data: dict, file_name: str) -> None:
        file_path = JsonUtils._to_file_path(file_name)
        directory = os.path.dirname(file_path)

        if directory:
            os.makedirs(directory, exist_ok=True)

        serializable_data = JsonUtils._to_serializable(data)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(serializable_data, f, indent=4, ensure_ascii=False)

    @staticmethod
    def load(file_name: str) -> dict:
        file_path = JsonUtils._to_file_path(file_name)

        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)


class OSUtils:
    @staticmethod
    def select_file(title: str, initialdir: str, filetypes) -> str | None:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        root.lift()
        root.update()

        file_path = filedialog.askopenfilename(
            title=title,
            initialdir=initialdir if initialdir else App.ROOT_DIRECTORY,
            filetypes=filetypes,
        )

        root.destroy()
        return file_path or None

    @staticmethod
    def select_video_file(initialdir: str | None = None) -> str | None:
        return OSUtils.select_file(
            "비디오 파일 선택",
            initialdir,
            [
                ("Video files", "*.mp4 *.avi *.mov *.mkv"),
                ("All files", "*.*"),
            ],
        )

    @staticmethod
    def select_image_file(initialdir: str | None = None) -> str | None:
        return OSUtils.select_file(
            "이미지 파일 선택",
            initialdir,
            [
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                ("All files", "*.*"),
            ],
        )

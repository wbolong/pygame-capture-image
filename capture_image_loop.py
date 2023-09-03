#!/usr/bin/env python3

import datetime as dt
import os
import time
from typing import List

import pygame.camera

from camera_config import *

assert os.path.normpath(CAMERA_PATH) == CAMERA_PATH

SCRIPT_PATH = os.path.normpath(os.path.realpath(__file__))
OUTPUT_PATH = os.path.normpath(CAMERA_PATH + "/roll")

print_ = print


# noinspection PyShadowingBuiltins
def print(*args, **kwargs):
    print_("[{date}]".format(
        date=dt.datetime.now().isoformat(),
    ), *args, **kwargs)


def capture_image(cam: pygame.camera.Camera, save: bool) -> None:
    img = cam.get_image()

    if not save:
        print("Warming up camera...")
        return

    # Save image as file.
    current_time = time.time()
    current_time_dt = dt.datetime.utcfromtimestamp(current_time)
    img_filename = "{}.jpg".format(
        current_time_dt.isoformat(
            sep="-",
            timespec="microseconds",
        ).replace(":", "-").replace(".", "-"),
    )
    img_fullpath = os.path.normpath(
        "{output_path}/{year}/{month:02d}/{day:02d}/{hour:02d}/{minute:02d}/{base_name}".format(
            output_path=OUTPUT_PATH,
            year=current_time_dt.year,
            month=current_time_dt.month,
            day=current_time_dt.day,
            hour=current_time_dt.hour,
            minute=current_time_dt.minute,
            base_name=img_filename,
        )
    )
    img_dir_name = os.path.dirname(img_fullpath)

    try:
        os.makedirs(img_dir_name, exist_ok=True)
        pygame.image.save(img, img_fullpath)
        print("Saved: {}".format(img_fullpath))
    except Exception as ex:
        print("Saving failed due to {}: {}".format(type(ex).__name__, ex))


def main():
    print("Script path: {}".format(SCRIPT_PATH))

    pygame.camera.init()
    camera_list: List[str] = pygame.camera.list_cameras()  # Camera detected or not
    print("Camera list:\n{}".format(
        "\n".join([
            "- {}".format(camera)
            for camera in camera_list
        ])
    ))
    print("Camera path: {}".format(DEVICE_NAME))
    print("")

    cam = pygame.camera.Camera(DEVICE_NAME, DEVICE_RESOLUTION)

    print("Starting camera...")
    cam.start()
    cam_start_time_sec = time.time()
    try:
        while True:
            current_time_sec = int(time.time())
            capture_time_sec = current_time_sec - current_time_sec % CAPTURE_INTERVAL_SEC + CAPTURE_INTERVAL_SEC
            time.sleep(max(0, capture_time_sec - time.time()))
            capture_image(
                cam=cam,
                save=(capture_time_sec - cam_start_time_sec > DEVICE_WARMUP_DELAY_SEC),
            )
    except (KeyboardInterrupt, SystemExit) as ex:
        print("Exiting: {}".format(type(ex).__name__))

    print("Stopping camera...")
    cam.stop()

    print("")
    print("Done!")


if __name__ == "__main__":
    main()

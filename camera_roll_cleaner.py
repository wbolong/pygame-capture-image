#!/usr/bin/env python3

import datetime as dt
import os
import re
import shutil
from collections import defaultdict
from typing import List, Dict

from camera_config import *

TARGET_PATH = os.path.normpath(CAMERA_PATH + "/roll")
HOUR_DATA_PATH_PATTERN = re.compile(r"^.+/roll/(\d{4,})/(\d{1,2})/(\d{1,2})/(\d{1,2})$")

print_ = print


# noinspection PyShadowingBuiltins
def print(*args, **kwargs):
    print_("[{date}]".format(
        date=dt.datetime.now().isoformat(),
    ), *args, **kwargs)


def fast_scandir(path: str) -> List[str]:
    subdir_list = [f.path for f in os.scandir(path) if f.is_dir()]
    for path in list(subdir_list):
        subdir_list.extend(fast_scandir(path))
    return subdir_list


def find_hourly_data_subdir_dict(target_path: str) -> Dict[dt.datetime, List[str]]:
    subdir_full_list: List[str] = fast_scandir(target_path)
    subdir_hour_dict: Dict[dt.datetime, List[str]] = defaultdict(list)
    for subdir_path in subdir_full_list:
        path_match = HOUR_DATA_PATH_PATTERN.match(subdir_path)
        if path_match:
            data_time = dt.datetime(
                year=int(path_match.group(1)),
                month=int(path_match.group(2)),
                day=int(path_match.group(3)),
                hour=int(path_match.group(4)),
                minute=0,
                second=0,
            )
            subdir_hour_dict[data_time].append(subdir_path)

    if len(subdir_hour_dict) > 0:
        print("Found hourly data path(s):\n{}".format(
            "\n".join([
                "- {data_time}: {subdir_path_list}".format(
                    data_time=data_time.isoformat(),
                    subdir_path_list=", ".join(subdir_hour_dict[data_time]),
                )
                for data_time in sorted(list(subdir_hour_dict.keys()))
            ])
        ))
    return subdir_hour_dict


def find_disk_usage_rate(target_path: str) -> float:
    total, used, free = shutil.disk_usage(target_path)
    return used / total


def main():
    # Find disk usage rate for the volume that contains the target path.
    disk_usage_rate = find_disk_usage_rate(
        target_path=TARGET_PATH,
    )
    print("Target path: {}".format(TARGET_PATH))
    print("Disk used percentage: {:.2f}%".format(100 * disk_usage_rate))

    if disk_usage_rate <= CAMERA_PATH_TARGET_USAGE:
        print("Free space is sufficient")
        return

    # Remove oldest hourly data.
    hourly_data_dict: Dict[dt.datetime, List[str]] = find_hourly_data_subdir_dict(
        target_path=TARGET_PATH,
    )
    if len(hourly_data_dict) <= 0:
        print("Nothing to remove")
        return

    data_time = min(hourly_data_dict.keys())
    subdir_path_list = hourly_data_dict[data_time]
    print("Selected {data_time} data for removal:\n{subdir_path_list}".format(
        data_time=data_time.isoformat(),
        subdir_path_list="\n".join([
            "- {}".format(subdir_path)
            for subdir_path in subdir_path_list
        ]),
    ))
    for subdir_path in subdir_path_list:
        try:
            shutil.rmtree(subdir_path)
            print("Removed tree: {}".format(subdir_path))

            parent_path = subdir_path
            while True:
                parent_path = os.path.dirname(parent_path)
                if parent_path.endswith("/roll"):
                    break
                os.rmdir(parent_path)
                print("Removed emtpy folder: {}".format(parent_path))
        except Exception as ex:
            print("Removal failed due to {}: {}".format(type(ex).__name__, ex))


if __name__ == "__main__":
    main()

    print()
    print("Done!")

import os
import subprocess
import cv2
import numpy as np
from PIL import Image
from config import SEGMENTS_DIR, OUTPUT_DIR

def save_frames_as_video(frames, output_path, fps=24):
    if not frames:
        raise ValueError("No frames to save")
    frame_array = []
    for img in frames:
        if isinstance(img, Image.Image):
            img = np.array(img)
        if img.shape[-1] == 3:
            img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        frame_array.append(img)
    height, width, _ = frame_array[0].shape
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    for frame in frame_array:
        out.write(frame)
    out.release()

def concat_videos(segment_files, output_file):
    if not segment_files:
        raise ValueError("No segment files to concat")
    segment_files_sorted = sorted(segment_files)
    list_path = os.path.join(OUTPUT_DIR, "filelist.txt")
    with open(list_path, "w") as f:
        for seg in segment_files_sorted:
            f.write(f"file '{os.path.abspath(seg)}'\n")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", output_file]
    subprocess.run(cmd, check=True, capture_output=True)

def generate_segment_name(index):
    return f"segment_{index:04x}.mp4"

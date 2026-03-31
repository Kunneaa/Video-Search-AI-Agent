def extract_and_save_frames(video_path: str, output_dir: str, img_ext: str = "jpg"):
    """
    Extract all frames from a video and save them to ``output_dir``.
    Each frame is written as an image file (jpg/png).
    """
    if not os.path.isfile(video_path):
        print(f"[ERROR] Video does not exist: {video_path}")
        return
    os.makedirs(output_dir, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        out_path = os.path.join(output_dir, f"frame_{idx:05}.{img_ext}")
        cv2.imwrite(out_path, frame)
        idx += 1
    cap.release()
    print(f"[INFO] Saved {idx} frames to {output_dir}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Scene segmentation & extract frames from video")
    parser.add_argument(
        "--video",
        type=str,
        default="./data/sample.mp4",
        help="Path to the input video (.mp4), for example: ./data/sample.mp4"
    )
    parser.add_argument("--frames", type=str, help="Directory where extracted frames will be saved")
    parser.add_argument("--scenes", type=str, help="JSON file path for storing scene segmentation results")
    parser.add_argument(
        "--batch_folder",
        type=str,
        default="./data",
        help="Batch-segment all videos in the folder, defaulting to ./data and scanning video/ subfolders for .mp4 files"
    )
    args = parser.parse_args()

    if args.video and args.frames:
        extract_and_save_frames(args.video, args.frames)

    if args.video and args.scenes:
        try:
            from scene_segmentation import SceneSegmenter
            print("[DEBUG] Starting video scene segmentation...")
            segmenter = SceneSegmenter()
            scenes = segmenter.segment(args.video)
            print("[DEBUG] Writing output file...")
            with open(args.scenes, "w", encoding="utf-8") as f:
                json.dump(scenes, f, ensure_ascii=False, indent=2)
            print(f"[INFO] Saved scene segmentation results to {args.scenes}")
        except Exception as e:
            print(f"[ERROR] {e}")

    if args.batch_folder and args.scenes:
        try:
            from scene_segmentation import SceneSegmenter
            print("[DEBUG] Starting batch scene segmentation...")
            segmenter = SceneSegmenter()
            segmenter.segment_videos_in_folder(args.batch_folder, output_json=args.scenes)
        except Exception as e:
            print(f"[ERROR] {e}")

"""
Scene segmentation using TransNetV2.
Input: a video file path or a folder containing multiple videos
Output: a list of scenes with (scene_id, start_ts, end_ts) for each video, optionally saved to JSON
"""

from typing import List, Dict

import os
import numpy as np
import cv2
from typing import List, Dict


import json
from glob import glob

class SceneSegmenter:
    def __init__(self, model_path: str = None):
        """
        Initialize the TransNetV2 model.
        ``model_path`` can be provided to use a custom checkpoint; otherwise the pretrained model is used.
        """
        try:
            from transnetv2 import TransNetV2
        except ImportError:
            raise ImportError("You need to install transnetv2: pip install transnetv2")
        self.model = TransNetV2(model_path) if model_path else TransNetV2()


    def segment(self, video_path: str) -> List[Dict]:
        """
        Segment a single video and return a list of dictionaries
        containing ``scene_id``, ``start_ts``, and ``end_ts``.
        """
        if not os.path.isfile(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")
        scenes = []
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        if total_frames == 0 or fps == 0:
            raise ValueError(f"Cannot read video or video is empty: {video_path}")
        frames = self._extract_frames(video_path)
        predictions = self.model.predict_frames(frames)
        scene_list = self._get_scenes_from_predictions(predictions, fps, total_frames)
        for idx, (start, end) in enumerate(scene_list):
            scenes.append({
                "scene_id": f"scene_{idx+1}",
                "start_ts": self._frame_to_timecode(start, fps),
                "end_ts": self._frame_to_timecode(end, fps)
            })
        return scenes

    def segment_videos_in_folder(self, folder_path: str, output_json: str = None, recursive: bool = True) -> Dict[str, List[Dict]]:
        """
        Segment all MP4 videos in a folder by scanning ``video/`` subfolders.
        If ``output_json`` is provided, the combined results are saved to disk.
        Returns ``{video_path: [scene_dict, ...]}``.
        """
        # Find all .mp4 files inside nested video/ subfolders.
        pattern = os.path.join(folder_path, "Videos_*_a", "video", "*.mp4")
        video_files = glob(pattern, recursive=False)
        results = {}
        for video in video_files:
            try:
                scenes = self.segment(video)
                results[video] = scenes
                print(f"[OK] {video}: {len(scenes)} scenes")
            except Exception as e:
                print(f"[ERROR] {video}: {e}")
        if output_json:
            with open(output_json, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
        return results

    def _extract_frames(self, video_path: str) -> np.ndarray:
        """
        Extract all frames from video as numpy array (N, H, W, 3).
        Warning: this can consume a large amount of RAM for long videos.
        """
        cap = cv2.VideoCapture(video_path)
        frames = []
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frames.append(frame)
        cap.release()
        if not frames:
            raise ValueError(f"No frames extracted from {video_path}")
        return np.array(frames)

    def _get_scenes_from_predictions(self, predictions, fps, total_frames):
        """
        Convert TransNetV2 predictions to list of (start_frame, end_frame).
        """
        scenes = []
        boundaries = np.where(predictions > 0.5)[0]
        if len(boundaries) == 0:
            return [(0, total_frames-1)]
        prev = 0
        for b in boundaries:
            scenes.append((prev, b))
            prev = b+1
        if prev < total_frames:
            scenes.append((prev, total_frames-1))
        return scenes

    def _frame_to_timecode(self, frame_idx, fps):
        """Convert frame index to HH:MM:SS.mmm timecode."""
        seconds = frame_idx / fps
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02}:{m:02}:{s:02}.{ms:03}"

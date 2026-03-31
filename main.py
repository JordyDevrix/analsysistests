import subprocess
import soundfile as sf

import pyloudnorm as pyln
import loudness_py.loudness

import tkinter as tk
from tkinter import filedialog
import time

def time_function(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print("Function:", func.__name__)
        print(f"Execution time: {end_time - start_time:.4f} seconds")
        return result
    return wrapper

@time_function
def measure_pyloudnorm(filepath, mode="default"):
    data, sr = sf.read(filepath)

    if mode == "default":
        meter = pyln.Meter(sr)
    elif mode == "deman":
        meter = pyln.Meter(sr, filter_class="DeMan")

    loudness = meter.integrated_loudness(data)
    return loudness

@time_function
def measure_ffmpeg(filepath):
    ffmpeg_command = ["ffmpeg", "-i", filepath, "-af", "loudnorm=print_format=summary", "-f", "null", "-"]

    pipe = subprocess.run(ffmpeg_command,
                       stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE,
                       bufsize=10**8)

    # parse loudness value
    val = str(pipe.stderr.decode("utf-8") ).split('\n')
    loudness = [v for v in val if "Input Integrated" in v][0]
    loudness = float(loudness.split(' ')[-2])
    return loudness

@time_function
def measure_loudness_py(filepath):
    data, sr = sf.read(filepath)
    loudness = loudness_py.loudness.calculate_loudness(data, int(sr))
    return loudness

@time_function
def open_file():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Select an audio file",
        filetypes=[("Audio files", "*.wav *.mp3 *.flac *.aac *.ogg")]
    )
    return file_path


if __name__ == "__main__":
    # filepath = open_file()
    filepath = "/Users/jordy/Downloads/sample1_1.flac"
    print(f"Selected file: {filepath}\n")
    if filepath:
        loudness_pyln = measure_pyloudnorm(filepath)
        print(f"Loudness: {loudness_pyln}\n")

        loudness_ffmpeg = measure_ffmpeg(filepath)
        print(f"Loudness: {loudness_ffmpeg}\n")

        loudness_lpy = measure_loudness_py(filepath)
        print(f"Loudness: {loudness_lpy}\n")

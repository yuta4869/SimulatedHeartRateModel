# /Users/user/Documents/SimulatedHeartRateModel/hardware_input.py
import cv2
import numpy as np
import sounddevice as sd
import threading
import time
import asyncio

class CameraInput(threading.Thread):
    """
    PCのカメラから映像を取得し、リアルタイムで明るさを計算するクラス。
    OpenCVの処理はブロッキングするため、別スレッドで実行する。
    """
    def __init__(self):
        super().__init__(daemon=True)
        self.brightness = 0.0
        self._is_running = False
        self._lock = threading.Lock()
        self.cap = None

    def _init_camera(self):
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                print("エラー: カメラを開けませんでした。")
                self.cap = None
        except Exception as e:
            print(f"カメラの初期化中にエラーが発生しました: {e}")
            self.cap = None

    def run(self):
        """スレッドのメインループ。"""
        self._init_camera()
        if not self.cap:
            return
            
        self._is_running = True
        while self._is_running:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.1)
                continue

            # フレームをグレースケールに変換
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            # 明るさを計算 (0-255の平均値)
            avg_brightness = np.mean(gray_frame)
            
            with self._lock:
                # 0-255の値を0-100のスケールに変換
                self.brightness = (avg_brightness / 255) * 100
            
            time.sleep(0.1) # 10 FPS

        self.cap.release()
        print("カメラを解放しました。")

    def get_brightness(self) -> float:
        """現在の明るさを取得する。"""
        with self._lock:
            return self.brightness

    def start_capture(self):
        if not self._is_running:
            self.start()

    def stop_capture(self):
        self._is_running = False

class MicrophoneInput(threading.Thread):
    """
    PCのマイクから音声を取得し、リアルタイムで音の大きさを計算するクラス。
    """
    def __init__(self, sample_rate=44100, chunk_size=1024):
        super().__init__(daemon=True)
        self.sound_level = 0.0
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self._is_running = False
        self._lock = threading.Lock()

    def _audio_callback(self, indata, frames, time, status):
        """サウンドデバイスから呼び出されるコールバック。"""
        if status:
            print(status)
        
        # RMS (二乗平均平方根) を計算して音の大きさを求める
        rms = np.sqrt(np.mean(indata**2))
        
        # 0-1の値を0-100のスケールに変換（非線形）
        # 小さな音の変化を捉えやすくするために対数スケールに近い形にする
        sound_level = min(100, max(0, rms * 100)) # 簡易的なスケーリング
        if rms > 0.01:
             sound_level = 20 * np.log10(rms * 50 + 1) * 2
        
        with self._lock:
            self.sound_level = max(0, min(100, sound_level))

    def run(self):
        """スレッドのメインループ。"""
        self._is_running = True
        try:
            with sd.InputStream(
                callback=self._audio_callback,
                samplerate=self.sample_rate,
                channels=1,
                blocksize=self.chunk_size,
            ):
                print("マイクの待機を開始しました。")
                while self._is_running:
                    time.sleep(0.1)
        except Exception as e:
            print(f"マイクの初期化中にエラーが発生しました: {e}")
        print("マイクの待機を終了しました。")

    def get_sound_level(self) -> float:
        """現在の音の大きさを取得する。"""
        with self._lock:
            return self.sound_level

    def start_capture(self):
        if not self._is_running:
            self.start()

    def stop_capture(self):
        self._is_running = False

# --- デモ ---
async def main_demo():
    print("ハードウェア入力のデモを開始します。終了するにはCtrl+Cを押してください。")
    cam = CameraInput()
    mic = MicrophoneInput()
    
    cam.start_capture()
    mic.start_capture()
    
    try:
        for i in range(100):
            brightness = cam.get_brightness()
            sound = mic.get_sound_level()
            print(f"明るさ: {brightness:6.2f} | 音の大きさ: {sound:6.2f}")
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("デモを中断しました。")
    finally:
        print("クリーンアップ処理...")
        cam.stop_capture()
        mic.stop_capture()
        # スレッドが終了するのを少し待つ
        cam.join(timeout=2)
        mic.join(timeout=2)
        print("デモを終了しました。")


if __name__ == "__main__":
    try:
        asyncio.run(main_demo())
    except Exception as e:
        print(f"エラーが発生しました: {e}")


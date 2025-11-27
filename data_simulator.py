# /Users/user/Documents/SimulatedHeartRateModel/data_simulator.py
import asyncio
import random
import math
from typing import Callable, Optional

# 環境シミュレータの代わりにハードウェア入力をインポート
from hardware_input import CameraInput, MicrophoneInput

class HeartRateSimulator:
    """
    ハードウェア（カメラ、マイク）からの入力に応じて心拍数データを生成するクラス。
    """
    def __init__(
        self,
        on_hr_data: Callable[[int], None],
        camera_input: CameraInput,
        microphone_input: MicrophoneInput,
    ):
        """
        Args:
            on_hr_data: 心拍数データが生成されるたびに呼び出されるコールバック。
            camera_input: カメラ入力のインスタンス。
            microphone_input: マイク入力のインスタンス。
        """
        self.on_hr_data = on_hr_data
        self.cam_input = camera_input
        self.mic_input = microphone_input
        
        self._is_running = False
        self._simulation_task: Optional[asyncio.Task] = None
        self._base_hr = 65.0
        self._time_step = 0

    async def _generate_hr_data(self):
        """
        ハードウェア入力を考慮して心拍数データを生成し、コールバックを呼び出すループ。
        """
        print("ハードウェア入力に基づいた心拍数生成を開始します...")
        while self._is_running:
            # --- 1. ハードウェアから環境データを取得 ---
            brightness = self.cam_input.get_brightness()
            sound_level = self.mic_input.get_sound_level()

            # --- 2. 環境要因による心拍数への影響を計算 ---
            # 明るさの影響: 50から離れるほど(暗すぎたり明るすぎると)ストレスがかかる
            brightness_effect = ((brightness - 50) / 50) ** 2 * 10

            # 音の影響: 音が大きいほど心拍数が上がる
            sound_effect = (sound_level / 100) * 20

            # --- 3. 従来からの心拍数変動要因を計算 ---
            sin_wave = math.sin(self._time_step / 20) * 3
            noise = random.uniform(-1, 1)

            # --- 4. 全ての要因を合計して心拍数を計算 ---
            current_hr = self._base_hr + sin_wave + noise + brightness_effect + sound_effect
            
            if self.on_hr_data:
                self.on_hr_data(int(current_hr))
            
            self._time_step += 1
            await asyncio.sleep(1)

    async def start(self):
        if not self._is_running:
            self._is_running = True
            # ハードウェアのキャプチャを開始
            self.cam_input.start_capture()
            self.mic_input.start_capture()
            # 心拍数生成タスクを生成
            self._simulation_task = asyncio.create_task(self._generate_hr_data())
            print("心拍数生成を開始しました。")

    async def stop(self):
        if self._is_running:
            self._is_running = False
            if self._simulation_task:
                self._simulation_task.cancel()
                try:
                    await self._simulation_task
                except asyncio.CancelledError:
                    pass
            # ハードウェアのキャプチャを停止
            self.cam_input.stop_capture()
            self.mic_input.stop_capture()
            self.cam_input.join(timeout=2)
            self.mic_input.join(timeout=2)
            print("心拍数生成を停止しました。")

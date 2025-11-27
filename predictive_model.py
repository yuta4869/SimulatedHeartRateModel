# /Users/user/Documents/SimulatedHeartRateModel/predictive_model.py
import asyncio
import torch
import torch.nn as nn
from typing import Optional

from data_simulator import HeartRateSimulator
# シミュレータの代わりにハードウェア入力をインポート
from hardware_input import CameraInput, MicrophoneInput

class PredictiveCodingModel(nn.Module):
    """
    心拍数の時系列データを学習し、次の心拍数を予測するRNN（GRU）モデル。
    """
    def __init__(self, input_size=1, hidden_size=32, output_size=1):
        super().__init__()
        self.hidden_size = hidden_size
        self.gru = nn.GRU(input_size=input_size, hidden_size=hidden_size, batch_first=True)
        self.linear = nn.Linear(hidden_size, output_size)

    def forward(self, hr_input: torch.Tensor, hidden_state: torch.Tensor):
        gru_output, next_hidden_state = self.gru(hr_input, hidden_state)
        predicted_hr = self.linear(gru_output)
        return predicted_hr, next_hidden_state

class HeartRatePredictor:
    """
    ハードウェア入力（カメラ・マイク）全体を管理し、予測符号化ループを実行する。
    """
    def __init__(self):
        self.model = PredictiveCodingModel()
        self.model.eval()

        # --- ハードウェア入力のインスタンス化 ---
        self.cam_input = CameraInput()
        self.mic_input = MicrophoneInput()
        
        # 心拍数シミュレータに、ハードウェア入力を渡す
        self.hr_simulator = HeartRateSimulator(
            on_hr_data=self._on_hr_received,
            camera_input=self.cam_input,
            microphone_input=self.mic_input,
        )

        self.hidden_state: Optional[torch.Tensor] = None
        self.last_observed_hr: float = 65.0
        
        print("="*60)
        print("ハードウェア入力に基づいた心拍数予測符号化モデル")
        print("カメラ(明るさ)とマイク(音)に応じて変動する心拍数を表示します。")
        print("="*60)

    def _on_hr_received(self, observed_hr: int):
        """
        HeartRateSimulatorから新しい心拍数データが届くたびに実行される。
        """
        with torch.no_grad():
            if self.hidden_state is None:
                self.hidden_state = torch.zeros(1, 1, self.model.hidden_size)

            hr_tensor = torch.tensor([[[self.last_observed_hr]]], dtype=torch.float32)
            
            predicted_hr_tensor, next_hidden_state = self.model(hr_tensor, self.hidden_state)
            predicted_hr = predicted_hr_tensor.item()

            prediction_error = float(observed_hr) - predicted_hr

            # 現在のハードウェア入力を取得して表示に追加
            brightness = self.cam_input.get_brightness()
            sound = self.mic_input.get_sound_level()

            print(
                f"入力: [明るさ {brightness:5.1f}, 音 {sound:5.1f}] | "
                f"心拍数: {observed_hr:3d} BPM | "
                f"予測: {predicted_hr:6.2f} BPM | "
                f"誤差: {prediction_error:6.2f}"
            )

            self.last_observed_hr = float(observed_hr)
            self.hidden_state = next_hidden_state

    async def start(self):
        """ハードウェアキャプチャと心拍数生成を開始する。"""
        await self.hr_simulator.start()

    async def stop(self):
        """すべてを停止する。"""
        await self.hr_simulator.stop()

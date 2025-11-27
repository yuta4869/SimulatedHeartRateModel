# /Users/user/Documents/SimulatedHeartRateModel/environmental_simulators.py
import asyncio
import random
import math
from typing import Optional

class BrightnessSimulator:
    """明るさの変化をシミュレーションするクラス。"""
    def __init__(self):
        self.brightness = 50.0  # 0 (暗い) から 100 (明るい) の値
        self._is_running = False
        self._simulation_task: Optional[asyncio.Task] = None
        self._time_step = 0

    async def _simulate_brightness(self):
        """
        ゆっくりとした昼夜サイクルを模倣して、明るさを周期的に変動させる。
        """
        while self._is_running:
            # 60秒で1サイクルするサイン波を使って、昼夜の変化を模倣
            # (50を中心に、0から100の範囲で変動)
            self.brightness = 50 + math.sin(self._time_step / (60 / (2 * math.pi))) * 50
            self.brightness = max(0, min(100, self.brightness)) # 0-100の範囲に収める

            # たまに急な変化（照明のオン/オフ）を模倣
            if random.random() < 0.05:
                self.brightness = 100 if self.brightness < 50 else 0
                await asyncio.sleep(2) # 2秒間その状態を維持

            self._time_step += 0.5
            await asyncio.sleep(0.5)

    def get_brightness(self) -> float:
        """現在の明るさを取得する。"""
        return self.brightness

    async def start(self):
        if not self._is_running:
            self._is_running = True
            self._simulation_task = asyncio.create_task(self._simulate_brightness())

    async def stop(self):
        if self._is_running:
            self._is_running = False
            if self._simulation_task:
                self._simulation_task.cancel()
                try:
                    await self._simulation_task
                except asyncio.CancelledError:
                    pass

class SoundSimulator:
    """音の大きさをシミュレーションするクラス。"""
    def __init__(self):
        self.sound_level = 10.0  # 0 (無音) から 100 (騒音) の値
        self._is_running = False
        self._simulation_task: Optional[asyncio.Task] = None

    async def _simulate_sound(self):
        """
        普段は静かで、たまに大きな音がする環境を模倣する。
        """
        while self._is_running:
            # 95%の確率で静かな状態 (0-20)
            if random.random() < 0.95:
                self.sound_level = random.uniform(0, 20)
            # 5%の確率で大きな音 (70-100)
            else:
                self.sound_level = random.uniform(70, 100)
                print("!!! 大きな音が発生 !!!")
                await asyncio.sleep(1) # 大きな音は1秒間続く
            
            await asyncio.sleep(random.uniform(0.5, 3)) # 次の更新まで不規則に待機

    def get_sound_level(self) -> float:
        """現在の音の大きさを取得する。"""
        return self.sound_level

    async def start(self):
        if not self._is_running:
            self._is_running = True
            self._simulation_task = asyncio.create_task(self._simulate_sound())

    async def stop(self):
        if self._is_running:
            self._is_running = False
            if self._simulation_task:
                self._simulation_task.cancel()
                try:
                    await self._simulation_task
                except asyncio.CancelledError:
                    pass

# --- デモ ---
async def main_demo():
    brightness_sim = BrightnessSimulator()
    sound_sim = SoundSimulator()
    await brightness_sim.start()
    await sound_sim.start()

    try:
        for i in range(40):
            b_val = brightness_sim.get_brightness()
            s_val = sound_sim.get_sound_level()
            print(f"[{i+1:2d}s] 明るさ: {b_val:6.2f} | 音の大きさ: {s_val:6.2f}")
            await asyncio.sleep(1)
    finally:
        await brightness_sim.stop()
        await sound_sim.stop()

if __name__ == "__main__":
    asyncio.run(main_demo())

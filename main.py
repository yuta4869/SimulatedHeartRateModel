# /Users/user/Documents/SimulatedHeartRateModel/main.py
import asyncio
from predictive_model import HeartRatePredictor

async def main():
    """
    シミュレーションのメイン実行関数。
    """
    predictor = HeartRatePredictor()
    try:
        # 予測ループを開始
        await predictor.start()
        
        # プログラムが終了しないように、無限に待機する
        # ユーザーが Ctrl+C を押すと、KeyboardInterruptが発生して終了する
        while True:
            await asyncio.sleep(1)
            
    except asyncio.CancelledError:
        print("メインタスクがキャンセルされました。")
    except Exception as e:
        print(f"メインループで予期せぬエラーが発生しました: {e}")
    finally:
        print("\nアプリケーションをシャットダウンします。")
        await predictor.stop()

if __name__ == "__main__":
    try:
        # asyncioイベントループを開始し、main関数を実行
        asyncio.run(main())
    except KeyboardInterrupt:
        # ユーザーによる Ctrl+C の入力を受け付ける
        print("\nプログラムがユーザーによって中断されました。")

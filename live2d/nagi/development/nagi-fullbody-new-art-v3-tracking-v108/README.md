# 瀬尾凪 全身原画v3 表情・追従試作v108

[v107](../nagi-fullbody-new-art-v3-tracking-v107/)を保全し、別モデルIDのVTube Studio用SDK 5.0ランタイムを作成した。保存倍率を縦横1.00から0.78へ調整した。モデル、21枚のテクスチャ、5本のモーション、6表情はv107とファイル単位で一致し、既存のホットキーと入力の割り当ても同じ。

- [VTube Studio起動直後の全身表示](preview/v108-vts-startup.png)
- [モデル一覧から切り替えた直後の表示](preview/v108-vts-model-picker.png)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v108.model3.json)
- [同じモーションデータのv107の実機通し再生](../nagi-fullbody-new-art-v3-tracking-v107/vts-check/v107-vts-wave.mp4)

## 実機確認

Windows版VTube Studio 1.35.10で、v108を選んだ状態からアプリを起動すると、頭頂と靴底の上下に余白ができた。モデル一覧で別モデルからv108に切り替えた直後は既定の表示に戻り、このウィンドウでは頭頂と靴底が一部切れた。マウスホイールで縮小すると全身が収まった。開発元は、保存位置でモデルを切り替える方法としてモデル読み込みホットキーを案内している。 [VTube Studio開発元の回答](https://steamcommunity.com/app/1325860/discussions/0/3182362324984655798/)

モデルデータとモーションの確認はv107とのファイル照合を行った。v108で実カメラ、マイク、物理キーボードを使った確認は未実施。画像の背景はVTube Studio付属。

## 再生成

`python source/package_v108.py <v107のruntime> runtime <ZIPの出力先>` を実行する。ZIPにはv108のモデルフォルダーが含まれる。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

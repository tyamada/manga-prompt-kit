# 瀬尾凪 全身原画v3 表情・追従試作v109

[v108](../nagi-fullbody-new-art-v3-tracking-v108/)を保全し、別モデルIDのVTube Studio用ランタイムに「全身表示」を追加した。モデル一覧から切り替えた直後に頭頂や靴底が切れた場合は、画面右側の**スクリーンボタン5**を押すと、中央の全身画角に約0.25秒で戻る。

- [ボタン5を押す前後の実機比較](preview/v109-vts-full-body-button.jpg)
- [確認条件と測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v109.model3.json)

## 割り当て

| スクリーンボタン | 動作 |
| --- | --- |
| 1 | あいさつ |
| 2 | 説明 |
| 3 | お礼 |
| 4 | 左右の重心移動 |
| 5 | 全身表示 |

全身表示は中央、回転0°、倍率0.78で保存した。v109のスクリーンボタン表示を有効化し、ボタン5にキーボード入力は割り当てていない。既存ホットキー、モデル、テクスチャ、モーション、表情と追従設定はv108を引き継いだ。 [VTube Studioのホットキー仕様](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings#hotkey-actions)

## 実機確認

Windows版VTube Studio 1.35.10で、別のモデルから一覧で凪v109を読み込むと、頭頂と靴底が一部切れた。ボタン5を押すと両方が画面に収まった。その画角のままボタン1を押し、腕を上げて手を振ったあとに待機へ戻ることを確認した。ボタン2〜4は設定を照合した。実カメラ・マイク・物理キーボード、Mac版での動作は未確認。

## 再生成

`python source/package_v109.py <v108のruntime> runtime <ZIPの出力先>` を実行する。ZIPにはv109のモデルフォルダーが含まれる。

モデル・キャラクターは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。収録背景はVTube Studio付属。

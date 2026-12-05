# 瀬尾凪 顔角度XYZ v37（左右の袖口・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v37-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v37-gestures/nagi-v37-gestures.model3.json) · [編集用CMO3](nagi-angle-xyz-v37.cmo3) · [基準のv36](../nagi-angle-xyz-v36/)

左右の手首の描画を袖口の後ろに移しました。右手の演技用の手のひらにも適用し、手首の接続に使う肌色の描き足しを袖口で隠しています。v36のモーションは同じファイルを収録しています。

## 待機姿勢と「説明」の比較

- [VTube Studioの確認画像](nagi-v37-cuffs-vts.png)。同じ正面画角で左からv36の待機、v37の待機、v37の「説明」を表示しています。画面ボタン2で「説明」を通常速度で呼び出し、差し出した右手と下ろした左手の袖口、および待機に戻ったときの両袖口を確認しました。[VTube Studio公式のホットキー解説](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings#hotkey-settings-and-types)
- [修正前後の全身比較動画](nagi-v36-v37-present-comparison.mp4)。左がv36、右がv37です。Cubism Coreで同一の正面画角、同じ時刻を0.4倍速で並べています。待機から右手を差し出して戻るまで収録しています。
- [右手を差し出した位置と全身立ち絵の比較](nagi-v36-v37-present-hand-position.png)。Cubism Coreで待機と「説明」を含む167時点を照合し、左右の手と演技用の手のひらの頂点座標がv36とv37で一致しました。立ち絵とモデルは右手首がどちらも腰より少し下です。立ち絵のほうが手を外側まで伸ばし、前腕も水平に近い角度です。v37は従来の手の位置と軌道で動きます。

[利用条件・クレジット](../../LICENSE.md)

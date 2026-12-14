# 瀬尾凪 全身原画v3 表情・追従試作v107

[v106](../nagi-fullbody-new-art-v3-tracking-v106/)を保全し、「あいさつ」の戻り1.80秒でわずかに淡く見える奥の毛束のハイライトを整えた。

- [1.80・1.83・1.87秒のハイライト拡大比較](preview/wave-return-highlight.jpg)
- [ひじの下と毛束の拡大比較](preview/wave-return-hair.jpg)
- [腕の上げ始めから待機に戻るまでの比較（左 v106・右 v107、無音）](preview/v106-v107-wave.mp4)
- [1.77秒の原画との重ね合わせ](preview/wave-177-overlays.jpg)
- [コマごとの比較結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v107.model3.json)
- [VTube Studio実機の通し再生（全身・拡大、無音）](vts-check/v107-vts-wave.mp4)
- [VTube Studio実機の1.80〜1.87秒の拡大画像](vts-check/v107-vts-return.jpg)

## 調整内容

1.83秒と1.87秒のハイライトの描画色を参考に、1.80秒の毛束の内側だけを調整した。素材の不透明度と輪郭を保った。

## 確認結果

Cubism Coreで、腕の上げ始めから待機に戻るまで前後の待機を含む106コマを、同じ画角で比較した。差分は1.80秒の奥の後ろ髪に収まった。手首の測定座標、手の肌色領域の中央値、モーション曲線、靴の画素、開始と終了の待機姿勢も一致した。

1.77〜1.87秒で、ハイライトの測定範囲の平均RGB値のコマ間変化は最大8.2階調から1.9階調に減った。奥側の輪郭の測定位置、中ほどの毛先の長さ、毛束の隙間の測定値はv106と一致した。

### VTube Studioでの再生

Windows版VTube Studio 1.35.10でv107を読み込み、スクリーンボタン1の「あいさつ」で全身表示と上半身の拡大表示を収録した。どちらも腕を上げて手を振り、腕を下ろして待機に戻った。通常表示の収録からひじの下を拡大すると、約1.80・1.83・1.87秒の3コマで、奥の毛束の内側のハイライトを追える。時刻はCubism Coreの腕の姿勢との照合で推定した。物理キーボード、実カメラ、マイクは今回の検証対象外。

ランタイムの初期倍率では全身が画面に収まらなかったため、PCに追加したv107の表示倍率を全身用に調整した。収録後、仮想カメラとスクリーンボタンを元のオフ状態に戻した。[実機の確認条件](vts-check/verification.json)

モデル・キャラクターは瀬尾凪 / こまいろ日和 / CC BY 4.0。収録背景はVTube Studio付属。 [VTube Studioの収録ガイド](https://github.com/DenchiSoft/VTubeStudio/wiki/Recording-Streaming-with-OBS)

## 再生成

1. [v106の手順](../nagi-fullbody-new-art-v3-tracking-v106/#再生成)で、v106の作業先と `v106-wave.rgb` を用意する。
2. `python source/prepare_v107.py <v106作業先> <v107作業先>` を実行する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
4. `python source/package_v107.py <v106のruntime> <v107作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_v107.py <v106作業先> <v107作業先> <描画クラスのフォルダー> <Cubismのapp>` で重ね合わせと比較動画を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

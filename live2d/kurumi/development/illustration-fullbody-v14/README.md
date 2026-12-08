# 三輪くるみ 全身原画版 v14（頭の左右・開発用）

このページは制作時の記録です。比較動画と検証資料を掲載しています。 当時の配布用ZIP・編集原本に関する記述は制作時点のものです。

基準は [v13](../illustration-fullbody-v13/README.md) のローカルコミット `2d6232ad` です。採用立ち絵から、左右に向き始める途中と左右の決め姿勢を加えた [5姿勢の全身原画](source/yaw-reference.png) をChatGPTで生成しました。全身原画で鼻・顎・耳と襟の位置関係を確認し、リグ側で顔、髪、首、襟、肩の動きの幅を調整しました。原画はポーズの参照で、角度はモデルへの入力値です。

- [v13とv14の全身・上半身比較動画（5.2秒）](preview/kurumi-v14-yaw-comparison.mp4)
- [全身原画5姿勢と両版の比較画像](verification/yaw-reference-comparison.jpg)
- Cubism Editor用 CMO3
- VTube Studio用 SDK 5.0 ZIP
- [Cubism Coreでの検証](verification/core-check.json)

`ParamAngleX` の±8°に中間キーを設け、±15°まで連続して描画します。顔の内側は髪より動きを大きくし、顎から首、襟、肩へ動きを徐々に小さくしました。口はv13で設けた開口と輪郭のキーを保持し、その左右角の間を補間します。VTube Studioの `Head Turn` も同じ角度パラメータで再生するようにしています。以前の原画切り替えのモーションは `head-turn-art.motion3.json` に収録しています。

Cubism Core 6.0.513で−15°〜+15°を0.5°刻みの61点で確認しました。まばたき、開口、眉、顔の傾きを重ねた405条件でも、検査対象のメッシュ頂点が有効な値になりました。正面と既存の全身動作原画14姿勢はv13と画素単位で一致し、左右の靴とスカートの頂点は左右角の走査中に同じ位置を維持しました。

大きく横を向いた全身原画と比べると、v14の耳の見え方と顎の輪郭の変化は控えめです。VTube Studioでのホットキー再生と実カメラ・マイクによる追従は未検証です。あいさつ・紹介の手とおじぎの中間フレームは別途調整します。

Cubism Editor 5.3、Java 21とv13の編集用CMO3・ランタイムを用意すると、`python3 source/build.py` で編集ファイルとZIPを再生成できます。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。[利用条件](../illustration-fullbody-history-license.md)

# 瀬尾凪 全身原画v3 表情・追従試作v18

[v17](../nagi-fullbody-new-art-v3-tracking-v17/)を基に、襟の折り目と内側の陰影を5方向の原画に近づけました。v18専用のモデルIDで保存しています。

- [原画5方向・v17・v18の襟の比較](preview/v17-v18-collar-five-originals.png)
- [途中角度の比較](preview/v17-v18-collar-intermediate.png) · [同じ画角での左右往復動画](preview/v17-v18-collar-turn-comparison.mp4)
- [Cubism Coreの検証記録](preview/v18-verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v18.model3.json)

## 調整と確認

−16°、−8°、0°、＋8°、＋16°の登録原画から襟の布と近くの描線を取り出し、各角度の首の輪郭に合わせて重ねました。中間では先に両側の原画を首の位置に揃え、色と広い陰影を補間し、細い描線は片方の原画を使います。描線が切り替わる付近では細線の強さを弱めています。±4°・±12°付近で折り目が少し淡く見える箇所があります。

Cubism Coreで、通常顔の角度Xを−16°から＋16°まで0.5°刻みと指摘付近6角度の計71姿勢で比較しました。測定した7つの高さでの首幅・中心と、浅深を表すV字の先端位置はすべてv17と一致し、首の中央は連続しています。6表情の左右それぞれからの正面復帰も、開始時の描画と一致しました。Mac版VTube Studioでの実機表示は未確認です。

原画・v17・v18すべてで襟の布として抽出できた領域では、5方向すべてで色の平均誤差と明暗の勾配の平均誤差が減りました。正面では色の平均誤差が18.31から0.86、勾配の平均誤差が20.15から5.88に減っています。数値は同じ640×960 pxの比較画面で得た目安です。

## 全身4動作の検証と制作原本

[全身動作の検証・制作データ・Macでの引き継ぎ](verification/fullbody/README.md)に、同じ画角の比較、入りから待機までのコマ、接地と輪郭の測定をまとめました。

## 再生成

1. [v17の再生成手順](../nagi-fullbody-new-art-v3-tracking-v17/#再生成)に沿って、v17作業フォルダーを用意します。
2. `python source/prepare_v18.py <v17作業先> <v18作業先>` で襟の原画データを反映し、Cubism編集モデルの作業入力を作ります。
3. [v14のビルド](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)と同じスクリプトにv18作業フォルダーを指定し、CMO3とSDK 5.0形式を書き出します。
4. `python source/verify_v18.py <v18作業先> <Cubismのapp>` で画像・動画、測定結果、VTube Studio確認用ZIPを保存します。編集用CMO3とZIPはv18作業フォルダーにあります。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 全身原画v3 表情・追従 v113

[v112](../nagi-fullbody-new-art-v3-tracking-v112/)を基準に、[差が目立った箇所の全身原画16枚](../nagi-fullbody-new-art-v3-v112-key-art-v1/)を反映した開発版です。

[SDK 5.0 ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v113.model3.json) · [待機原画と重ねた動作](preview/alignment-motions.jpg) · [表情](preview/alignment-expressions.jpg) · [顔の向き](preview/alignment-directions.jpg)

## 位置合わせとパーツ切り出し

待機原画v3の640×1024の画像を、Cubism Coreの固定画角640×960に配置した。待機時の頭頂はy=48、左右の靴底はともにy=920。靴を基準に拡大率と平行移動を合わせ、16枚とも左右の靴底がy=920に揃った。靴底中央の左右位置は、各靴とも待機から最大0.5 pxの差だった。

頭頂から顎先までを5 px目盛りで目視測定した。正面待機の約6.2頭身に対し、立位の新規原画は画面上で約5.7〜6.5頭身。＋12°は顎先が低く見えるため約5.7頭身で、画角を合わせたあとも見かけの比率に差が残った。お礼の1.23秒と1.67秒では頭頂が待機より63 px・57 px下がる見え方を保った。

- [位置合わせ済みPNG](art-fit/registered/) · [足裏と頭頂の座標、パーツの配置](art-fit/alignment.json) · [頭身の測定値](art-fit/head-proportions.json)
- [透明背景で切り出した54パーツ](art-fit/parts/)は、袖、袖口、手、後ろ髪、前髪、頬・首、襟、眉・目・口など、各姿勢で見える範囲の素材。隠れた部分の描き足しは含まない。
- 全身動作は、切り出した範囲を使って袖・手・髪・胸元の形と陰影を調整し、前後の作画へ補間した。左右の重心移動では袖口・指先を対象にした。
- 顔向きでは、前髪・横髪・頬脇の作画を各角度の周囲に補間した。共通の胴体・襟・リボンを使い、顔部品は独立したままにした。表情は「少し考える」の眉と目の位置、「静かに驚く」の目の開き、閉じ目の曲線、最大開口の縦幅をキーで調整した。

## 同じ画角の比較動画

左が新規原画、中央がv112、右がv113。各列で全身と確認箇所の拡大を並べています。全身動作は開始から待機復帰まで再生し、最後に原画のあるフレームで止めて比較しています。

| 比較 | 動画 |
| --- | --- |
| あいさつ | [0.27・1.20・1.77秒](preview/wave.mp4) |
| 説明 | [0.83秒](preview/explain.mp4) |
| お礼 | [1.23・1.67秒](preview/bow.mp4) |
| 左右の重心移動 | [0.57・1.23秒](preview/shift.mp4) |
| 顔の左右往復 | [0.57・2.13秒](preview/turncheck.mp4) |
| 表情と固定した顔向き | [4表情と−12°・＋12°](preview/expressions-and-directions.mp4) |

Cubism Core 5.3で5モーション448コマを確認した。各動作の開始と終了は同じ描画に戻り、靴の範囲は全コマでv112と画素単位で一致した。各パーツの対象範囲で測った原画との平均RGB差は16箇所中15箇所で縮小。両目閉眼は27.03から27.15で、原画との差が残った。測定値には描線の濃さや原画の位置合わせの差も含まれる。

VTube Studio同梱のCubism Core 5.0で「説明」用の作画切り替え値57点を検査し、両目開眼、左だけ閉眼、右だけ閉眼で白目・虹彩の表示が対応することを確認した。VTube Studioの画面での再生と実カメラは未確認。

[比較の測定結果](preview/verification.json) · [Core 5.0の描画順と片目確認](preview/core-5.0-draw-order.txt)

## 再生成

1. [v112の再生成手順](../nagi-fullbody-new-art-v3-tracking-v112/#再生成)で書き出し元の素材を準備し、[v112の原画比較](../nagi-fullbody-new-art-v3-tracking-v112/art-audit/#参照原画と再生成)の `render` で固定画角の描画を用意する。
2. `python source/prepare_v113.py <v112の素材フォルダー> <v112描画先> <全身原画16枚のフォルダー> <v113作業先> art-fit` で位置合わせ、切り出し、モデル素材を生成する。頭身の顎先は目視で記録した。
3. `source/build.ps1 -BuildDirectory <v113作業先> -Javac <javac> -CubismApp <Cubismのapp>` でCMO3とSDK 5.0の書き出しを生成する。
4. `python source/package_v113.py <v112のruntime> <v113作業先> runtime` でランタイムとVTube Studio用ZIPを作る。CMO3とZIPは作業先に保存する。
5. `python source/verify_v113.py <v112描画先> art-fit runtime <比較用作業先> <ビルド済みクラスのフォルダー> <Cubismのapp> <全身原画16枚のフォルダー> preview` で比較資料を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

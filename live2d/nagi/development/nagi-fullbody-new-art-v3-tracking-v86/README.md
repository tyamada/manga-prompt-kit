# 瀬尾凪 全身原画v3 表情・追従試作v86

[v85](../nagi-fullbody-new-art-v3-tracking-v85/)を保全し、[指定14時点の新規原画](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/README.md)に合わせて4つの全身動作と顔の左右往復を調整した。

| 動作 | 照合時刻（秒） | 原画との比較 | 同じ画角の通し動画 |
| --- | --- | --- | --- |
| あいさつ | 1.20・1.77 | [重ね合わせ](preview/wave-overlays.jpg) | [v85・v86 比較動画](preview/v85-v86-wave.mp4) |
| 説明 | 0.77・1.20 | [重ね合わせ](preview/explain-overlays.jpg) | [v85・v86 比較動画](preview/v85-v86-explain.mp4) |
| お礼 | 0.30・1.67・2.17 | [重ね合わせ](preview/bow-overlays.jpg) | [v85・v86 比較動画](preview/v85-v86-bow.mp4) |
| 左右の重心移動 | 0.57・1.23・2.47 | [重ね合わせ](preview/shift-overlays.jpg) | [v85・v86 比較動画](preview/v85-v86-shift.mp4) |
| 顔の左右往復 | 0.57・1.07・2.13・2.67 | [重ね合わせ](preview/turncheck-overlays.jpg) | [v85・v86 比較動画](preview/v85-v86-turncheck.mp4) |

## 調整内容

全身原画は頭頂と靴底を基準に拡大率を揃え、靴の中央で横位置を合わせた。腕の演技では袖・袖口・手の輪郭と陰影、お礼では肩・袖・胸元、重心移動では袖口・手・裾を対象にした。原画とモデル間で得た局所的な変位を抑え、指定時刻の前後に補間した。接地と分割された腰の継ぎ目を保った。

顔向き原画は頭頂とリボンの高さを基準に重ね、頬・前髪・目元を含む範囲で顔角度Xを照合した。タイムラインの始端と終端は待機を保ち、照合時刻の前後で顔角度が徐々に変わるようにした。

## 確認結果

Cubism Coreで全5動作を開始前から待機復帰まで確認した。開始・終了姿勢は待機と画素単位で一致し、全コマで靴の範囲の画素はv85と一致した。動画は無音で、全身と確認箇所の拡大を左右同じ画角で収録した。

指定14時点のうち13時点で、調整対象範囲と原画との平均画素差が減った。全身動作は局所RGB、顔向きは頬・前髪・目元のグレー階調で測った。顔向きの0.57秒・1.07秒・2.13秒はそれぞれ正面側へ0.75°調整した。2.67秒ではv85の角度が照合した候補の中で原画に最も近く、その値を採用した。

原画とモデルには指先や袖のしわ、顔の輪郭の差が残っている。VTube Studio実機での再生は未確認。

- [測定値と確認範囲](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v86.model3.json)

## 再生成

1. [v85の再生成手順](../nagi-fullbody-new-art-v3-tracking-v85/#再生成)に沿って作業先と描画クラスを用意し、`source/preview_motions.py` の描画中間出力をv85作業先の `motion-preview/` に置く。
2. `python source/prepare_v86.py <v85作業先> <v86作業先>` で原画を位置合わせし、調整した素材を生成する。
3. `python source/fit_turn_v86.py <v86作業先> <描画クラスのフォルダー> <Cubismのapp>` で顔の左右往復モーションを作る。
4. [v14の手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
5. `python source/package_v86.py <v85のruntime> <v86作業先> runtime` でランタイムを作る。
6. `python source/verify_v86.py <v85作業先> <v86作業先> <描画クラスのフォルダー> <Cubismのapp>` で比較と測定を再生成する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

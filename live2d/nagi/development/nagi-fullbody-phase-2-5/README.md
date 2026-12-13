# 瀬尾凪 全身Live2D フェーズ2.5

[制作計画](../../docs/fullbody-phase-2-5-plan.md)に沿って、[全身原画v3](../nagi-fullbody-new-art-v3/)と[表情・顔向き原画v2](../nagi-fullbody-new-art-v3-expression-art-v2/)を、[統合v19](../nagi-fullbody-new-art-v3-tracking-v19/)のCubism Core描画と比較した。基準モデルはコミット `c4eac15`。本記録は修正前の測定。

## 進捗

- 「あいさつ」の袖口は[v46](../nagi-fullbody-new-art-v3-tracking-v46/)で修正し、Windows版VTube Studioの通常表示・拡大表示で待機復帰まで確認した。
- 「説明」は[v46の原画比較](explain-v46/)を基に、[v47](../nagi-fullbody-new-art-v3-tracking-v47/)で袖と後ろ髪にまたがる横線を修正した。

- [v48](../nagi-fullbody-new-art-v3-tracking-v48/)では「説明」の1.20秒で右ひじの下の毛束の隙間を原画03に合わせ、Windows版VTube Studioで待機復帰まで比較した。

- [v49](../nagi-fullbody-new-art-v3-tracking-v49/)では共通待機の右袖と後ろ髪の横線を修正し、「説明」の開始前から待機に戻るまで同じ画角で検証した。

- [v50](../nagi-fullbody-new-art-v3-tracking-v50/)では「説明」の1.20秒で肩に沿う後ろ髪を原画03に合わせ、Windows版VTube Studioで待機復帰まで確認した。

- [v51](../nagi-fullbody-new-art-v3-tracking-v51/)では「説明」01・02・04の肩の髪、袖下の毛束、指先を原画に近づけ、Windows版VTube Studioで待機復帰まで確認した。

## 固定画角の比較

- 全身原画の17姿勢と全355フレームの確認 · [あいさつ](baseline/wave.jpg) · [説明](baseline/explain.jpg) · [お礼](baseline/bow.jpg) · [左右の重心移動](baseline/shift.jpg)
- [表情・まばたき・視線・口形](baseline/expressions.jpg) · [顔向き5方向と中間4方向](baseline/angles.jpg) · [指摘付近の中間角度](baseline/angle-probes.jpg)
- [「あいさつ03」の対応時刻の比較](baseline/wave-03-time-check.jpg) · [測定値と再現入力](baseline/measurements.json)

全身原画は従来の比較と同じく640×1024から600×960に縮小し、640×960の画面にX=20、Y=0で配置した。全身の比較時刻は[前回の全体比較](../nagi-fullbody-new-art-v3-tracking-v5-art-audit/)を固定して使った。原画とモデルの外形を囲む輪郭の最近傍距離を両方向で取り、平均・95パーセンタイル・最大値を記録した。色の差や内部の描線は拡大画像で見る。顔向きの比較には登録済みの原画を使用し、髪と見えている肌のマスクを照合した。「微笑む」「少し困る」の専用原画は資料にないため、通常顔を参照併記した。これらの2表情の原画一致度は未計測。

| 動作 | v19で優先する差 |
| --- | --- |
| あいさつ | 原画03は手が上がっている。従来の照合時刻1.00秒では腕がまだ上がる途中。1.00〜1.60秒を調べると、演技側の腕を含む領域の輪郭差が最も小さいのは1.53秒だった。平均差は12.61 pxから6.05 pxになるが、姿勢を揃えても手と袖の輪郭差が残った。原画02相当の0.97秒は同領域で平均差1.43 px。 |
| 説明 | 演技側の腕を含む領域の平均差は0.91〜1.56 px。全身外形は平均2.45〜2.90 px。掌返しと髪・袖の内部の描線は別に確認する。 |
| お礼 | 最深に近い原画03の外形の平均差は0.75 px。入りの原画01では演技側の腕を含む領域で3.40 px。入りと戻りの肩、髪と袖、襟を拡大確認する。 |
| 左右の重心移動 | 全身外形の平均差は0.84〜1.57 px。原画01の袖・手を含む側に差が残る。接地を守りながら確認する。 |

全4動作で、終了後の待機画像と開始時の画像は画素単位で一致した。全コマで靴底の高さの変化は最大1 px。顔向きでは首の見える肌の平均輪郭差が＋12°で2.36 px、−12°で1.95 px。色マスクによる測定なので、髪の重なりや陰影も数値に含まれる。

「あいさつ03」は1.00秒を従来条件として比較に残し、1.53秒も姿勢を合わせた評価点として使う。モーションの時刻と形の差をそれぞれ扱い、0.97秒の手首と2.00秒の戻り、v19で修正した前腕袖の線を確認しながら直す。呼吸モーション、VTube Studio実機、音声付きの最終試写はこの基準測定の対象外。

## 再生成

Python 3（NumPy・Pillow・OpenCV）、Cubismの `app`、既存の描画用 `RenderComparison.class` を用意し、`python source/compare_baseline.py <作業出力先> <描画クラスのフォルダー> <Cubismのapp>` を実行する。RGBの中間出力は作業先、比較資料は `baseline/` に生成される。[描画クラスとv19のビルド手順](../nagi-fullbody-new-art-v3-tracking-v19/#再生成)

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

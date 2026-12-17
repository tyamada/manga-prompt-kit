# 瀬尾凪 全身原画v3 表情・追従 v167

[あいさつの比較動画（左 v166、右 v167・無音）](preview/v166-v167-wave.mp4) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v167-VTS.zip) · [Cubismランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v167.model3.json)

[中間原画v1の7枚](../nagi-fullbody-new-art-v3-wave-midpoints-v1/)から、凪の右袖と手の内側の描線・陰影を[開発版v166](../nagi-fullbody-new-art-v3-tracking-v166/)の「あいさつ」に組み込んだ。既存の腕の軌道、指の輪郭、足元、顔の追従と口パクは維持した。確認動画は30 fps、動作開始は0.500秒。VTube Studioでは画面ホットキー1の「あいさつ」で再生する。

| 動画上の中点 | 反映の中心となるコマ（0始まり） | 作画の適用先 |
| --- | --- | --- |
| 0.633秒 | 19 | 動き出す直前の袖 |
| 1.117秒 | 34 | 上げ始めの袖・手 |
| 1.583秒 | 47 | 曲げたひじから手先 |
| 1.867秒 | 56 | 外へ開く手のひらと袖 |
| 2.117秒 | 64 | 肩の横で立てた手と袖 |
| 2.233秒 | 67 | 手首を返す手と袖 |
| 2.733秒 | 82 | 下ろす腕と手 |

最初のコマは待機と同じ姿勢のため、袖の差分を独立したメッシュにし、単体動作の4コマ目（0始まり）と通し確認の19コマ目だけ `ParamNagiWaveEntry` を1にした。残りは原画と既存の作画で布同士、肌同士が重なる範囲に限定し、前後の姿勢へ強さを調整して合計41枚のテクスチャ素材に焼き込んだ。[素材ごとの記録](preview/texture-edits.csv)

## 確認範囲

Cubism Coreで単体82コマと通し567コマを描画し、v166と比較した。各42コマで差があり、対象外のコマ、顔と足元は画素単位で一致した。単体の終了時は開始時の待機姿勢に戻った。モデルの参照先とZIPの展開検査を実施。Windows版VTube Studioでの実機再生は未確認。[コマごとの変化範囲](preview/verification.json)

## 再生成

1. v166の編集用作業フォルダーと通し確認用RGBを用意する。Python、NumPy、Pillow、OpenCV、JDK 17以降、Cubism 5.3、FFmpegを使用する。
2. `python source/prepare.py <v166作業先> <v167作業先> <JDKのbin>` で原画を取り込み、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <v167作業先> -Javac <javac.exe>` を渡す。CMO3は作業先に保存される。
3. `python source/verify.py <v166作業先> <v167作業先> <Cubismのapp>` で検証と梱包を行う。PowerShellで `./source/compare.ps1 <v166作業先> <v167作業先>` を実行して比較動画を作る。

原画・モデル・映像は瀬尾凪 / こまいろ日和（Komairo Hiyori） / [CC BY 4.0](../../LICENSE.md)。生成AIを用いた中間原画の一部を加工して使用。音声は含まない。

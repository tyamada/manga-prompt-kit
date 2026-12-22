# すみれ全身3Dボーン版 v2 指の独立リグ

比較元は `94d001d0`。左右の待機手、右の掌返しの決め姿勢、右の中間画23枚から、親指・人差し指・中指・薬指・小指を分けた。元絵の重なりを参照して各指の付け根と先端を登録し、親指は掌、ほかの4指は共通の指先デフォーマを親にした。付け根側で変形量を抑えて、選んだ指の先に向けて曲げ伸ばしを効かせる。隣り合う指には、シルエット内の不透明な部分だけに重なりを持たせた。

この記録は2D回転で動かした段階。後継の[指節の奥行き版とVTube Studioでの前後比較](finger-depth-review.md)では、同じ独立操作に指節ごとの3Dキーと描画順を追加した。

| 指 | 左右のパラメータID | 最大調整角 |
| --- | --- | ---: |
| 親指 | `ParamThumbBendR` / `ParamThumbBendL` | ±12° |
| 人差し指 | `ParamIndexBendR` / `ParamIndexBendL` | ±10° |
| 中指 | `ParamMiddleBendR` / `ParamMiddleBendL` | ±10° |
| 薬指 | `ParamRingBendR` / `ParamRingBendL` | ±9° |
| 小指 | `ParamLittleBendR` / `ParamLittleBendL` | ±9° |

既定値は0。負側が伸ばす方向、正側が曲げる方向で、範囲は−1〜+1。角度は指の切り出しに与える最大キー値。指を側面から見たときの形は、曲げ伸ばしのボーンガイドと原画を照合した。元絵で重なる指は同じ画角で見える範囲を割り当てているので、指節を関節ごとに操作するリグにはなっていない。

## 掌返しの比較

`Present` は、出入りで各指の動きをずらした4.5秒のモーション。前版の一括調整は `PresentArticulated`、元の掌返しは `PresentBase` から再生できる。

[全身の修正前後動画](verification/finger-articulation-comparison.mp4) ／ [全身のコマ送り](verification/finger-articulation-full.jpg) ／ [袖口と指先の拡大](verification/finger-articulation-cuff.jpg) ／ [指を一本ずつ動かしたCore描画](verification/finger-articulation-controls.jpg)

[正面の比較](verification/finger-articulation-front.jpg) ／ [横の比較](verification/finger-articulation-side.jpg) ／ [斜め45°の比較](verification/finger-articulation-45.jpg)

正面はCubism Coreの描画と、決め姿勢の正面原画を参照した。横・斜めは同じ時刻のボーンガイドを対応する原画に重ねた。各指の色は、親指から順に桃・黄・緑・青・紫。丸印は袖口と手首の接点。

## 検証結果

- 右・左の5指を、掌返しの入力0・0.62・1で正負の端まで単独入力した計60条件で、操作対象の頂点が動いた。ほかの指と、掌・袖口・腕・靴の検査頂点の移動は0 pxだった。
- 固定した正面画角で24 fps・109コマを比較した。Y=560から床までの修正前後のRGB差は0画素。終了時の全身は冒頭とRGB差0画素で待機に戻った。240 Hz・1,081点の靴の検査頂点も移動0 pxだった。
- Cubism Editor 5.3.05のライブラリで50デフォーマ・219 ArtMeshのCMO3を再読み込みして、SDK 5.0で書き出した。Editor画面とViewerでの再生は未確認。Windows Steam版VTube Studioでは掌返しと左右各指の単独動作を固定画角で再生した。[VTube Studioの検証記録と収録](verification/vts-fingers-review.md)を参照。

[個別操作の測定CSV](verification/finger-control-isolation.csv) ／ [検証集計](verification/finger-articulation-results.json) ／ [編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [分割PSD](source/sumire-3d-bone-v2.psd) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json)

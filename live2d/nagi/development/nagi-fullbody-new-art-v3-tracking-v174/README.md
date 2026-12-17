# 瀬尾凪 全身原画v3 表情・追従 v174

[「左右の重心移動」全身動画](preview/shift-v174.mp4) ／ [拡大比較（左v173・右v174）](preview/v173-v174-shift.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v174-VTS.zip) ／ [モデル設定](runtime/nagi-fullbody-new-art-v3-tracking-v174.model3.json)

## 反映した原画と範囲

[v173の姿勢と再生時刻](../nagi-fullbody-new-art-v3-tracking-v173/shift.md)を保ち、[追加01〜28](../nagi-fullbody-new-art-v3-shift-midpoints-v1/README.md)の袖とブラウスのしわ、手の陰影、スカートのひだを取り込んだ。原画とモデルの同じ材質が重なる領域を使い、境界に向けて反映量を下げた。顔の動き、膝や足の位置は従来のモデルを使用。画面ボタン4。無音動画は30 fps、通しF287〜389の103コマ。表示番号は単体の先頭をF0とする。

- 動作中の20枚は該当姿勢のテクスチャに反映。中心コマで最大64%、隣のコマで最大30%とした。ひだはその62%に抑えた。待機に切り替わるF92にはF91の補正を持ち越さない。
- 待機を使うF3・94・96・99と、重心を保つF31・34・71・77の8枚には個別のメッシュと表示パラメータを追加した。単体と通しで同じ時刻に有効にし、前後のコマでは表示を半分にした。姿勢が切り替わるF78ではF77の補正を解除した。
- [テクスチャへの反映記録](preview/texture-edits.csv)の時刻はミリ秒。共用姿勢では追加パーツを作成したときの画素数を記録した。

## 検証

[Cubism Coreの検証記録](preview/verification.json)。単体103コマと通し567コマの両方で、追加した28時点を含む同じ77コマに変化があった。対象外のコマと全コマのY=0〜229、580〜959はv173と画素単位で一致。単体の先頭と終端も一致した。ZIPの38ファイルとランタイムの一致、ホットキーの参照先、両動画の全コマのデコードを確認した。Windows版VTube Studioでの実機再生は未確認。

[28枚の照合結果](preview/art-check.csv)。通し描画の640×960 pxで変更のあった画素のうち、X=176〜463、Y=246〜564、原画のアルファ値が220を超える領域でRGBの平均絶対差を計測した。全28時点で参照原画との差が縮まった。指の形や姿勢の一致度はこの指標では判定できない。

## 再生成

1. v173作業素材と通しRGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを用意する。
2. `python source/prepare.py <v173作業先> <新規作業先> <JDKのbin>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を渡す。
3. `python source/verify.py <v173作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v173作業先> <新規作業先>`、`python source/check_art.py <v173作業先> <新規作業先>` の順に実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

[左右の重心移動の全103コマと原画の比較](preview/shift-audit/README.md)

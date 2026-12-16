# 瀬尾凪 全身原画v3 表情・追従 v172

[「お礼」全身動画](preview/bow-v172.mp4) ／ [拡大比較（左v171・右v172）](preview/v171-v172-bow.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v172-VTS.zip) ／ [モデル設定](runtime/nagi-fullbody-new-art-v3-tracking-v172.model3.json)

## 中間原画19枚の組み込み

[v171](../nagi-fullbody-new-art-v3-tracking-v171/)を基に、[「お礼」の時刻表](../nagi-fullbody-new-art-v3-bow-midpoints-v1/README.md)の追加01〜19を使用した。両動画は通しのF198〜278を切り出した無音の81コマ。30 fps、先頭をF0とし、最終コマは2.667秒。ホットキーは3。

- 対象は両袖、ブラウスのしわと手の陰影。元の絵と追加原画で布同士、肌同士が重なる部分に色を取り込み、境界に向けて弱めた。姿勢、輪郭、顔の動き、足の位置、動作時間はv171を維持した。
- F6・11・16・20・27・32・35・47・52・55・60・63・67の13枚は、該当する作画と隣接する作画のテクスチャに反映した。深いおじぎから動き出すF47はF48側にだけ効果を延ばした。[原画ごとの反映記録](preview/texture-edits.csv)の時刻はミリ秒。
- 待機姿勢を使うF3・70・75・77と、おじぎを保つF39・42の6枚には個別のメッシュとパラメータを追加した。単体と通しの両方で指定コマを最大、隣を半分に設定。F70の直前は別の姿勢なので、F69には重ねていない。

## 検証と再生成

[Cubism Coreの検証結果](preview/verification.json)に、v171から変化したコマと範囲を記録した。単体81コマと通し567コマのうち、それぞれ19時点を含む54コマが変化。対象外のコマ、全コマの上端から235行と580行目以降（0始まり）は完全一致。単体の先頭と終端も一致した。Windows版VTube Studioでの再生は未確認。

1. 重複キー整理済みのv171作業素材と通しRGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを用意する。
2. `python source/prepare.py <v171作業先> <新規作業先> <JDKのbin>` で素材を準備し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を渡す。編集用CMO3は作業先に保存する。
3. `python source/verify.py <v171作業先> <新規作業先> <Cubismのapp>` で検証と梱包を行い、PowerShellで `./source/compare.ps1 <v171作業先> <新規作業先>` を実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

追加確認として、重複キーの整理前後で単体・通しの全描画が一致した。モデル本体は104,272,192バイト。ZIP内の38ファイルとランタイムの一致、ホットキー13件、両動画の81コマのデコードを確認した。

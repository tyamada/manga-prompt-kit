# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v183

[鼻の比較・1/4倍速](preview/nose-slow.mp4) ／ [等速比較](preview/v182-v183-turn-continuity.mp4) ／ [単体比較](preview/v182-v183-turn.mp4) ／ [全6モーション](preview/continuity-v183-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v183-VTS.zip)

「顔の左右往復」で元の顔素材の鼻だけに下地を重ね、一本の線とハイライトを顔向きに合わせて変形・移動する。まばたき中は目頭にかからない幅にした。単体と通しの確認モーションだけで有効になる。v182の目の高さと顎先の制御値はそのまま使用。

[連続画像](preview/nose.png)は紺がv182、緑がv183。[軌道の比較](preview/nose-trajectory.png)と低速動画は左からv182、v183、鼻の振れ幅を合わせた3D。時刻は30 fpsの元動画を基準とし、区間F0は通しF398。

## 鼻の横移動

| 区間秒 | v182 | v183 | 3D参考 |
|---|---:|---:|---:|
|0.633→0.667|−10|−2.5|−2.4|
|0.933→0.967|+8|+2.8|+2.5|
|1.733→1.767|+13|+2.6|+3.2|
|3.033→3.067|−16|−3.0|−3.0|

単位は胸上640×768でのpx。画面右が正。v182は[前回の比較](../nagi-fullbody-new-art-v3-tracking-v182/preview/turn-3d/README.md)で選んだ鼻の短線で、二つの線の濃さの交代も含む。v183は圧縮前の通し映像の鼻の暗部の重心。3Dは正投影した最前点。それぞれ描き方や計測方法が異なるため数値は目安。

[全コマの座標](preview/nose.csv) ／ [軌道計算](source/path.py)。凪の顎先を鼻の振幅に換算した値50%、3Dの振幅調整後の鼻先26%、元の鼻の位置24%を合成し、前後6コマで平滑化。両端を正面に戻し、左端F24と右端F72に合わせて移動幅を調整。単体・通しのMP4とも、この2点以外で鼻の横移動に逆行は見られなかった。

## 確認範囲

- [位置の検証](preview/stability.json)。単体・通しとも97コマの圧縮前描画で、鼻先付近13×13画素の暗部（緑成分206未満）が1領域。通しの全コマを拡大して目視でも確認した。
- v182の画像照合による開眼時の高さの推定差は単体97コマで最大0.03 px、通し84コマで最大0.02 px。閉眼線付近の暗い画素と顎の領域は一致。
- [Coreの比較](preview/verification.json)。単体97コマ、通し567コマ中、差があるのは区間F1〜95の鼻周辺のみ。先頭と末尾、ほかの5モーションは圧縮前に画素一致。ZIPは全ファイルをruntimeと照合。VTube Studio実機、カメラ、マイクは未確認。

## 再作成



v182の編集用素材と比較用RGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを使用。

1. `python source/prepare.py <v182作業先> <新規作業先>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を指定。
2. `python source/verify.py <v182作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v182作業先> <新規作業先>` を実行。
3. `python source/continuity.py <新規作業先>/compare/continuity-v183.rgb <採用音声WAV>` で全編を書き出し、`python source/measure.py <v182作業先> <新規作業先>` で計測する。続いて `python source/slow.py <v182作業先> <新規作業先>` で低速比較を作る。

瀬尾凪 ／ こまいろ日和 ／ [CC BY 4.0](../../LICENSE.md)。全編の音声は **VOICEVOX:波音リツ**。[アクセント試聴版3](../nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json)を0秒から使用し1・5・10秒から各1秒を照合。時間差は各0サンプル。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)が適用される。区間動画は無音。
3D参考映像は VRoid Studio 旧ベータ版 HairSample_Female ／ pixiv ／ [CC0](https://vroid.pixiv.help/hc/ja/articles/4402614652569)。v182の比較動画から使用。

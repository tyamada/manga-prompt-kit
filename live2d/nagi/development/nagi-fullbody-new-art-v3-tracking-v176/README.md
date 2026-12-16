# 瀬尾凪 全身原画v3 フェーズ2.5 v176「顔の左右往復」

[単体・F7](preview/turn-v176.mp4) ／ [拡大比較（左v175・右v176）](preview/v175-v176-turn.mp4) ／ [通しの該当区間](preview/turn-continuity-v176.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v176-VTS.zip) ／ [モデル設定](runtime/nagi-fullbody-new-art-v3-tracking-v176.model3.json)

## 原画の反映

- [v175の時刻表](../nagi-fullbody-new-art-v3-tracking-v175/turn.md)と[追加した中間原画29枚](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)を使用。単体F0〜96、通しF398〜494。30 fps、無音。動画はモデルの胸上を拡大した。
- 髪、襟・ブラウス、リボンの色が近い箇所を原画から取り込み、輪郭付近で強さを落とした。各原画のパーツを1つずつ追加し、顔向きの変化に応じて前髪付近の頂点を動かす。[素材別の反映量](preview/texture-edits.csv)は透過度を設定したテクスチャ画素数で、色を使って分類した概算。
- [単体](runtime/motions/TurnCheck.motion3.json)と[通し](runtime/motions/ContinuityCheck.motion3.json)で ParamNagiTurnArt に単体フレーム番号を渡す。各パーツは指定時刻で最も強く、前後の追加原画の時刻に向けて徐々に薄くなる。先頭と終端は補正なし。顔向きの入力曲線と既存の輪郭・表情は保持した。通常の顔追従だけではこの補正は作動しない。

## 検証

[Cubism Core描画記録](preview/verification.json) ／ [原画別の照合表](preview/art-check.csv)

単体97コマと通し567コマを比較し、F1〜95に当たる95コマのみに変化があった。単体の先頭と終端は一致。全コマでY366以降、ほかのモーションはv175と画素単位で一致。v175の単体と通しで表情などに差があった延べ121,525画素は両方ともv176で元の値を保持した。

29時点すべてで原画との色の差が縮まった。640×960描画で変更があり、原画のアルファ値が230を超える画素についてRGB平均絶対差を求め、29時点を均等に平均した値は単体・通しとも9.80から6.55に減少。顔の角度や輪郭の一致度はこの値では判定できない。

モデルとホットキーの参照先、ZIPの内容とランタイムの一致、3本の動画の全コマのデコードを確認した。Windows版VTube Studioでの実機再生は未確認。

## 再生成

v175作業素材、単体と通しの非圧縮描画（turn-v175.rgb、continuity-v175.rgb）、単体描画のパラメータ表（turn-v175.csv）、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを用意する。

1. `python source/prepare.py <v175作業先> <新規作業先> <JDKのbin>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を渡す。
2. `python source/verify.py <v175作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v175作業先> <新規作業先>`、`python source/check_art.py <v175作業先> <新規作業先>` の順に実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

[「顔の左右往復」の全97コマと原画の比較](preview/turn-audit/README.md)

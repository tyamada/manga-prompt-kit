# 瀬尾凪 全身原画v3 フェーズ2.5 v177「顔の左右往復」

[単体・F7](preview/turn-v177.mp4) ／ [拡大比較（左v176・右v177）](preview/v176-v177-turn.mp4) ／ [通しの該当区間](preview/turn-continuity-v177.mp4) ／ [原画との比較](preview/face.png) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v177-VTS.zip)

## 変更範囲

[v176の比較](../nagi-fullbody-new-art-v3-tracking-v176/preview/turn-audit/README.md)と[中間原画](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)を参照。30 fpsの単体F0〜96と通しF398〜494。時刻は単体の先頭を0秒とし、左右は画面基準。

- 眉は顔の原画に描かれた線と、通常表情用の眉が重なっていた。「顔の左右往復」の間は ParamNagiTurnClean で通常眉を非表示にして、原画の眉と前髪の重なりを残した。考え込む表情の眉は独立して動く。通常追従や他モーションでは以前の眉を使用する。
- F47〜49でF48に限って輪郭の硬い正面画が入るのを避けるため、F48の顔向き入力を0.046594から0.15に変更。F47からの1区間をステップにして、正面の前後の原画を直接つないだ。開始・終了の正面画は維持した。
- 目と口の横位置を ParamNagiTurnOffset で調整。既存の顔向きに対する位置調整に加算し、口に連動する鼻も追従させた。F47〜63、F86〜95に補正を配分した。F50とF94は原画どおりに寄せると前後で移動方向が反転するため、補正量を抑えた。元の29枚の補正パーツやまばたきの曲線は維持している。

## 検証

[手順と結果の記録](preview/verification.json) ／ [原画との差](preview/positions.csv) ／ [全コマの位置・移動量・輪郭指標](preview/trajectory.csv)

- [眉の比較（上v176、下v177）](preview/brows.png)。単体97コマで重複していた眉が消えたことを目視と描画差で確認。通し567コマでは対象内の49コマに変化があった。通しでは通常の眉が元々隠れている表情もある。対象外の470コマと全コマのY242以降は圧縮前の640×960描画でv176と一致した。単体の先頭と終端も一致。
- 顔の輪郭の硬さの目安として、圧縮前のX255〜384、Y110〜198をグレーに変換してLaplacianの分散を比較。F47→48→49が2661→7049→2412から2596→2526→2211になり、正面だけ突出する変化がなくなった。
- 両瞳と口の横位置はv176の比較と同じ方法で、640×768動画と同時刻の原画を計測。F50・53・56・59・94すべてで3点とも原画との差が縮まった。F47〜60で両瞳は左へ逆行せず、F91〜96では右へ逆行しない。口の薄い線や圧縮の影響で数pxの誤差があり得る。F50は最大8 px、F94は最大5.5 pxの横差が残る。
- モデル・ホットキーの参照、ZIP内のファイルとランタイムの一致、3本の動画の各97コマの復号を確認。Windows版VTube Studioでの実機再生は未確認。

## 再生成

v176の作業素材と通し・単体の非圧縮描画、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを用意する。

1. `python source/prepare.py <v176作業先> <新規作業先>` と[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)の `-BuildDirectory <新規作業先> -Javac <javac.exe>` を順に実行する。
2. `python source/verify.py <v176作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v176作業先> <新規作業先>`、`python source/measure.py <v176作業先> <新規作業先>` の順に実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

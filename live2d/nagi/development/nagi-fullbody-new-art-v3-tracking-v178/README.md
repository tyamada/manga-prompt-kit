# 瀬尾凪 全身原画v3 フェーズ2.5 v178「口の開閉」

[確認動画](preview/mouth-v178.mp4) ／ [拡大比較（左v177・右v178）](preview/v177-v178-mouth.mp4) ／ [原画比較 前半](preview/art-1.png)・[後半](preview/art-2.png) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v178-VTS.zip) ／ [モデル設定](runtime/nagi-fullbody-new-art-v3-tracking-v178.model3.json)

## 反映内容

[追加した中間原画12枚](../nagi-fullbody-new-art-v3-mouth-midpoints-v1/README.md)を、[v177の確認動画](../nagi-fullbody-new-art-v3-tracking-v177/mouth.md)と同じ[通しモーション](runtime/motions/ContinuityCheck.motion3.json)末尾の無音区間に反映した。動画は通しF504〜566を胸上に拡大。30 fps、動画F0〜62。

- 唇と口内は原画12枚から範囲を切り出し、周囲をぼかしてなじませた。各パーツの高さは開口入力の変化に合わせて変形させ、前後で不透明度を調整した。F28〜36の最大開口にはF26の絵を使い、F53〜62の待機は元のモデルを使用する。
- F9・11・13・15は目元も別パーツとして取り込んだ。閉眼中のF12はF11とF13の両方を使う。[原画別の使用画素数](preview/texture-edits.csv)は透過度を設定したテクスチャ画素の数。
- 原画の表示に ParamNagiMouthArt と ParamNagiBlinkArt を追加した。既存の口の開閉、まばたき、顔向きの入力曲線は維持した。従来と同じく通し再生で確認する。通常のマイク入力やカメラ追従だけでは今回の補正パーツは表示されない。

## 検証

[Cubism Coreの検証記録](preview/verification.json) ／ [原画との照合](preview/art-check.csv)

通し567コマ中、動画F1〜47とF49〜52の計51コマに変化があった。目元はF9・11〜13・15のみ変化。最大開口中は全9コマが同一で、F53以降は冒頭と一致した。対象区間以外の504コマはv177と画素単位で一致。元の通しモーションの曲線と他のモーションファイルも維持した。

320×384に換算した胸上で、口元（X153〜172・Y163〜179）と目元（X127〜198・Y130〜151）のRGB平均絶対差を測定した。口元12枚の平均は9.34から3.87、目元4枚の平均は12.73から10.34になり、全対象で差が縮まった。色の差に基づく指標で、形や動きの一致度を直接表す値ではない。唇の外側は肌色になじませた。眉はv177を維持しているため、通常顔の眉の下に短い線が見える場合がある。

両動画は63コマずつ復号し、モデルとホットキーの参照、ZIPとランタイム全43ファイルの一致を確認。Windows版VTube Studioでの実機再生は未確認。

## 再生成

v177作業素材と通しの非圧縮描画、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを用意する。

1. `python source/prepare.py <v177作業先> <新規作業先> <JDKのbin>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を渡す。
2. `python source/verify.py <v177作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v177作業先> <新規作業先>`、`python source/measure.py <v177作業先> <新規作業先>` の順に実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

[確認動画の全63コマと原画の比較記録](preview/mouth-audit/README.md) ／ [コマ別の比較ページ](preview/mouth-audit/index.html)

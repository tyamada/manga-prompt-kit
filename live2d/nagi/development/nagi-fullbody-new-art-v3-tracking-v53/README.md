# 瀬尾凪 全身原画v3 表情・追従試作v53

[v52](../nagi-fullbody-new-art-v3-tracking-v52/)を保全し、[「お礼」の全区間比較](../nagi-fullbody-phase-2-5/bow-v52/)で確認した上半身と太ももの横線を修正した。

- [固定画角の通し比較（左 v52、右 v53）](preview/v52-v53-bow.mp4)
- [袖・胴・後ろ髪の拡大](preview/torso-seam.jpg)
- [太ももの拡大](preview/thigh-seam.jpg)
- [描画検証](preview/verification.json) · [素材の境界測定](preview/source-joins.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v53.model3.json)

## 原因と修正

素材の座標Y=357で上半身が、Y=646で胴と脚が別々のArtMeshに分かれていた。どちらの境界も両側の素材に絵が連続していたが、個別に描画すると境界に背景が透けて明るい筋になった。上の境界は640×960の比較画面のY=334、下はY=605に対応する。「お礼」の56枚は三つの素材を元の座標で一体化した。共通待機は、上下の素材を太ももの高さで一体化した。モーション曲線はv52を引き継いだ。

## 確認結果

Cubism Coreで0〜2.667秒の161点を確認した。元の白い筋は上半身と太ももの両方で解消した。スカート中央の裾の高さと両足の靴底の計測座標は全点でv52と一致し、修正後も2.333秒から開始時の待機描画と一致した。固定画角で全身と二箇所の拡大を並べた。VTube Studioの実機再生は今回の確認範囲外。

## 再生成

1. [v52の再生成手順](../nagi-fullbody-new-art-v3-tracking-v52/#再生成)でv52の作業先を用意する。
2. `python source/prepare_bow_join.py <v52作業先> <v53作業先>` で素材をつなぎ直す。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v53.py <v52のruntime> <v53作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. `python source/verify_bow_join.py <比較作業先> <描画クラスのフォルダー> <Cubismのapp> preview` で通し動画と測定資料を作成する。素材の境界測定は手順2で作成した `source-joins.json` を参照する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

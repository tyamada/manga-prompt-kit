# 三輪くるみ Live2D v11 眉の表情拡張

[v10](../v10/README.md)（モデル `807fc8a`）を基にした全身開発版です。左右の眉を独立したArtMeshに分け、既存の眉角度と眉変形にキーを追加しました。顔と前髪に残っていた旧眉線を取り除くため、該当箇所だけを補筆しています。眉は前髪の奥に描画し、頭と体の傾きに追従します。左右の表記はキャラクター本人から見た向きです。

| ファイル | 内容 |
| --- | --- |
| [model3.json](runtime/kurumi-v11-introduction.model3.json) | 実行モデルの入口。テクスチャ・モーション・表情を含む `runtime/` 一式を使用 |
| [編集用CMO3](source/kurumi-v11-introduction.cmo3) | 左右の眉のArtMesh、角度・丸み・上下のキー |
| [同画角・同音声の比較試写](preview/kurumi-v10-v11-brow-comparison.mp4) | 左がv10、右がv11。20秒、音声付き |
| [正面と左右斜めの比較](preview/kurumi-v11-brow-comparison.jpg) | X 0、−8、+8度で得意げと驚きを比較 |
| [発話とまばたきの組み合わせ](preview/kurumi-v11-eye-and-speech-check.jpg) | 同じ3方向で開眼、右半目、両目閉眼を発話と組み合わせた画像 |
| [検証記録](verification/brow-check.json) | Cubism Coreでの座標計測とruntimeのSHA-256 |

## 操作

- Cubism Viewerに `model3.json` を読み込み、`BrowExpressionCheck` を選ぶと、正面、顔X −8度、+8度の順で、得意げ・驚きそれぞれのニュートラル→弱→強→戻りを再生できます。紹介モーション由来のまばたき・視線・呼吸・発話の開口カーブを同時に再生します。比較動画では同じモーションを両版に適用し、v10試写のナレーションを同じ位置で使用しています。
- 表情を個別に使う場合は、表情一覧の `Smug`（左片眉を上げる得意げな顔）と `Surprise`（両眉を丸く上げる驚き）を使用します。表情設定は眉・笑い目・口形を指定し、発話の開閉は既存の `ParamMouthOpenY` で駆動します。

| パラメータID | 既定値 | 得意げ 強（左／右） | 驚き 強（左／右） |
| --- | --- | --- | --- |
| `ParamBrowLY` / `ParamBrowRY` | 0 / 0 | 0.65 / 0 | 0.80 / 0.80 |
| `ParamBrowLAngle` / `ParamBrowRAngle` | 0 / 0 | 0.77 / 0 | 0.14 / 0.14 |
| `ParamBrowLForm` / `ParamBrowRForm` | 0 / 0 | 0.44 / 0 | 0.96 / 0.96 |
| `ParamEyeLSmile` / `ParamEyeRSmile` | 0 / 0 | 0.32 / 0.32 | 0 / 0 |
| `ParamMouthForm` | 0 | 0.58 | −0.34 |

眉3組のモデル範囲は従来どおり各−1〜+1です。角度の正方向は眉尻を上げ、変形の正方向は中央を上げて丸みを強めます。試写の弱段階では眉の強設定の40%を使用しました。併用確認は `ParamAngleX` が0・±8、`ParamBodyAngleZ` が0・±3（各既定値0）、`ParamBreath` が0・1（既定値0）、`ParamEyeLOpen` / `ParamEyeROpen` が0・0.5・1（既定値1）、`ParamMouthOpenY` が0・0.55（既定値0）です。

## 検証結果

Cubism Coreで3,240通りの組み合わせを照合しました。眉の角度・丸みはそれぞれ単独で動作し、両版共通の45メッシュの頂点座標は、同じ入力値で一致しました。虹彩メッシュの座標は同じ顔向きと視線で開閉しても変わらず、完全閉眼時は白目の不透明度が0になり、虹彩も既存のクリッピングで隠れました。組み合わせ画像で前髪の重なり、半目・閉眼時の発話、首と襟の接続を確認しました。従来の6本のモーションは同一ファイルです。

編集用CMO3はCubism Editor 5.3の読み込み機構で再読み込みしました。比較動画はCubism Coreから固定画角で描画しています。Cubism Viewer本体でのv11通し再生、配信アプリ、顔X ±8度を超える複合動作は未検証です。

キャラクター・採用原画はこまいろ日和 / Komairo Hiyori。権利を保有する独自素材・モデル・モーション・文書・映像部分に [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。比較試写の合成音声は **VOICEVOX:四国めたん**（ノーマル）で、CC BY 4.0の対象外です。[利用条件と音声規約](../v01/README.md#利用条件)

# 三輪くるみ Live2D v05 正面全身開発版

採用原画を基に、袖をまくった白ブラウス、黄色のリボンとシュシュ、本人左の腕時計、紺のスカートと靴下、茶色のローファーを全身で揃えました。両手は空け、腕を胴から離した姿勢です。顔と髪は[v04](../v04/README.md)から引き継ぎ、胴と襟の接続に合わせてポニーテール素材の下端を調整しました。

| ファイル | 内容 |
| --- | --- |
| [正面全身原画](source/kurumi-v05-full-art.png) | 透過付きの全身合成 |
| [パーツ分けPSD](source/kurumi-v05-full.psd) | 顔・髪を含む33層。新規の胴体側は16層 |
| [編集用CMO3](source/kurumi-v05-full.cmo3) | 顔のリグと全身のArtMesh |
| [実行用モデル](runtime/kurumi-v05-full.model3.json) | Cubism SDK 5.3形式。テクスチャと試験モーションを同梱 |
| [全身プレビュー](preview/kurumi-v05-full-runtime.png) · [顔の開閉比較](preview/kurumi-v05-face-check.jpg) | Cubism Coreによる実行モデルの描画 |
| [検証記録](verification/full-rig-check.json) | キャンバス、開閉データ、実行ファイルのSHA-256 |

`runtime` フォルダーを一式保存し、Cubism Viewer 5.3.05で `kurumi-v05-full.model3.json` を開きます。`motions` の `FrontControls` で左右のまばたきと口の開閉、`FrontSpeech` で発話用モーションを確認できます。L/Rはキャラクター本人の左右です。

Cubism Viewer 5.3.05で全身表示と `FrontControls` の再生を確認しました。肩の外側に旧素材の細い線が残る箇所があり、全身可動版で調整します。Cubism Coreで、頭頂と靴底がキャンバス内に収まること、左右の目と口を個別に6段階ずつ動かした際に顔のメッシュ位置がv04と一致すること、および胴・手・足の主要メッシュが顔操作の影響を受けないことを確認しました。全身プレビューはCoreのオフライン描画です。

この版では立ち姿と顔の開閉を確認できます。袖・手首・膝などの隠れる部分の描き足し、全身の可動、接地、表情、髪揺れ、音声付き収録は後続版の検証対象です。

キャラクター・採用原画はこまいろ日和 / Komairo Hiyori。胴体の作画は採用原画を参照した生成素材を基に制作しました。独自の素材・モデル・文書には、権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。使用音源は **VOICEVOX:四国めたん**（ノーマル）です。[利用条件と音声規約](../v01/README.md#利用条件)

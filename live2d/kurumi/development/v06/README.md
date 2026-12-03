# 三輪くるみ Live2D v06 紹介ショート用開発版

ベースは [v05 正面全身開発版](../v05/README.md) のコミット `e8e4dca` です。全身の立ち姿とv05の部品を基に、顔・目・口・髪に紹介用の変形を追加しました。[こよみ](../../../../examples/shorts/koyomi-introduction-motion-20261201/README.md)と[凪](../../../../examples/shorts/nagi-introduction-motion-20261201/README.md)の紹介ショートを演出の参考にしました。

| ファイル | 内容 |
| --- | --- |
| [編集用CMO3](source/kurumi-v06-introduction.cmo3) | 全身モデルと紹介用パラメータ |
| [model3.json](runtime/kurumi-v06-introduction.model3.json) | 紹介ショートに組み込む入口。テクスチャとモーションを含む `runtime/` 全体を使う |
| [introduction.motion3.json](runtime/motions/introduction.motion3.json) | 20秒・30fps。うなずき、小物を見る、考える、ひらめく、問いかける、笑顔 |
| [音声付き確認動画](preview/kurumi-v06-introduction.mp4) | 四国めたん（ノーマル）。モデルと音声を共通の時間軸で書き出した試写 |
| [斜め向きでの開閉比較](preview/kurumi-v06-turn-blink.jpg) | X +13で発話口と開眼・半目・閉眼を重ねた比較 |
| [検証記録](verification/introduction-check.json) | 各IDの既定値・確認範囲・モーション内での実値と実機確認 |
| [音声合成クエリ](verification/introduction-audio-queries.json) | VOICEVOX CORE 0.17.0、スタイルID 2。台詞と開始秒を収録 |

## パラメータ

L/Rはキャラクター本人の左右です。眉はv05からの既存IDを使い、横髪には左右別のIDを追加しました。

| 機能 | v06のID | 既定値 | 確認範囲 |
| --- | --- | --- | --- |
| 横を見る | `ParamAngleX` | 0 | −4〜+13 |
| うなずき・顔を上げる | `ParamAngleY` | 0 | −10〜+7 |
| 首の傾き | `ParamAngleZ` | 0 | −5〜+8 |
| 横・縦の視線 | `ParamEyeBallX` / `ParamEyeBallY` | 0 / 0 | X −0.21〜+0.61、Y −0.20〜+0.22 |
| 左右の目の開閉 | `ParamEyeLOpen` / `ParamEyeROpen` | 各1 | 0〜1 |
| 左右の笑顔目 | `ParamEyeLSmile` / `ParamEyeRSmile` | 各0 | 0〜1 |
| 左右の眉の上下 | `ParamBrowLY` / `ParamBrowRY`（こよみの `ParamBrowLAdjustY` / `ParamBrowRAdjustY` に対応） | 各0 | −1〜+1 |
| 開口と口形 | `ParamMouthOpenY` / `ParamMouthForm` | 0 / 0 | 開口0〜1、口形−1〜+1 |
| 左右の横髪 | `ParamHairSideL` / `ParamHairSideR`（こよみと同じID） | 各0 | −1〜+1 |
| 前髪・ポニーテール | `ParamHairFront` / `ParamHairBack` | 各0 | −1〜+1 |

## 再生と確認

Cubism Viewer 5.3.05で `runtime/kurumi-v06-introduction.model3.json` を開き、`motions → Introduction → introduction.motion3.json` を再生します。音声付きで再確認するときは、合成クエリの各区間を指定秒から配置した20秒WAVを作り、Viewerの「音声」欄に指定します。動画に出る色紙は映像側の小物です。髪の遅れはモーションに記録しており、ポニーテールは頭の動きから約0.23秒遅らせています。

Viewerでは音声を割り当てた確認用モデルを読み込み、`Introduction` を再生し、全身表示のまま顔の傾きと開口を目視しました。Cubism Coreでは17パラメータを個別に9点ずつ確認し、左右の横髪が独立して動くことと、顔操作中に襟のある胴体・腕・脚の頂点が固定されることを確認しました。横向きと正面へ戻る途中は通しモーション、X +13での開眼・半目・閉眼と発話の重なりは比較画像でも確認できます。

現段階の角度付けは紹介用の小振幅です。まぶたは既存素材を変形する方式で、閉眼時に淡い輪郭が見えます。耳脇・髪の根元・襟は比較画像で重なりを確認できます。拡大すると襟の近くに細い旧素材の線が残る箇所があります。動画はCoreのオフライン描画で、音声だけを後からずらす補正はありません。Viewerの再生・収録経路の遅延は未測定です。

キャラクター・採用原画はこまいろ日和 / Komairo Hiyori。独自のモデル・モーション・文書・映像部分には権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。合成音声はCC BY 4.0の対象外です。クレジットは **VOICEVOX:四国めたん**（ノーマル）です。[利用条件と音声規約](../v01/README.md#利用条件)

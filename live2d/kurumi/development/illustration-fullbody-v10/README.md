# 三輪くるみ 全身原画版 v10（開発用）

全身ポーズ・表情原画 v1を使って、[全身原画版v9](../illustration-fullbody-v9/README.md)に3モーションと6表情を追加しました。作画の基準は採用立ち絵と動作指示です。土台に使ったローカルv9の編集用CMO3のSHA-256は `8e0ff31286227dac8829cceb30163bca814e72fc67387ed4b82dea80283370fb` です。

- [Cubism Coreでの全身プレビュー（13.9秒・無音）](preview/kurumi-v10-core-preview.mp4)
- [Cubism Editor用CMO3](source/kurumi-illustration-v10.cmo3)
- [VTube Studio用 SDK 5.0 ZIP](kurumi-illustration-v10-sdk50.zip)
- [Cubism Coreの確認記録](verification/core-check.json)

## モーション

| VTube Studioのホットキー名 | 内容 |
| --- | --- |
| Guts Pose | 右拳を腰から胸、肩の横へ上げ、腕を戻します。 |
| Idle Weight Shift | 中央、本人右足、中央、本人左足、中央の順で支持を移します。両足の靴の位置を登録し、原画3枚から中間6枚を補いました。 |
| Smiling Greeting | 右手を顔の横で開いて笑顔を見せ、胸元まで下ろします。 |

6表情は `Art Neutral`、`Art Smile`、`Art Laugh`、`Art Smug`、`Art Surprise`、`Art Worried` です。すべての表情を解除するには `Clear expressions` を使います。原画モーションの再生中は、そのシーン用の表情を表示します。

ZIPを展開して、中の `kurumi-illustration-v10` フォルダーを VTube Studio の `Live2DModels` に置きます。モデルを選んで、使用するホットキーにキーを割り当てます。重心移動はホットキーで1サイクルを再生する設定です。

## 確認範囲

- Core 6.0.513でSDK 5.0書き出しのMOC3を読み込み、全身動作15状態、表情6状態を個別に確認しました。実際の曲線データを30 fpsで評価し、3モーションとも最後に通常表示へ戻ることを確認しました。
- 原画を表示していないときの中立、顔角度、左右向き、おじぎ、開口と半目をv9と同じ設定で比較しました。416 × 880 pxでRGB各成分の最大差は2（0–255）でした。
- 新しい動作と表情は全身の原画切り替えです。表示中のポーズと表情は原画に固定されます。Steam版 VTube Studio の実機で行ったモーション確認は[制作履歴](../illustration-fullbody-history.md#v10-v11-vts-check)を参照してください。カメラ・マイクによる追従は未検証です。

## 編集と利用条件

原画の切り出し・接地登録は [prepare_cels.py](source/prepare_cels.py) と [cel-registration.tsv](source/cel-registration.tsv)、組み込みは [BuildKurumiPoses.java](source/BuildKurumiPoses.java)、モーションとホットキーの設定生成は [package_runtime.py](source/package_runtime.py) に記録しました。[build.sh](source/build.sh) は Cubism Editor 5.3、Java 21、PythonのPillow・NumPy・OpenCV、および隣接するv9の編集用CMO3と補助コードを使います。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。新しい動作・表情はChatGPTで生成した全身原画を参照しています。権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。[利用条件とクレジット](LICENSE.md)

制作記録にある参照原画は、採用正面立ち絵を基に ChatGPT で描き起こしたものです。編集用CMO3と導入用ZIPは当時の書き出しです。ビルド用ソースの再実行には v9 の編集用CMO3と補助コード、制作時の原画シートも必要です。

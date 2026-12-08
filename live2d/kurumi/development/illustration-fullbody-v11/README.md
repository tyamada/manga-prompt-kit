# 三輪くるみ 全身原画版 v11（開発用）

動作の全身原画v2と本人左への待機原画の描き直しを組み込んだ開発版です。[前回v10](../illustration-fullbody-v10/README.md)と同じv9の編集用CMO3を土台に使いました。土台のSHA-256は `8e0ff31286227dac8829cceb30163bca814e72fc67387ed4b82dea80283370fb` です。

- [Cubism Core 全身プレビュー（無音）](preview/kurumi-v11-core-preview.mp4)
- [待機姿勢のv10・v11比較](verification/idle-comparison.png)
- [Cubism Editor用CMO3](source/kurumi-illustration-v11.cmo3)
- [VTube Studio用 SDK 5.0 ZIP](kurumi-illustration-v11-sdk50.zip)
- [Cubism Coreの再生確認](verification/core-check.json)

| ホットキー | 内容 |
| --- | --- |
| Guts Pose | 右拳を腰から胸、肩横へ上げて戻す4枚の全身原画。 |
| Idle Weight Shift | 中央から本人右へ移して戻り、本人左へ移して中央に戻る1サイクル。移動途中も全身原画を順に表示します。 |
| Smiling Greeting | 構え、手を上げる途中、開いた手と笑顔、下ろしを描いた4枚の全身原画。 |

待機の原画は靴底の高さと両靴の中心を揃え、同じ倍率を縦横に適用しています。各姿勢の輪郭は原画のままで、モーションは1枚ずつ切り替えます。左寄りには、新しいシートの2・4枚目を採用しました。組み込んだ左寄り3姿勢で靴の中心間隔の残差は原画で最大6 pxです。

ZIP内の `kurumi-illustration-v11` をVTube Studioの `Live2DModels` に置き、各ホットキーにキーを割り当てます。6種の原画表情は従来どおり `Art Neutral`、`Art Smile`、`Art Laugh`、`Art Smug`、`Art Surprise`、`Art Worried` です。原画表示中は作画した姿勢と表情に固定され、モーション終了後に通常表示へ戻ります。

Cubism Core 6.0.513でSDK 5.0書き出しを読み込み、全身14姿勢、6表情、3モーションの通常表示への復帰を確認しました。待機中は1枚ずつ表示され、同じ姿勢の表示中はメッシュの座標が変わらないことを30 fpsで確認しました。Steam版 VTube Studio の実機で行ったモーション確認は[制作履歴](../illustration-fullbody-history.md#v10-v11-vts-check)を参照してください。カメラ・マイクによる追従は未検証です。

作画の登録値は [cel-registration.tsv](source/cel-registration.tsv)、組み込みと出力は [build.sh](source/build.sh) と [package_runtime.py](source/package_runtime.py) に記録しました。ビルドにはCubism Editor 5.3、Java 21、PythonのPillow・NumPy・OpenCVと、v9の編集用CMO3・補助コードを使用します。

『ためし部』三輪くるみと採用原画は、こまいろ日和 / Komairo Hiyori。権利を保有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) を適用します。[利用条件とクレジット](LICENSE.md)

制作記録にある参照原画は、採用正面立ち絵を基に ChatGPT で描き起こしたものです。編集用CMO3と導入用ZIPは当時の書き出しです。ビルド用ソースの再実行には v9 の編集用CMO3と補助コード、制作時の原画シートも必要です。

# 瀬尾凪 全身原画v3 表情・追従試作v109

[v108](../nagi-fullbody-new-art-v3-tracking-v108/)を保全し、別モデルIDのVTube Studio用ランタイムに「全身表示」を追加した。モデル一覧から切り替えた直後に頭頂や靴底が切れた場合は、画面右側の**スクリーンボタン5**を押すと、中央の全身画角に約0.25秒で戻る。

- [ボタン5を押す前後の実機比較](preview/v109-vts-full-body-button.jpg)
- [確認条件と測定結果](preview/verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v109.model3.json)
- [ボタン2〜4の通し再生（全身・拡大、無音）](gesture-check/v109-vts-gestures.mp4)
- [ボタン2〜4の動き始め・途中・待機への復帰](gesture-check/v109-vts-gestures.jpg)
- [動作中のVTube StudioとCubism Coreの目元比較](gesture-check/v109-vts-gesture-eyes.jpg)

[全5動作の原画との重ね合わせと測定結果](art-comparison/)

## 割り当て

| スクリーンボタン | 動作 |
| --- | --- |
| 1 | あいさつ |
| 2 | 説明 |
| 3 | お礼 |
| 4 | 左右の重心移動 |
| 5 | 全身表示 |

全身表示は中央、回転0°、倍率0.78で保存した。v109のスクリーンボタン表示を有効化し、ボタン5にキーボード入力は割り当てていない。既存ホットキー、モデル、テクスチャ、モーション、表情と追従設定はv108を引き継いだ。 [VTube Studioのホットキー仕様](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings#hotkey-actions)

## 実機確認

Windows版VTube Studio 1.35.10で、別のモデルから一覧で凪v109を読み込むと、頭頂と靴底が一部切れた。ボタン5を押すと両方が画面に収まった。その画角のままボタン1を押し、腕を上げて手を振ったあとに待機へ戻ることを確認した。

ボタン2〜4も同じ全身画角で実機再生した。「説明」は腕の差し出し・手のひら返し・戻し、「お礼」はおじぎから起き上がるまで、「左右の重心移動」は左右の移動から中央へ戻るまで確認した。3動作とも待機へ復帰した。全身映像と部位の拡大は同じ収録から作成した。[収録条件と測定結果](gesture-check/verification.json)

カメラ入力を使わないVTube Studioの収録では、「説明」と「左右の重心移動」の途中に両目が閉じる場面があり、待機に戻ると開眼した。Cubism Coreで左右の目の開度を1に指定した代表姿勢では、両動作とも開眼していた。「お礼」の閉眼はCubism Coreでも閉眼カーブに従って再現した。VTube Studioでの目の開閉パラメータの入力値は未取得のため、原因と追従中の再現性は未確認。実カメラ・マイク・物理キーボード、Mac版での動作も今回の確認対象外。

## 再生成

`python source/package_v109.py <v108のruntime> runtime <ZIPの出力先>` を実行する。ZIPにはv109のモデルフォルダーが含まれる。

モデル・キャラクターは瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)。収録背景はVTube Studio付属。

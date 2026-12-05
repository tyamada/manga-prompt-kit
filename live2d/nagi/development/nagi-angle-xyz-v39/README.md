# 瀬尾凪 顔角度XYZ v39（「説明」の手首・開発版）

[VTube Studio用 SDK 5.0 ZIP](nagi-v39-vtube-studio-sdk50.zip) · [ランタイム入口](nagi-v39-gestures/nagi-v39-gestures.model3.json) · [編集用CMO3（v38共通）](../nagi-angle-xyz-v38/nagi-angle-xyz-v38.cmo3)

「説明」で手を差し出したとき、右手の指先がやや水平に近づくよう、既存の手首パラメータ `ParamGestureWristR` を調整しました。モーション中の最大値を0.36から0.92へ変更し、腕を下ろす途中の約1.49秒までに0へ戻します。1.8秒の尺と腕・前腕の軌道を保っています。v38と同じモデル本体を使用し、他のモーションは同じファイルを収録しています。

## 比較と確認

- [VTube Studioの確認画像](nagi-v39-present-wrist-vts.png)。画面ボタン2で通常再生し、手を差し出した姿勢、腕を下ろす途中、待機に戻った姿勢を確認しました。両袖口と手首のつながりを確認しました。
- [同じ画角・時刻の比較動画（0.4倍速）](nagi-v38-v39-present-wrist-comparison.mp4)は左がv38、右がv39です。Cubism Coreで描画した無音の比較です。
- [手首の拡大比較](nagi-v38-v39-wrist-detail.png)は左がv38、右がv39です。上からモーションの約0.59秒、1.15秒、1.33秒です。差し出した姿勢で指先の向きが変わり、比較動画の開始と終了の画素は一致しました。

[利用条件・クレジット](../../LICENSE.md)

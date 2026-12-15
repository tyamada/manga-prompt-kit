# 瀬尾凪 全身原画v3 表情・追従試作v112

[v111](../nagi-fullbody-new-art-v3-tracking-v111/)を保全し、VTube Studioで「説明」の再生中に目と口の描線が消える問題を修正した。

- [VTube Studioの通し比較（左 v111・右 v112、無音）](vts-check/v111-v112-camera-off-explain.mp4)
- [目元とひじ下の拡大比較](vts-check/eyes-and-hair.jpg) · [お礼の閉眼と開眼](vts-check/bow-eye-check.jpg)
- [測定値と照合時刻](vts-check/verification.json)
- [全モーション・表情・顔向きの原画比較動画](art-audit/)
- [SDK 5.0 ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v112.model3.json)

## 原因

「説明」のモーションは作画を切り替える `ParamNagiTrackingFrame` のみを動かす。VTube Studioのカメラなし記録で、閉眼に見える区間を含めて左右の目の開度は1、「お礼」用の閉眼値は0だった。

v111の目・眉・口の角度補正ワープでは、作画切り替えパラメータのキーが1までだった。「説明」で値が95のとき、VTube Studio同梱のCubism Core 5.0では、全身の作画の描画順が1069、右の白目が24、口の描線が10になり、開眼している顔パーツが下地の後ろに隠れた。Cubism Core 5.3で同じ姿勢を描いた場合は目と口が表示された。

v112では、目・眉・口の変形キーを作画切り替えパラメータの最大値まで延ばし、動作中の変形を端まで同じ値で保った。Core 5.0で同じ姿勢を評価すると、全身の作画が1049、右の白目が1051、口の描線が1062になった。目を開いたままにするモーションキーは追加せず、左右のまばたきの入力割り当てを保持した。

## 確認結果

Windows版VTube Studioでカメラ・マイク入力を使わず、スクリーンボタン5で両版を同じ中央の全身画角にし、ボタン2で「説明」を腕の差し出し始めから待機復帰まで再生した。v112では、差し出し途中・手のひら返し・戻し途中も目と口が表示された。約0.90秒と1.80〜1.90秒のひじ下は、v111で整えた毛先のまま表示された。拡大画像の時刻は腕の姿勢から照合した目安。背景はVTube Studio付属。

「お礼」では頭を下げたときに閉眼し、待機復帰で開眼した。Cubism Core 5.3の全5動作と待機を含む573コマで、修正前後の差は各コマ最大2画素・RGB最大1階調で、目周辺に収まった。テクスチャとモーションはバイト単位で一致した。実カメラのまばたき入力は未検証。

### 実カメラ検証前の確認

VTube Studioの設定では、左目の入力 `EyeOpenLeft` が `ParamEyeLOpen`、右目の入力 `EyeOpenRight` が `ParamEyeROpen` に割り当てられている。「説明」の開始から待機復帰までの85コマをCubism Coreで描画し、両目を開いた状態と左右それぞれの閉眼を照合した。全コマで差分は指定した側の目元に収まり、ひじ下の毛先を含む範囲は画素単位で一致した。実カメラによる検出は、カメラ前で操作できるときに確認する。

[片目ずつ閉じた比較画像](vts-check/core-mapped-blink-precheck.jpg) · [測定記録](vts-check/core-mapped-blink-precheck.json)

### VTube Studio APIによる左右独立の開閉確認

Windows版 VTube Studio 1.35.10でカメラをオフにし、APIから「説明」を3回再生した。両目開眼、左目のみ閉眼、右目のみ閉眼の順に、腕の差し出し前から待機に戻るまで同じ画角で収録した。左右はモデル本人から見た方向。閉眼側の開度は再生中に0.001未満で、反対側は0.999以上を保った。待機復帰後は両目の開度入力を1に戻し、開眼表示を確認した。

約0.90秒の差し出しと約1.83秒の戻しを重ねて見ると、ひじ下の毛先に片目の開閉に伴う位置ずれや欠けは見られなかった。動画フレーム間の比較では収録時刻の違いで袖の姿勢も微妙に異なるコマがある。実カメラでの検出は未検証。

[同じ画角の通し比較（左 両目開眼・中央 左目閉眼・右 右目閉眼）](vts-check/v112-vts-api-eyes.mp4) · [差し出しと戻しの比較画像](vts-check/v112-vts-api-eyes.jpg) · [測定記録](vts-check/v112-vts-api-eyes.json)

## 再生成

1. [v111の再生成手順](../nagi-fullbody-new-art-v3-tracking-v111/#再生成)で作業先を用意し、`python source/prepare_v112.py <v111作業先> <v112作業先>` を実行する。
2. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)でCMO3とSDK 5.0を書き出す。Javaヒープは `-Xmx8g`。
3. `python source/package_v112.py <v111のruntime> <v112作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
4. `python source/inspect_vts_core.py <VTube Studio同梱のCubism Core DLL> <確認するmoc3>` で描画順を確認する。
5. `python vts-check/compare_eyes.py <v111録画> <v112録画> <v111のCore描画出力先>` で比較画像と動画を再生成する。録画は固定全身画角で680×820のモデル領域を抜き出し、前後の待機区間を含める。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

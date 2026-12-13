# 瀬尾凪 全身原画v3 表情・追従試作v49

[v48](../nagi-fullbody-new-art-v3-tracking-v48/)を保全し、共通の待機姿勢で右袖と後ろ髪を横切っていた細い線を修正した。元の素材では上半身がY=357で上下に分かれ、描画時に分割境界の1行が明るく見えていた。共通待機で使う二枚を元の位置で一枚に合成し、同じ胴体の座標系で描くようにした。

- [VTube Studioの通し比較動画](preview/v48-v49-vts-explain.mp4)（左 v48、右 v49）
- [開始前の待機](preview/v48-v49-vts-idle.png) · [手を差し出した姿勢](preview/v48-v49-vts-hold.png) · [待機復帰後](preview/v48-v49-vts-return.png)
- [測定結果](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v49.model3.json)

## 確認結果

Windows版VTube Studioでv49の「説明」を画面ボタンから再生した。開始前から待機復帰後までを収録し、前回収録したv48と同じ画角で手と袖の動きを基準に同期した。開始前と復帰後の拡大で、右袖と後ろ髪を横切る線は見えなくなった。左右の靴底の計測点は前後版とも同じ座標で、各収録での最大移動は0 pxだった。

Cubism Coreの640×960出力を60 fps相当で170点確認した。待機のY=334、X=210〜297で対象行の平均RGBと隣接二行の平均との差を測ると、開始時と復帰後の両方で +24.03 → −0.09 階調だった。1.20秒のv48・v49は画面全体が画素単位で一致し、[原画03との毛束の隙間の比較](../nagi-fullbody-new-art-v3-tracking-v48/preview/explain-03-hair-overlay.png)で測った最大輪郭差も1.41 pxのままだった。今回の修正範囲は右袖と後ろ髪を横切っていた待機素材の分割境界。

## 再生成

1. [v48の再生成手順](../nagi-fullbody-new-art-v3-tracking-v48/#再生成)でv48の作業先を用意する。
2. `python source/prepare_idle_join.py <v48作業先> <v49作業先>` で待機素材を結合する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v49.py <v48のruntime> <v49作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. [固定画角の再描画手順](../nagi-fullbody-phase-2-5/explain-v46/#再生成)でv48・v49のCore描画を保存する。VTube Studioで同じ位置と倍率による900×1502・30 fpsの収録を用意し、`python source/verify_idle_join.py <Core出力先> <v48収録> <v49収録> preview` で再比較する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

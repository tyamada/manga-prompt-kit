# 瀬尾凪 全身原画v3 表情・追従試作v50

[v49](../nagi-fullbody-new-art-v3-tracking-v49/)を残し、「説明」の1.20秒で画面左の肩に沿う後ろ髪を原画03に合わせた。原画と編集素材の輪郭は同じ位置だったが、肩まで影響するモデルの変形により、描画した外縁が画面左へ最大約6 px出ていた。肩周辺の18枚の素材で外縁のずれを補い、調整量を前後の姿勢に向けて弱めた。

- [1.20秒の原画03とv49・v50の重ね合わせ](preview/explain-03-shoulder-overlay.png)
- [VTube Studioでの通し比較（左 v49、右 v50）](preview/v49-v50-vts-explain.mp4)
- [確認結果](preview/verification.json) · [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v50.model3.json)

## 確認結果

| 原画03との比較、640×960、1.20秒 | v49 | v50 |
| --- | ---: | ---: |
| 肩に沿う後ろ髪の最大輪郭差 | 5.83 px | 2.00 px |
| 肩に沿う後ろ髪の平均輪郭差 | 4.20 px | 0.31 px |
| 右腕側全体の最大輪郭差 | 5.83 px | 2.83 px |

Cubism Coreで60 fps相当の170点を比較し、変更は0.933〜1.983秒の64点、描画上のX=215〜261・Y=195〜315に収まった。右ひじ下の毛束の隙間は1.20秒でv49と画素単位で一致し、待機時の横線も再発しなかった。原画01・02・04の右腕側には最大約7 pxの差が残る。

Windows版VTube Studioでv50の「説明」を画面ボタンから再生し、開始前から待機復帰後まで収録した。通し比較では、v49の収録と同じ倍率・位置で手と袖の動きを基準に同期した。左右の靴底の計測点は両版で同一座標で、各収録中の移動は0 pxだった。

## 再生成

1. [v49の再生成手順](../nagi-fullbody-new-art-v3-tracking-v49/#再生成)でv49の作業先を用意する。
2. `python source/prepare_explain_shoulder_hair.py <v49作業先> <v50作業先>` で肩周辺の素材を更新する。
3. [v14のビルド手順](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)で編集用CMO3とSDK 5.0形式を書き出す。今回のJavaヒープは `-Xmx8g`。
4. `python source/package_v50.py <v49のruntime> <v50作業先> runtime` でランタイムとVTube Studio用ZIPを作る。
5. [固定画角の再描画手順](../nagi-fullbody-phase-2-5/explain-v46/#再生成)でv49・v50のCore描画を保存する。VTube Studioで同じ位置と倍率による900×1502・30 fpsの収録を用意し、`python source/verify_explain_shoulder_hair.py <Core出力先> <v49収録> <v50収録> preview` で再比較する。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

# 瀬尾凪 原画v3「あいさつ」回転リグ v2

[原画v3の「あいさつ」03](../nagi-fullbody-new-art-v3/art/wave-03.png)と[v1](../nagi-fullbody-new-art-v3-greeting-rig-v1/)の1.07秒を比較しました。原画では胸元の布が胴体側に残ります。v1の右上腕袖 `UpperSleeve_R` には、毛束に沿う胸元の布と細い離れた帯が含まれていました。そのレイヤーだけを描画して、右肩の回転で袖と一緒に動くことを確認しました。

v2は待機PSDの袖ぐりを基準に切り分け直し、胸元を `ChestAtArmhole_R` として胴体に割り当てています。脇の後ろ髪とブラウスの下地は、上げた原画を優先して切り口まで補いました。ひじは深い角度で変形が一点に集中しないように、上腕袖と前腕袖のメッシュへ分散させています。元の分割PSDとv1の編集データは保全しています。

- [原画とv1・v2の1.07秒比較](preview/source-and-rig-comparison.png)
- [v1の右上腕袖を単独表示・非表示にした確認](preview/arm-layer-origin.png)
- [v1・v2の同じ画角による通し再生](preview/v1-v2-comparison.mp4)
- [編集用CMO3](nagi-fullbody-new-art-v3-greeting-rig-v2.cmo3) · [確認用CAN3](nagi-fullbody-new-art-v3-greeting-rig-v2.can3)

Cubism Editor 5.3.05でv2のCAN3を開き、腕の上げ始め、ひじを深く曲げて手首を振る区間、待機への戻りを確認しました。同じパラメーター値と画角でv1・v2をそれぞれ82フレーム描画し、袖口と手のつながりを見比べました。最初と最後は同じ待機画像に戻ります。拡大では深く曲げたひじの内側に小さな暗い折れが残ります。[Coreの確認記録](preview/core-verification.json)

再生成には `source/build.ps1` を使います。[v1の再生成手順](../nagi-fullbody-new-art-v3-greeting-rig-v1/README.md)の依存関係に加え、PythonのOpenCVが必要です。`source/compare.py` は、比較用の2つの `greeting-full.rgb` と参考原画を使います。

キャラクター・素材は こまいろ日和 / Komairo Hiyori。[利用条件](../../LICENSE.md)

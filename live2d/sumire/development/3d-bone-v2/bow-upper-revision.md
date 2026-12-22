# すみれ全身3Dボーン版 v2 おじぎの上半身修正

修正前は `b9dc48e1`。比較には[同版のおじぎ原画](art/bow-raw.png)、修正前後のCMO3から書き出したSDK 5.0ランタイム、既存の検証モーションを使用した。512×1024の全身画角と床線を共通にし、礼の原画は靴底の間隔と床線で位置を合わせた。原画は礼の決め姿勢の参照として並べた。

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [分割PSD](source/sumire-3d-bone-v2.psd) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json)

[全身の三者比較動画](verification/bow-upper-comparison.mp4) ／ [全身コマ送り](verification/bow-upper-full-sequence.jpg) ／ [最深部の全身](verification/bow-upper-peak-full.jpg) ／ [最深部の拡大](verification/bow-upper-peak-detail.png) ／ [5.667秒の前後5コマ](verification/bow-upper-eye-entry.png) ／ [7.125秒の前後5コマ](verification/bow-upper-eye-return.png)

## 上半身と目元

最深部に向かって、頭部の縦横の投影を補正し、胸・首・袖山を共通の補正で上方・外側へ動かした。袖への量は下に向けて減らした。目・まぶた・左右のリム・ブリッジの位置を対応づけ、顔の中央には片方の原画の線を使った。頭部に写り込んだ襟の色も切り分け、頭部の表示が重なる区間を短くした。

6.167秒の最深部で、髪の外端と肩の輪郭の折れ目を目視で計測した。数値は同じ512 px幅の画面上のおおよその座標と幅。

| 部位 | 靴底を合わせた原画 | 修正前 | 修正後 |
| --- | ---: | ---: | ---: |
| 頭頂のY座標 | 39 px | 162 px | 97 px |
| 髪の外端間の幅 | 248 px | 198 px | 231 px |
| 肩の輪郭の折れ目間の幅 | 246 px | 166 px | 204 px |

5.667秒と7.125秒を中心に、前後2コマずつを同じ位置で拡大した。両時刻とも、修正前に混在していた上下二組のまぶた・眼鏡のリムを一組に揃えた。頭頂は原画より58 px低い。髪と肩にも画像上の幅差が残る。

## 接地と復帰

- Cubism Coreの24 fps・205コマで、画面Y=500から下の裾・太腿・脚・靴は修正前後のRGB差0画素。重心移動の復帰とおじぎ終了後の待機も、修正後の冒頭と全身のRGB差0画素。
- 240 Hz・2,041点で、靴メッシュ頂点の差は最大0.000092 px未満。頭部の最大不透明度は全サンプルで1。頭部メッシュの一時的な重なりは240 Hzで7点、比較映像の24 fpsでは0コマ。
- Editor 5.3.05のライブラリで保存済みCMO3の再読み込みを確認した。この修正のViewer、VTube Studio、Editor画面上での再生は未確認。

[座標CSV](verification/bow-upper-revision-landmarks.csv) ／ [全コマ集計](verification/bow-upper-revision-results.json) ／ [240 Hzの測定CSV](verification/contacts-core.csv)

比較資料は[計測スクリプト](source/review_bow_upper.py)に修正前後のCore画像フォルダーを渡して再生成できる。画像には音声素材を使用していない。[利用条件](../independent-fullbody-v1/LICENSE.md)

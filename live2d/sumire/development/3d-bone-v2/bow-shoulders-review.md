# すみれ全身3Dボーン版 v2 おじぎの肩と袖

修正前は `20150833`。胸パーツと袖パーツの両方に白い袖の輪郭が入り、礼で投影が離れたときに肩口で二重に見えていた。脇にも余分な紫の補描が見えていた。

正面原画の袖付け線で胸と袖を切り分けた。袖の布をベストの下に補い、礼では袖山を胸の投影に合わせ、脇から肘にかけて腕ボーンの変形に戻した。肩口から余分な袖の輪郭が消え、脇の紫のはみ出しも解消した。

[肩・袖のコマ送り](verification/bow-shoulders-close-up.png) ／ [原画と最深部の全身比較](verification/bow-shoulders-full.jpg) ／ [修正後の全身動画](verification/fullbody-contact-review.mp4)

同じ画角で5.500秒、5.917秒の入り、6.167秒の最深部、6.542秒、7.125秒、7.500秒の起き上がりを比較した。最初と最後の待機も確認した。既存のモーション、頭部のパーツ、腕以外の投影データはビット単位で一致した。Coreの24 fps・205コマで、裾・太腿から画面下端までの修正前後のRGB差は0画素。おじぎ後と重心移動後の待機は修正後の初期姿勢と全身のRGB差0画素だった。240 Hz・2,041点で靴の頂点位置の移動は最大0.000092 px未満。

Editorのライブラリで新しいCMO3の再読み込みを確認した。Viewer、VTube Studio、Editor画面での再生は未確認。

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [測定値](verification/bow-shoulders-results.json) ／ [比較の再生成](source/review_bow_shoulders.py)

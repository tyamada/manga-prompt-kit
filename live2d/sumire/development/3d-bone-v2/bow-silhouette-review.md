# すみれ全身3Dボーン版 v2 おじぎの奥行きと衣装の曲線

修正前は `23b6de1d`。おじぎの原画と修正前後のCore描画を、靴底と床線で揃えた。最深部は6.167秒。同じ全身画角で、入り、最深部、起き上がり、待機復帰を確認した。

[原画・修正前・修正後の全身比較](verification/bow-silhouette-full.jpg) ／ [出入りのコマ送り](verification/bow-silhouette-frames.jpg) ／ [修正後の全身試写](verification/fullbody-contact-review.mp4)

- 肩は胸郭の前傾に追従させ、肘・手首の後傾を作る腕のピッチを最大9°から39°に調整した。最深部の手首は、肩に対して3D計算上で左右とも約35 px後方から約149 px後方へ移った。手首の画面位置は約38 px上がり、手がスカートの脇に寄った。袖山は胸の変形につなぎ、腕の外側だけ曲がりをなだらかにした。
- 肩から腰への前傾に胸表面の奥行きを加え、胸の下と腰の布の影は礼が深くなるにつれて出るようにした。既存の編集用PSDに礼用の影レイヤーを追加した。
- カーディガン下端とスカート上端には共通の曲線を与えた。裾に向かって曲率を緩め、太腿上端の影も裾と一緒に動かした。スカートの縦のひだと素材分割を引き継いだ。

[衣装の測定座標](verification/bow-silhouette-landmarks.csv) ／ [骨の投影座標と奥行き](verification/bow-silhouette-joints.csv)

画面中央でスカート上端は修正前のY=466からY=432へ移った。原画はY=429。中央に対する左右の上端の持ち上がりは原画で13〜14 px、修正前で4 px、修正後で12〜13 px。裾の左右の持ち上がりは原画で11〜12 px、修正前で5〜6 px、修正後で12〜13 pxだった。

## 検証範囲

Cubism Coreの24 fps・205コマで、画面Y=720から床までは修正前とRGB差0画素。重心移動後と礼の後の待機は冒頭と全身のRGB差0画素。240 Hz・2,041点で、靴の頂点差は最大0.000092 px未満。修正前後のおじぎ前に、頭や肩の輪郭で最大2画素の描画差がある。原画と比べると、肩の高さと袖の長さ、ひだごとの形には差が残っている。

Cubism Editor 5.3.05のライブラリで保存したCMO3を再読み込みし、SDK 5.0を書き出した。Viewer、VTube Studio、Editor画面での再生は未確認。

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [検証集計](verification/bow-silhouette-results.json) ／ [比較の再生成](source/review_bow_silhouette.py)

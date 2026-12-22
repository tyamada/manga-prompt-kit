# すみれ全身3Dボーン版 v2 掌返しの輪郭修正

比較元は `de0accab`。手が側面を向くところで幅が狭くなり、待機の手と開いた掌が一度に切り替わっていた。2枚の手首、親指側、指先に対応点を置き、手首を固定して23枚の中間画を作った。輪郭が一つずつ移るように登録し、側面を向くときの幅を広げ、指先の暗い縁を補った。

[同じ全身画角の修正前後動画](verification/palm-contour-comparison.mp4) ／ [全身コマ送り](verification/palm-contour-full.jpg) ／ [入りの拡大](verification/palm-contour-entry.png) ／ [戻りの拡大](verification/palm-contour-return.png)

[袖の原画・修正前・修正後](verification/palm-contour-sleeve.png)では、決め姿勢の上腕袖から前腕袖への曲がりと、カフスから手首への連続を比較した。肘の両側をつなぐ補間範囲を広げ、袖の内側の折れを緩めた。上腕の細長い形、曲げた前腕のふくらみ、袖口の角度を参照しながら、肩側の付け根と手首の基準点を保った。原画とは前腕の布のひだや手の描き込みに差がある。

512×1024、24 fps、4.5秒のCore描画を同じ画角で比較した。手首の移動と回転を除いて輪郭を重ね、回転中の隣接11組を測定した。最大の輪郭差は482→267画素。手が最も細く見える区間では、肌色で抽出できた最小面積が524→933画素、輪郭付近の暗色画素の最小値が37→96になった。[測定集計](verification/palm-contour-results.json) ／ [コマ別CSV](verification/palm-contour-frames.csv)

109コマでY=560から床までの修正前後のRGB差0画素。最終コマは冒頭の待機と全身でRGB差0画素。240 Hz・1,081点の靴のメッシュ移動0 px。24 fpsで手が重なるコマは0。240 Hzでは隣接した手の絵の短い重なりが13点あり、全点で少なくとも1枚の手が不透明だった。既存のおじぎと重心移動のモーションファイルは同一で、205コマも従来版とRGB差0画素。

Cubism Editor 5.3.05のライブラリで34デフォーマ・65 ArtMeshのCMO3を再読み込みし、SDK 5.0に書き出した。Viewer、VTube Studio、Editor画面での再生と指の独立操作は未確認。

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [比較の再生成](source/review_palm_contours.py)

[右腕のボーンと前後角の調査](palm-depth-audit.md)

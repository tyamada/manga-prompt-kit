# 瀬尾凪 全身原画v3 フェーズ2.5 v175「左右の重心移動」

[全身動画](preview/shift-v175.mp4) ／ [拡大比較（左v174・右v175）](preview/v174-v175-shift.mp4) ／ [肩と胸元の比較](preview/detail.png) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v175-VTS.zip)

[前版の比較](../nagi-fullbody-new-art-v3-tracking-v174/preview/shift-audit/README.md)と[原画一覧](../nagi-fullbody-new-art-v3-shift-midpoints-v1/README.md)に対応。画面ボタン4、30 fps、単体F0〜102、通しF287〜389。時刻と左右は単体動画の先頭と画面を基準にした。

## 調整

- F5〜91に使う68姿勢の上下パーツが接するキャンバスY357で、境界の頂点だけを上下に各0.65動かして重ねた。動画のY334に出ていた線を抑えた。
- 待機との境で肩と後ろ髪の幅の変化をF5〜9、F87〜91に分散。手の補正は前腕から徐々に強めた。
- F28〜38の共用姿勢と追加の袖に ParamNagiShiftHands を設定。F28は「重心移動02」に向けて両手を右下へ寄せ、F31〜34でいったん落ち着かせた。F37は両手の間隔が広いv112に寄せつつ、v85と前後の原画も考慮した。F24〜27とF39〜44もつないだ。F61〜67は右手を補正し、F68の保持位置を越えて大きく戻らないようにした。
- [手の位置](preview/hands.csv)は画面左・右の肌色領域上部の重心から算出。動画−原画の差で右と下が正。F37の旧原画2案のみ頭頂と靴底を合わせた。単位は640×960画面のpx。手首の関節や指先そのものを測った値ではない。

## 検証

[全コマの計測](preview/movement.csv) ／ [Cubism Coreの比較](preview/verification.json)

- F5〜91の横線は87コマすべてで解消。Y334のX235〜404のRGB平均と上下1行の平均との差は、圧縮前で+12.68〜+18.26から−0.71〜+0.56、動画で+14.06〜+18.64から−0.69〜+0.49階調になった。画面右の肩・髪の外縁（Y245〜299の中央値）の移動はF4→5で6→0 px、F91→92で7→1 px。
- F28の左右の手の距離は3.42→0.86、4.10→1.06 px。F37のv112との差は7.23→5.00、9.72→5.85 px。v85では左が2.27→4.46と離れ、右は3.65→0.63 pxと近づいた。F28とF37の直前・直後1コマの両手の移動量は各0.46 px以内。F65の画面右手は4.09→2.13 px。F64〜66の右手Xは438.80→440.10→440.01 px。
- 単体103コマと通し567コマで同じ87コマだけが変化。先頭と終端は一致し、他のモーション、全コマのY0〜159、Y598〜959はv174と画素単位で一致。Y564〜597の差はF35の座標(247,597)の青成分204→203のみ。ホットキー、モデル参照、ZIP内のファイル一致、両動画の全コマのデコードを確認。Windows版VTube Studioの実機再生は未確認。

## 再生成

v174作業素材と通しRGB、JDK 17以降、Cubism 5.3、Python、NumPy、OpenCV、Pillow、FFmpegを用意する。

1. `python source/prepare.py <v174作業先> <新規作業先>` の後、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1)に `-BuildDirectory <新規作業先> -Javac <javac.exe>` を渡す。
2. `python source/verify.py <v174作業先> <新規作業先> <Cubismのapp>`、PowerShellで `./source/compare.ps1 <v174作業先> <新規作業先>`、`python source/measure.py <v174作業先> <新規作業先>` の順に実行する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

# 瀬尾凪 v112 原画照合用の全身イラスト v1

[v112の比較記録](../nagi-fullbody-new-art-v3-tracking-v112/art-audit/)で差が目立った箇所に対し、新規の全身イラスト16枚を描き起こしました。[全身原画v3の待機](../nagi-fullbody-new-art-v3/art/idle.png)を全枚共通の人物・制服・靴の基準にし、各時刻の姿勢、表情、向きは下表の原画を参照しました。

[動作8枚](preview/motions.jpg) · [表情4枚](preview/expressions.jpg) · [顔の向き4枚](preview/face-directions.jpg)

| 分類 | 全身原画PNG | v112のフレーム・入力 | 作画で照合した箇所 | 姿勢・顔の参照 |
| --- | --- | --- | --- | --- |
| 動作 | [あいさつ 0.27秒](art/wave-f008.png) | F008 | 腕の上げ始め。上腕袖と後ろ髪の境。 | [参照](../nagi-fullbody-new-art-v3/art/wave-01.png) |
| 動作 | [あいさつ 1.20秒](art/wave-f036.png) | F036 | 前腕袖の折れと、ひじ下の毛先。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-120.png) |
| 動作 | [あいさつ 1.77秒](art/wave-f053.png) | F053 | 手を振って戻すときのひじの外縁と後ろ髪。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/wave-177.png) |
| 動作 | [説明 0.83秒](art/explain-f025.png) | F025 | 手のひらを返す途中の指先とひじ下の毛束。 | [参照](../nagi-fullbody-new-art-v3/art/explain-02.png) |
| 動作 | [お礼 1.23秒](art/bow-f037.png) | F037 | 深いおじぎ。閉眼と耳、両肩、後ろ髪。 | [参照](../nagi-fullbody-new-art-v3/art/bow-03.png) |
| 動作 | [お礼 1.67秒](art/bow-f050.png) | F050 | 起き上がり始め。後ろ髪と胸元の陰影。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/bow-167.png) |
| 動作 | [重心移動 0.57秒](art/shift-f017.png) | F017 | 袖口・指先とスカートの間隔、両足の接地。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/shift-057.png) |
| 動作 | [重心移動 1.23秒](art/shift-f037.png) | F037 | 中央へ移る途中の袖口・指先とスカート脇。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/shift-123.png) |
| 表情 | [少し考える 100%](art/thinking-100.png) | 100% | 前髪の間に見える眉、左右の目の開き。 | [参照](../nagi-fullbody-new-art-v3-expression-art-v2/art/thinking-100.png) |
| 表情 | [静かに驚く 50%](art/surprise-50.png) | 50% | 軽い見開き、眉の高さ、小さく開いた口。 | [参照](../nagi-fullbody-new-art-v3-expression-art-v2/art/surprise-50.png) |
| 表情 | [最大開口](art/mouth-100.png) | 開口 1.00 | 口の縦幅、上唇と口角。 | [参照](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-100.png) |
| 表情 | [両目閉眼](art/blink-both.png) | 左右 0.00 | まつ毛の曲線と閉じ目の目尻。 | [参照](../nagi-fullbody-new-art-v3-expression-art-v2/art/blink-both.png) |
| 顔の向き | [顔の左右往復 0.57秒](art/turn-f017.png) | F017 | 画面左へ振る途中の前髪・目・頬。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/turncheck-057.png) |
| 顔の向き | [顔の左右往復 2.13秒](art/turn-f064.png) | F064 | 画面右へ深く振ったときの前髪、奥側の目と顎。 | [参照](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/turncheck-213.png) |
| 顔の向き | [顔の角度X −12°](art/angle-minus12.png) | −12° | 耳から頬・顎、首へのつながり。 | [参照](../nagi-fullbody-new-art-v3-tracking-v13/art/painted/minus12.png) |
| 顔の向き | [顔の角度X ＋12°](art/angle-plus12.png) | ＋12° | 頬・横髪、首から襟とリボンのつながり。 | [参照](../nagi-fullbody-new-art-v3-tracking-v13/art/painted/plus12.png) |

F000は各モーションの開始フレーム、時刻は30 fpsでの表示です。顔の±12°は対応するモデル入力値です。往復中の2枚は、時刻指定の原画の向きを描いています。

全16枚を頭頂から靴底まで収めました。PNGは背景を含む生成出力で、キャンバス上の頭頂・靴底・各関節の座標合わせ、透過・パーツ分け、リグへの反映は未実施です。元の原画と既存モデルは保全しています。

[制作時の指示](prompts.md) · [原画と参照先の対応表](artwork.json)

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

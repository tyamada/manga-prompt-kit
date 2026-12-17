# 瀬尾凪 v02-alpha05　目と髪のVRoid・VRM反映

[編集用VROID](nagi-vroid-v02-alpha05.vroid) · [調整済みVRM 1.0](nagi-vroid-v02-alpha05.vrm) · [検証動画](nagi-vroid-v02-alpha05-motion.mp4) · [Blenderシーン](nagi-vroid-v02-alpha05-motion.blend)

[目元の比較](nagi-vroid-v02-alpha05-eyes.png) · [髪の比較](nagi-vroid-v02-alpha05-hair.png) · [調整済みの測定値](nagi-vroid-v02-alpha05-clearance.csv) · [Studio直接出力](nagi-vroid-v02-alpha05-studio.vrm) · [直接出力の測定値](nagi-vroid-v02-alpha05-studio-clearance.csv)

**再生用は nagi-vroid-v02-alpha05.vrm。** VRoid Studioの直接出力には胸・腰への追従配分と追加の衝突判定が入っていない。VROIDから再出力した場合は下記の物理調整を再適用する。前版のフレーム別の髪補正を使わず、VRMのスキニングとSpring Boneを使って再生した。

## 編集用モデル

[v02-alpha02](nagi-vroid-v02-alpha02.md)を複製し、[v02-alpha04](nagi-vroid-v02-alpha04.md)を基準に制御点・材質・パラメーターを数値編集。VRoid Studio 2.17.0で開き、名前を付けて保存。保存されたモデルデータと編集結果の一致を確認し、同アプリからVRM 1.0を書き出した。

- 目の横幅0.510、縦幅−0.245、目尻の上げ0.57、目頭の下げ0.46。下まぶたを直線寄りにし、まつげ・アイラインの茶色を抑えた。目の比較は原画、前版、直接出力の正面・左右の振り向き・閉眼。前版よりわずかに丸みが残る。調整済みVRMも顔のデータは直接出力と共通。
- 横髪は胸元で外側の束を内側に寄せ、揺れの硬さ0.76、重力0.008、当たり半径の設定を21 mmに変更。後ろ髪は肩から腰へ徐々に後方に離し、硬さ0.62、半径15 mm。横髪2組と後ろ髪6組のボーン設定を更新。直接出力の検査で残った交差を次の段階で解消した。

## VRM側の調整

横髪は頭から胸へ滑らかに追従先を変え、下側では上胸96.5%、髪ボーン3.5%を基本にした。ブラウスとリボンの表面に合わせて奥行きを整えた。後ろ髪は下側で胸から腰へ追従先を変え、髪ボーンの影響を17%残した。横髪と後ろ髪の抵抗をそれぞれ0.62、0.52に設定。胸左右・リボン・背中・腰に球状の衝突判定を追加。再読込後はSpring Bone 26組、衝突判定33個、判定グループ14組。3部位とも髪のシェイプキーなしでアーマチュアが有効。

## Blender 5.3での再検証

両VRMをそれぞれVRM Add-onで新規読込。前版と同じ24 fps・8秒、顔の左右往復、視線、傾げ、呼吸、うなずき、上腕、表情、まばたき、母音を適用。72 Hzで1秒予備計算し、揺れをボーンに記録。末尾は前版と同じく開始姿勢に戻した。保存後にシーンを開き直し、前版と全192フレームを照合。表情値は一致し、頭・首・胸・背骨・両目・両上腕の回転クォータニオン成分差は最大0.000000060だった。

| 交差したフレーム数 | Studio直接出力 | 調整済みVRM |
| --- | ---: | ---: |
| 横髪 L／R × ブラウス | 165／177 | 0／0 |
| 横髪 L／R × リボン | 6／8 | 0／0 |
| 横髪 L／R × スカート | 0／0 | 0／0 |
| 後ろ髪 × ブラウス | 54 | 0 |
| 後ろ髪 × スカート・リボン | 0 | 0 |

左右のこめかみの短い髪も含む5部位と衣装3部位で、変形後の三角形の交差を検査。調整済みVRMは全15組で交差0。左右は本人基準。床上1.18〜1.32 mで10 mmごとに分けた14帯でブラウス最前面との前後差の中央値を測定。最大は左9.78 mm、右9.53 mm（前版9.98／10.12 mm）。動画の数値はF1の毛先0.5 mm以内の各10頂点を追跡した前後差の中央値。左4.95〜7.83 mm、右5.17〜7.65 mm。毛先1 mm以内の平均位置の左右移動幅は左19.1 mm、右18.3 mm。前版より横揺れは小さい。フレーム間の瞬間的な交差、歩行、他のVRM再生環境は未確認。

## 再出力と検証

同梱の直接出力から再実行し、調整済みVRMと全192フレームの検査CSVがそれぞれSHA-256で一致した。同じ構造で出力したVRM用。髪の本数・分割や衣装を変えた場合は頂点・ボーン構成と当たり位置の見直しが必要。以下はこのフォルダを作業場所とするPowerShellの例。別名で生成し、既存の配布ファイルを保持する。

~~~powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P nagi-vroid-v02-alpha05-physics.py -- nagi-vroid-v02-alpha05-studio.vrm recheck.vrm
& $blender -b --python-exit-code 1 -P nagi-vroid-v02-alpha05-motion.py -- "$PWD/recheck.vrm" "$PWD/recheck"
& $blender -b --factory-startup recheck/motion.blend --python-exit-code 1 -P nagi-vroid-v02-alpha05-check.py
~~~

## 出典・利用条件

素体・髪・衣装・専用テクスチャは[v02-alpha02](nagi-vroid-v02-alpha02.md)を継承。[顔向き原画](../../live2d/nagi/development/nagi-fullbody-new-art-v3-expression-art-v2/art/) © 2026 こまいろ日和／校内くらし試作部、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。比較図用に切り抜き・拡縮。モデルへの画像転用なし。両VRMの作者表記・利用設定は同じ。作者のみ、個人非営利、改変・再配布禁止、クレジット必須。開発検証用。

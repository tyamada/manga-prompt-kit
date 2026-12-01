# 折原すみれ Live2D v05 全身移植用素材とリグ検証

2026年12月1日。上半身の顔リグはv02口形調整版、通しモーションはv04紹介モーション試作、全身原画はv03全身試作を作業の基準とした。

## 全身移植用PSD

`sumire-full-body-integration.psd` は、v03の全身素材を11レイヤーに分けたCubism Editorへの取り込み用素材。左右の手・脚・靴はv03のレイヤーを引き継ぎ、1枚だったベースを頭部の位置合わせ用レイヤー、左右の袖、スカート、首・襟・胴に分離した。

| レイヤー | 移植時の用途 |
| --- | --- |
| `Head_reference` | 頭の大きさ、顎先、髪の裾と首の位置を合わせる参照。配置確認後に非表示にし、v02の顔リグを使用する |
| `Torso_collar_neck_visible` | 首と襟を顔から受け、ベスト裾をスカートに重ねる |
| `Sleeve_R_visible` / `Sleeve_L_visible` | 左右それぞれの袖。手首は既存の手レイヤーと合わせる |
| `Skirt_visible` | ベスト下からスカート裾まで。裾の奥には脚レイヤーを置く |
| `Hand_*` / `Leg_*` / `Shoe_*` | v03の分割と座標を維持 |

Python 3とFFmpegがある環境で `python live2d/sumire/v05-rig-preparation/build_full_body_psd.py` を実行すると、v03の入力ハッシュを照合して再生成できる。保存したPSDの11レイヤーを読み戻し、正面のRGBAがv03 PNGと画素単位で一致することを確認した。肩・首・スカート下など、可動時に見える隠れ部分の描き足しは今後の作業。

## リグ検証用モーション

`sumire-rig-acceptance.motion3.json` は31秒、30 fps、15チャンネルの確認用モーション。区間と確認時刻は `rig-acceptance-timing.tsv` に記載した。毎区間で既定値へ戻る。前半では各機能の独立性を確認し、後半では顔を左右に振った状態で開眼、半目、閉眼、再開眼と発話時の開閉を組み合わせる。音声付きの紹介用モーションはv04を使用する。

| 確認項目 | 使用するID | 確認する内容 |
| --- | --- | --- |
| 視線 | `ParamEyeBallX`、`ParamEyeBallY` | 顔が正面のまま虹彩が動き、両レンズ越しに見える |
| 眉上下 | `ParamBrowLY`、`ParamBrowRY` | 片方ずつ上下し、反対側の眉に影響しない。こよみ側の `ParamBrowLAdjustY` / `ParamBrowRAdjustY` に対応 |
| 笑い目 | `ParamEyeLSmile`、`ParamEyeRSmile` | 片方ずつ変化し、半目と組み合わせられる |
| 横髪 | `ParamHairSideL`、`ParamHairSideR` | こよみと同じIDを追加候補とし、指定した側の毛先だけを動かす |
| 斜めの発話・まばたき | `ParamAngleX/Y/Z`、`ParamEyeLOpen`、`ParamEyeROpen`、`ParamMouthOpenY`、`ParamMouthForm` | 角度X +13と−4で虹彩残り、まぶたと毛先の重なり、眼鏡の追従、口線の重複を確認 |

視線・眉・笑い目のIDはv04で定義済みだがArtMeshの変形は未設定。横髪の独立IDは新規候補。検証モーションはパラメータの独立性を確認するための入力であり、今回の保存物は全身分割PSDとモーション。Cubism Editor／Viewerへの操作接続が確立できず、CMO3への変形設定、全身統合、Runtime再出力、Viewerでの再生・目視確認が残っている。

『ためし部』・折原すみれ © こまいろ日和／瀬尾梓沙。出典および元のモデル・原画の利用条件は[折原すみれ Live2D v01 開発版](../README.md)に記載。

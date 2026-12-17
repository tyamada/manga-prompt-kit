# 瀬尾凪 v173 「左右の重心移動」の原画と確認動画

[単体確認動画](preview/shift-v173.mp4) ／ [原画一覧](preview/shift-art.jpg)

「お礼」の次に再生するモーション。画面ボタン4。v173のCubism Core通し描画からF287〜389を切り出した。30 fps、全103コマ。動画の先頭を0秒とし、3.400秒の終端コマも収録。原画は待機を含む10種類で、同時刻の別案を併記した。

| 動画（秒） | 動画F | 通し（秒） | 参照原画 |
|---:|---:|---:|---|
| 0.000 | 0 | 9.567 | [待機](../nagi-fullbody-new-art-v3/art/idle.png) |
| 0.500 | 15 | 10.067 | [重心移動01](../nagi-fullbody-new-art-v3/art/shift-01.png) |
| 0.567 | 17 | 10.133 | [時刻指定 v85](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/shift-057.png)、[姿勢指定 v112](../nagi-fullbody-new-art-v3-v112-key-art-v1/art/shift-f017.png) |
| 0.933 | 28 | 10.500 | [重心移動02](../nagi-fullbody-new-art-v3/art/shift-02.png) |
| 1.233 | 37 | 10.800 | [時刻指定 v85](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/shift-123.png)、[姿勢指定 v112](../nagi-fullbody-new-art-v3-v112-key-art-v1/art/shift-f037.png) |
| 1.767 | 53 | 11.333 | [重心移動03](../nagi-fullbody-new-art-v3/art/shift-03.png) |
| 2.267 | 68 | 11.833 | [重心移動04](../nagi-fullbody-new-art-v3/art/shift-04.png) |
| 2.467 | 74 | 12.033 | [時刻指定 v85](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/shift-247.png) |
| 3.400 | 102 | 12.967 | [待機](../nagi-fullbody-new-art-v3/art/idle.png) |

[基本原画の配置](../nagi-fullbody-new-art-v3-shift-rig-v1/source/prepare_shift.py)と[v173のモーション](runtime/motions/shift.motion3.json)を照合した。F0〜4は待機、F28〜38は重心移動02、F68〜77は重心移動04の姿勢を保持する。終盤はF92（3.067秒）から待機に戻り、F102まで続く。表の時刻指定・姿勢指定原画は比較用の参照。保持中も表情や口の開きが変わる。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。動画は無音。

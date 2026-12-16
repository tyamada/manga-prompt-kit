# 瀬尾凪 v177「口の開閉」確認動画と原画

[確認動画](preview/mouth-v177.mp4) ／ [原画一覧](preview/mouth-art.jpg) ／ [通しの設定](runtime/motions/ContinuityCheck.motion3.json) ／ [確認区間の設定元](../nagi-fullbody-new-art-v3-tracking-v114/source/package_v114.py)

「顔の左右往復」終了後、直前のまばたきから目を開いて待機に戻る。通しF504〜566（16.800〜18.867秒）を胸上に拡大した。30 fps、終端を含め63コマ。音声終了後に最大開口と待機復帰を確かめる区間で、専用ホットキーはない。

原画は表情の入力値で指定されている。開閉それぞれで目標値に最も近いコマを選び、同じ値を保つ間は範囲で示した。時刻は30 fpsで小数第3位に丸めた。

| 動画秒 | 動画F | 通し秒 | 口の入力値 | 原画 |
|---:|---:|---:|---:|---|
| 0.000 | 0 | 16.800 | 0.000 | [開口 0.00](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-000.png) |
| 0.300 | 9 | 17.100 | 0.193 | [開口 0.18](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-018.png) |
| 0.433 | 13 | 17.233 | 0.433 | [開口 0.42](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-042.png) |
| 0.567 | 17 | 17.367 | 0.695 | [開口 0.70](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-070.png) |
| 0.933〜1.200 | 28〜36 | 17.733〜18.000 | 1.000 | [開口 1.00](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-100.png)・[別案 v112](../nagi-fullbody-new-art-v3-v112-key-art-v1/art/mouth-100.png) |
| 1.433 | 43 | 18.233 | 0.662 | [開口 0.70](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-070.png) |
| 1.500 | 45 | 18.300 | 0.445 | [開口 0.42](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-042.png) |
| 1.600 | 48 | 18.400 | 0.155 | [開口 0.18](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-018.png) |
| 1.767〜2.067 | 53〜62 | 18.567〜18.867 | 0.000 | [開口 0.00](../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-000.png) |

## まばたき

動画0.300〜0.533秒（F9〜16）で両目の開きが変わる。0.367〜0.433秒（F11〜13、通し17.167〜17.233秒）は[両目閉じ](../nagi-fullbody-new-art-v3-expression-art-v2/art/blink-both.png)・[別案 v112](../nagi-fullbody-new-art-v3-v112-key-art-v1/art/blink-both.png)、0.500秒（F15、通し17.300秒）は[半目](../nagi-fullbody-new-art-v3-expression-art-v2/art/blink-half.png)。0.567秒で目を開き切る。目と口は別々の原画を参照する。

v177のCubism Core通し描画から切り出し、冒頭と終端の圧縮前描画が一致することを確認。モデルは変更していない。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。

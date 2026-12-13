# フェーズ2.5 「説明」のv46基準比較

[原画v3](../../nagi-fullbody-new-art-v3/)の「説明01〜04」と[v46](../../nagi-fullbody-new-art-v3-tracking-v46/)を、待機時に揃えた640×960の画角で比較した。Cubism Coreで60 fps相当の170点を描画した。

- [原画4枚と対応時刻の重ね合わせ](fixed.jpg) · [0.10秒刻みの右腕](right-arm-strip.jpg) · [通し描画](playback.mp4)
- [周辺時刻を含む照合の測定値](measurements.json) · [v47の修正と比較](../../nagi-fullbody-new-art-v3-tracking-v47/)

| 原画 | 対応時刻 | 右腕側の平均輪郭差 | 最大差 |
| --- | ---: | ---: | ---: |
| 説明01 | 0.467秒 | 0.97 px | 7.00 px |
| 説明02 | 0.833秒 | 1.19 px | 7.07 px |
| 説明03 | 1.200秒 | 1.60 px | 13.00 px |
| 説明04 | 2.100秒 | 1.11 px | 7.07 px |

右腕側の計測範囲には後ろ髪の外縁を含む。従来の対応時刻の前後を調べても4姿勢すべてで最も近い時刻は同じだった。各姿勢で平均差は2 pxの目安内、局所最大差は5 pxの目安を超えた。左右の靴底の計測点は全区間で一致し、最後の待機画像は開始時と画素単位で一致した。

## 再生成

Python 3・NumPy・OpenCV・Pillow、FFmpeg、Cubismの `app`、`RenderComparison.class` を用意し、フェーズ2.5のフォルダーで `python source/compare_explain.py <出力作業先> <描画クラスのフォルダー> <Cubismのapp> <比較資料の出力先> --version 46` を実行する。v47は末尾の版を47に変えて同じ出力作業先を使い、比較資料は別のフォルダーへ出力する。[描画クラスのビルド手順](../../nagi-fullbody-new-art-v3-tracking-v19/#再生成)

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../../LICENSE.md)

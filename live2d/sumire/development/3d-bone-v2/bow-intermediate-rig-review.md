# すみれ全身3Dボーン版 v2 おじぎの中間原画組み込み

比較元は `863570bc`。入り・起き上がりの[追加原画](art/bow-intermediates.md)から、それぞれ髪、顔、まぶた、眼鏡を一枚の頭部として切り出した。頭頂と顎で既存の頭部デフォーマに登録し、入りと戻りに各4枚の中間画を設定した。境界では頭髪の輪郭のみ補間し、目元・左右のリム・ブリッジは一組の線で描画する。

肩と袖、カーディガンの下端、スカート上下の曲線、裾と太腿、靴は既存の分割素材とデフォーマを使う。新しい原画の足や衣装を画面ごと差し替えず、既存の肩・腕・骨盤と裾の動きでつないだ。

| ID | 既定値 | 推奨入力と役割 |
| --- | ---: | --- |
| `ParamGestureBow` | 0 | 0〜1。既存の前傾量。 |
| `ParamBowRise` | 0 | 0で入り、1で起き上がり。検証モーションでは深い礼の保持中に1へ切り替え、頭部が待機用に戻った後に0へ戻す。 |
| `ParamWeightShift` | 0 | −1〜+1。既存の重心移動。 |

[同じ全身画角の修正前後動画](verification/bow-intermediate-rig-comparison.mp4) ／ [全身のコマ送り](verification/bow-intermediate-rig-steps.jpg) ／ [原画との比較](verification/bow-intermediate-rig-full.jpg) ／ [入りの拡大](verification/bow-intermediate-rig-entry.jpg) ／ [起き上がりの拡大](verification/bow-intermediate-rig-rise.jpg)

## 確認範囲

- Cubism Core、512×1024、24 fps・205コマ。入りの原画由来の頭部は9コマ、起き上がりは11コマで全不透明。24 fpsのサンプルでは頭部の重複が0コマ。240 Hzでは既存の頭部表示の境界に短い重複が7点残る。
- 7.125秒付近の目の再開は頭部原画の切り替えで、まぶたを独立して連続変形させる構成ではない。
- 既存のデフォーマ投影表と2本のモーション曲線は差分なし。肩と袖を全身と拡大で確認した。カーディガン下端、スカート、裾、太腿を含むY=325以下では全205コマで修正前後のRGB差0画素。6.167秒の最深部は全身のRGB差0画素。
- 靴のメッシュは240 Hz・2,041点で最大差0.000092 px未満。礼の終了姿勢と冒頭の待機姿勢は全身でRGB差0画素。
- Cubism Editor 5.3.05のライブラリで、34デフォーマ・41 ArtMeshのCMO3を保存して再読み込みし、SDK 5.0で書き出した。Editor画面、Viewer、VTube Studioでの再生は未確認。

[CMO3](source/sumire-3d-bone-v2.cmo3) ／ [分割PSD](source/sumire-3d-bone-v2.psd) ／ [ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [計測結果](verification/bow-intermediate-rig-results.json) ／ [再生成](source/review_bow_intermediates.py)

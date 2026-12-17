# 瀬尾凪 全身原画v3 表情・追従 v171

[通常速度の比較](preview/v170-v171-explain.mp4) · [手元の1/4速比較](preview/hand-slow.mp4) · [原画との比較](preview/hand-art.png) · [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v171-VTS.zip) · [ランタイム](runtime/nagi-fullbody-new-art-v3-tracking-v171.model3.json)

[前版の全コマ照合](../nagi-fullbody-new-art-v3-tracking-v170/preview/explain-audit/)と[原画時刻表](../nagi-fullbody-new-art-v3-explain-midpoints-v1/)を基に「説明」の右手（画面左）を調整した。両動画は左がv170、右がv171。静止画は左からv170、v171、参照原画。通常速度の動画は30 fpsで3.300秒、モーション開始は0.200秒。拡大動画のF番号は通常速度の動画の0始まりのコマ番号。VTube Studioのホットキーは2。

## 調整内容

- F24〜30（0.800〜1.000秒）で手と袖口を一緒に画面左下へ寄せた。指先の補助メッシュにも同じ補正を適用し、袖の奥の後ろ髪に向かって補正を弱めた。F23〜31では手の中心が上昇し続ける。F29には左右に離れた原画が2枚あり、F26からの手の向きと、F31へのつながりを見てv161を優先した。v85原画とは手首側の差が12.7から15.2 pxに広がった。
- F40〜45（1.333〜1.500秒）で手を差し出す位置を調整した。F42以降は同じ作画を保持するため、専用の `ParamNagiExplainSettle` を単体と通しに追加し、F46で0に戻した。F42の「説明03」とF43のv161原画は横方向に約18 px離れている。動画ではこの1コマの移動を約1.9 pxに抑え、F44〜45で手を差し出した静止位置へなじませた。
- [手元の計測表](preview/hand.csv)の時刻は通常速度の動画に対応する。原画のないコマは原画差を空欄にした。

| 動画時刻 | 参照原画 | 比較位置 | v170の差 | v171の差 |
|---|---|---|---:|---:|
| 0.867秒 | [v161](../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0667.png) | 手首側 | 8.3 px | 3.1 px |
| 0.967秒 | [v161](../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-0767.png) | 手首側 | 6.9 px | 4.3 px |
| 1.400秒 | [説明03](../nagi-fullbody-new-art-v3/art/explain-03.png) | 手の中心 | 7.8 px | 6.7 px |
| 1.400秒 | [v85](../nagi-fullbody-new-art-v3-tracking-v85/motion-art/art/explain-120.png) | 手の中心 | 7.0 px | 5.9 px |
| 1.433秒 | [v161](../nagi-fullbody-new-art-v3-tracking-v161/motion-art/explain-1233.png) | 手の中心 | 11.2 px | 10.4 px |

手の中心は各版の確認動画の全身欄（360×720 px）にある肌色領域の重心。手首側は、そのうち袖口方向（横座標 − 0.65 × 縦座標が大きい側）上位12%の重心で近似した。関節の実座標ではなく、圧縮や指の開きで変動する。原画の手指や袖の絵柄自体は変更していない。

## 検証と再生成

[検証記録](preview/verification.json)。Cubism Coreで単体85コマ、通し567コマを比較。変更は各13コマ。対象外のコマ、顔、足元、画面右の肩はv170と画素単位で一致し、単体の終了時は開始時と一致した。重複キーを整理する前後で単体・通しの全描画が一致した。モデル本体は104,226,048バイト。ZIPの37ファイルとランタイムの一致、両動画の全コマのデコードを確認した。Windows版VTube Studioでの実機再生は未確認。

1. v170の作業素材と通しRGB、Python、NumPy、Pillow、OpenCV、JDK 17以降、Cubism 5.3、FFmpegを用意する。
2. `python source/prepare.py <v170作業先> <v171作業先>` を実行し、[共通ビルド](../nagi-fullbody-new-art-v3-tracking-v114/source/build.ps1) に `-BuildDirectory <v171作業先> -Javac <javac.exe>` を渡す。編集用CMO3は作業先に保存される。
3. `python source/verify.py <v170作業先> <v171作業先> <Cubismのapp>` で検証・梱包、PowerShellで `./source/compare.ps1 <v170作業先> <v171作業先>` を実行し、`python source/measure.py` で比較画像と計測表を作成する。

瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ [CC BY 4.0](../../LICENSE.md)。生成AIを使用した原画を含む。動画は無音。

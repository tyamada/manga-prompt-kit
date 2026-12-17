# 瀬尾凪　全身原画v3 フェーズ2.5　開発版 v195

[顔の左右往復](preview/turn-v195.mp4) ／ [等速比較](preview/v194-v195-turn.mp4) ／ [原画・v194・v195を1/6倍速で比較](preview/art-versions.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v195-VTS.zip) ／ [全6モーション](preview/continuity-v195-ritsu.mp4)

[前髪4束の拡大動画](preview/fringe-review/fringe.mp4) ／ [毛先の高さ](preview/fringe-review/height.png) ／ [連続コマ](preview/fringe-review/adjacent.jpg) ／ [同時刻の比較表](preview/fringe-review/versions.csv) ／ [耳・頬・後ろ髪を含む4色分類](preview/hair-recheck/color-motion.mp4)

## 原画との再照合

[v194の確認結果](../nagi-fullbody-new-art-v3-tracking-v194/preview/fringe-review/README.md)をもとに、顔の左右往復だけを調整。画面の左右で記載。単体の0.000〜3.200秒、30fpsの97コマ・96区間を対象に、[指定原画](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)がないコマは前後の原画それぞれと比較。F17とF64の別原画を含めて[167組](preview/fringe-review/pairs.csv)。座標は顔を2倍にした比較画像のpx。毛先の誤差は先端付近3行を使い、終端の反復を除き、原画と両版の圧縮前画像で検出できた共通時刻で集計。眉と重なって毛束が分離できない箇所は欠測とした。

1. 短い前髪を左外、左内、右の3束に分け、原画の高さに合わせて先細りの毛先を追加。先端Yの平均絶対差は左外8.32→2.65（31時刻）、左内7.29→3.21（34時刻）、右9.18→3.67（33時刻）。[前後差](preview/fringe-review/timeline.csv)では2.833秒の右の毛先の上下移動が8→1px。
2. 長い前髪は折り返しを固定して中間角度の曲がりを修正。先端Xの平均絶対差は3.51→2.89（34時刻）。1.667、2.133、2.767秒では順に原画の左5.33、右6.33、右6.67px。先端Yの平均絶対差は1.68→1.77。高さ240の幅は中央値31pxで、原画25pxよりまだ広い。
3. 長短の束の間隔と右耳・頬にかかる髪の影を調整。[色分類が前のコマから変わった割合](preview/hair-recheck/steps.csv)は右耳・頬で動画平均8.99→8.84%、2.133秒17.70→16.66%、2.600秒20.06→13.00%、2.833秒23.07→18.25%。2.100秒は11.47→12.29%、2.667秒は13.42→15.83%と増えた。2.733秒は[圧縮前](preview/boundaries.csv)で25.65→24.39%、動画では25.19→26.97%で変化が残る。これは明度の分類境界をまたぐ画素の割合で、物理的な移動距離とは異なる。
4. 前髪の暗い筋と後ろ髪の細い光沢を追加。[同時刻34点の動画中央値](preview/hair-recheck/summary.csv)で前髪の最暗色の境界は12.00→14.32%（原画16.01%）。後ろ髪の光沢境界は左5.14→5.69%、右5.29→6.19%。原画の13.14%、12.66%より少ない。

## 保持条件と確認範囲

- Cubism Coreで単体と通しの該当97コマを確認。[頭頂Y](preview/fringe.csv)は全コマで差ゼロ。長い前髪の移動幅は両版とも横115、縦7px。通しのF63・81では眉からの追跡が隣の短い束で止まるため、単体のX付近でY265から[毛先を再追跡](preview/lower-tip.csv)し、全コマで確認した。
- [目の形状と不透明度](preview/guard.csv)と瞳の高さは一致。[鼻の線](preview/summary.json)は両方97/97で1本。顎先はF63〜68とF80〜84で差ゼロ。髪の重なりも含む虹彩色の重心は単体で最大0.262px、通しで0.182pxの差がある。
- [全567コマの照合](preview/verification.json)で圧縮前の差はF399〜493の95コマのみ。VTube Studio実機とカメラ入力は未確認。
- 再作成は[v194の手順](../nagi-fullbody-new-art-v3-tracking-v194/README.md)で作業先をv194、v195に更新。v194の原画比較資料を保持する。hair-audit/lower.py には旧・新の作業先、fringe-review の split.py、sensitivity.py、show.py には新作業先を指定し、height.py と compare.py は引数なしで実行する。


瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

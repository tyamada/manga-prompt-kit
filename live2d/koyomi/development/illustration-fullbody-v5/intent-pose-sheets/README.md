# こよみ　動作の意図から作った全身立ち絵

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v5/intent-pose-sheets) · [制作時の配置を復元する手順](../../../../koyomi-legacy.md#restore-koyomi-688)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

8モーションについて、始点・中間3点・終点の計40ポーズを、動作の意図から作画しました。生成に添付したのは[こよみの正面全身原画](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/full-body-hands/full-body-front-v1.png)だけです。v5の画像、関節座標、角度、画像から測った値は作画に使っていません。[画像生成に使用した指示全文](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/creation-prompts.json)

両足の接地と人物の大きさを保ち、全身が入る固定の正面画角を指定しました。右は本人から見た右です。各シートは左から始点・中間3点・終点です。

## 作画で指定した意図

| モーション | 始点 | 中間の意図 | 終点 |
| --- | --- | --- | --- |
| 手振り | 直立し、右手を体側で開き始める | 肩から上腕を少し外へ出す → ひじを曲げ、頬の横で開いた手を見せる → 手首を先にゆるめ、ひじを下げる | 指をゆるめ、両腕を体側に戻す |
| 指立て | 右腕を下げ、指を軽くそろえる | ひじを体側に残して人差し指を伸ばす → 頬の横で人差し指だけを立てる → 腕を下げながら人差し指を解く | 右手を自然に開いた待機姿勢 |
| ガッツポーズ | 腕を下げ、右指をゆるく曲げ始める | ひじを先に曲げてこぶしを作る → 肩と頬の間で小さく掲げる → 親指から力を抜きながら下ろす | 手をゆるめて待機姿勢へ戻る |
| 手のひらを返して説明 | 肩と腕を自然に下ろす | ひじを少し曲げ、手の側面を見せる → 腰から胸の下で上向きの手のひらを見せる → ひじを戻しながら手を側面へ返す | 右腕を体側に戻す |
| お礼のおじぎ | 両足を着き、両手をスカートの脇に置く | 股関節から浅く前傾 → 頭の幅を保って視線を下げ、手を太ももの前へ寄せる → 上体に続いて頭を戻す | 頭と手を元の直立姿勢に戻す |
| 待機中の重心移動 | 両足の間に重心を置く | 腰から画面左に重心を預ける → 中央を通る → 画面右へ預ける。支えと反対側のひざを少しゆるめる | 両足を動かさず、最初と同じ中央に戻る |
| 自己紹介 | 手を下ろし、話し始める | 挨拶の開いた手 → ひらめきの指立て → 肩の高さで小さなガッツポーズ | 両手を下ろし、軽い笑顔で終える |
| 説明・お礼・重心移動の通し | 左右の足を着き、両手をゆるめる | 手のひらを上に見せて説明 → 手を太ももの前へ寄せてお礼 → 起き上がって画面右へ軽く重心を移す | 中央へ戻り、両手を下ろす |

## v5との比較

完成した立ち絵を上段、v5の正面描画を下段に置き、ポーズの段階を見比べました。比較画像の秒数は、照合先のv5モーションで該当する場面を示す再生時刻です。立ち絵は見比べやすいように足元をそろえて表示しています。観察は見た目の比較です。

| モーション | 立ち絵と比較資料 | v5で見えた違い |
| --- | --- | --- |
| 手振り | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/wave.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/wave-comparison.jpg) | 立ち絵は手が胸の前を通って頬の横へ上がる。v5は上げ下げの両方でひじが外へ出て、掲げた手も顔から離れる。 |
| 指立て | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/point.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/point-comparison.jpg) | 立ち絵はひじを体側に残し、指先を頬の近くに置く。v5はひじと指先が外側へ出る。立ち絵の下ろし途中では指がゆるみ、v5はその時点で指立てを保つ。 |
| ガッツポーズ | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/fist.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/fist-comparison.jpg) | 立ち絵のこぶしは肩に近く、小さく握る。v5はひじを外へ出し、こぶしを顔の外側で高く掲げる。 |
| 手のひらを返して説明 | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/gesture-present.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/gesture-present-comparison.jpg) | 立ち絵はひじを少し体に寄せ、下胸から腰の高さで手のひらを上へ向ける。v5は腕を横へ長く差し出し、手のひらが正面寄りに見える。戻し途中も、立ち絵はv5より早くひじが体側へ戻る。 |
| お礼のおじぎ | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/gesture-thanks.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/gesture-thanks-comparison.jpg) | 立ち絵では視線が下がり、両手が太ももの前に集まる。v5は頭の大きさを保って下がるものの、顔は正面寄りで、両手はスカートの脇に残る。 |
| 待機中の重心移動 | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/idle-weight.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/idle-weight-comparison.jpg) | 立ち絵では腰の乗り方と肩・ひざに小さな左右差が出る。v5は上体が小さく横に移動し、両脚の形はほぼ同じに見える。 |
| 自己紹介 | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/introduction.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/introduction-comparison.jpg) | 挨拶・指立て・こぶしの順序は一致。v5は右腕の動く範囲が広く、立ち絵は顔の近くに収めている。 |
| 説明・お礼・重心移動の通し | [立ち絵](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/illustrations/gestures-showcase.png) · [比較](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/gestures-showcase-comparison.jpg) | 順序は一致。立ち絵は上向きの手のひらと太もも前の手で、説明とお礼の違いがはっきりする。v5は説明で腕を横へ伸ばし、お礼では手が体側に残る。 |

[比較一覧 1](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/comparison-review-1.jpg) · [比較一覧 2](https://github.com/tyamada/koyomi-live2d/blob/08ce42fbf63c363aab1ab7360b94e6803e68e904/development/illustration-fullbody-v5/intent-pose-sheets/comparisons/comparison-review-2.jpg)

比較したモデルは全身原画版v5（`be36b42`）です。立ち絵の作成には画像生成ツールを使用し、比較の下段はCubism Coreで表示しました。

小坂こよみ／こまいろ日和・校内くらし試作部。権利を有する範囲で[CC BY 4.0](../../../../koyomi-legacy.md#license)を適用します。

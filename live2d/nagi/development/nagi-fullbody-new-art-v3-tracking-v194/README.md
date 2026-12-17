# 瀬尾凪　全身原画v3 フェーズ2.5　開発版 v194

[顔の左右往復](preview/turn-v194.mp4) ／ [v193と等速比較](preview/v193-v194-turn.mp4) ／ [原画・v193・v194を1/6倍速で比較](preview/art-versions.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v194-VTS.zip) ／ [全6モーション](preview/continuity-v194-ritsu.mp4)

[測定グラフ](preview/trend.png) ／ [原画との抜粋](preview/changes.jpg) ／ [後ろ髪と左耳の連続コマ](preview/sequence-1.jpg) ／ [右耳・光沢・前髪の連続コマ](preview/sequence-2.jpg)

[輪郭のコマ送り](preview/hair-audit/index.html) ／ [明度の境界](preview/hair-lines/index.html) ／ [原画と4色分類の前後5コマ](preview/hair-recheck/color-motion.mp4) ／ [97コマの一覧](preview/hair-recheck/frames.csv)

## 調整した内容

[v193の再照合](../nagi-fullbody-new-art-v3-tracking-v193/preview/hair-recheck/README.md)と[原画の時刻表](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)を参照。時刻は単体動画の30fps、左右は画面基準。モーション入力を変えずモデルの髪を調整した。

- 正面付近で膨らむ後ろ髪は、角度ごとの外縁と肩への接続を調整。同じ絵を通る往路と復路の違いに合わせ、絵が表示される角度の両端で変形量を変えた。
- 左右の耳から頬に続く毛束は、近い角度の髪色を位置合わせして影をつないだ。右耳が隠れるところは別に範囲を取り、肌と背景を除いた。
- 待機に戻る直前に前髪の中央と先端を動かし、F96に集中していた移動を分散。開始と終端に近い角度では、待機時の分け目と前髪の細い線を強めた。
- 前髪の暗い筋には待機時の線の濃淡を利用。後ろ髪の光沢は原画に見える平行な細線を参考に、外縁に沿う細い筋を加えた。

## 原画・v193との再比較

|比較した位置・時刻|v193|v194|
|---|---:|---:|
|圧縮前の後ろ髪の幅 F43→44（1.433→1.467秒）|281→291px|281→281px|
|同 F50→51（1.667→1.700秒）|287→277px|279→277px|
|同 F41〜53の最大隣接差|10px|4px|
|動画の左耳・頬の色変化率 0.500 / 1.100秒|19.9 / 18.9%|18.8 / 18.1%|
|動画の右耳・頬の色変化率 2.100 / 2.133 / 2.733秒|19.9 / 19.4 / 30.7%|11.5 / 17.7 / 25.2%|
|圧縮前の前髪先端X F94→95→96|323→323→316px|323→319→316px|
|圧縮前の前髪の最暗境界の面積率の変化 F0→1 / F95→96|−6.98 / +8.53ポイント|−3.20 / +4.85ポイント|

- F44の後ろ髪の幅は原画272pxに対して9px広く、F50では原画269.5pxに対して9.5px広い。後ろ髪上部の左右外縁の原画平均絶対差は左3.38→3.06px、右6.15→5.71px。
- 右耳と頬の最大の変化は2.733秒に残る。動画での全区間平均は9.06→8.99%、圧縮前は9.26→9.28%。一部の変化は前後に分散し、動画で2.600秒は8.7→20.1%、2.833秒は10.8→23.1%と増えた。動き補正後の平均明度差は2.27→2.18。
- 最暗色との境界の面積率中央値は前髪9.0→12.0%（原画16.0%）、分け目9.3→9.5%（原画14.5%）。後ろ髪の光沢境界は左4.0→5.1%（原画13.1%）、右4.4→5.3%（原画12.7%）。まだ原画の細線の一部がまとまって見える。F53での前髪の明度残差は3.18→3.53とやや増えた。

[部位ごとの変化](preview/boundaries.csv) ／ [幅と先端の167組](preview/hair-recheck/width.csv) ／ [各部位の色境界](preview/hair-recheck/summary.csv) ／ [原画167組×14部位](preview/hair-recheck/pairs.csv) ／ [全コマの前後差](preview/hair-recheck/steps.csv) ／ [外形と移動幅](preview/hair-lines/movement.csv)

原画の指定時刻は同時刻、それ以外は前後の両方と比較。F17・64の別絵も含め計167組。比較動画では最寄りの原画を表示する。色はv193と同じ代表4色。髪の外縁を除いた領域で、動きを補正しても色区分の変わった画素の割合と、各色の境をまたぐ帯の面積率を測った。色分類は耳や背景との境、解像度、圧縮に影響される。原画中央値には終端の重複を除く34時刻の先頭原画を使用。座標は640×768の比較画面。後ろ髪の幅はY340〜361の22行で測った左右の外縁間の幅の中央値。

## 保持条件

Cubism Coreで単体と通し該当区間を各97コマ確認。圧縮前の頭頂Yは全コマで一致。前髪先の移動幅は左右115px、上下7pxで不変。圧縮した動画の色から検出した幅は左右113.5→114.5px、上下8→10px。F54→55の動画の検出端は12px変わるが、圧縮前の先端は両版とも322.5→323.5px。目10パーツの頂点・不透明度と虹彩の高さが一致。鼻は全97コマで一本。顎先のF63〜68とF80〜84の差は0px。

通し567コマのうちF399〜493の95コマのみ圧縮前の画素が変化。単体の開始と終了が一致。モーションファイル、モデル参照、ZIPの内容、音声同期を確認。VTube Studio実機、実カメラ、任意表情との併用は未検証。

[圧縮前の頭頂と前髪](preview/fringe.csv) ／ [目10パーツと頭頂](preview/guard.csv) ／ [虹彩の高さ](preview/iris.csv) ／ [鼻と顎先](preview/summary.json) ／ [変更範囲](preview/verification.json) ／ [通し動画と音声](preview/continuity-check.json)

## 再生成

[v193の手順](../nagi-fullbody-new-art-v3-tracking-v193/README.md)で作業先をv193、v194に読み替える。顔の測定窓はv192、顔向き入力はv191から継承。通しの音声にはv193を使用。追加で preview/hair-recheck の measure.py、width.py にv194作業先を指定し、show.py、source/boundaries.py、source/trend.py を引数なしで実行。v193の hair-recheck の比較表を保持する。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

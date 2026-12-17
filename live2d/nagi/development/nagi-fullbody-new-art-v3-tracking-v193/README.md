# 瀬尾凪　全身原画v3 フェーズ2.5　開発版 v193

[顔の左右往復](preview/turn-v193.mp4) ／ [原画・v192・v193を1/6倍速で再生](preview/art-versions.mp4) ／ [両版を等速で比較](preview/v192-v193-turn.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v193-VTS.zip) ／ [全6モーション](preview/continuity-v193-ritsu.mp4)

[原画との輪郭比較](preview/hair-audit/index.html) ／ [色境界のコマ送り](preview/hair-lines/index.html) ／ [色境界のスロー再生](preview/hair-lines/review.mp4) ／ [両版と原画の抜粋](preview/changes.jpg) ／ [前半の連続コマ](preview/sequence-1.jpg) ／ [後半の連続コマ](preview/sequence-2.jpg)

## 「顔の左右往復」の調整

[v192の検証](../nagi-fullbody-new-art-v3-tracking-v192/preview/hair-lines/README.md)と[原画時刻表](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)を使用。左右は画面基準。30fpsの単体動画でF0〜96。原画のあるコマは同時刻、それ以外は前後を参照。F17と64の別原画も含む167組を照合した。スロー動画では最寄りの原画を静止表示し、HTMLでは参照先を選べる。

- 胸元の左右の長い髪と服の切り替えにF1・95のキーを追加。元の移動曲線に沿って両層を1コマで切り替え、途中で服が透ける状態を避けた。30fps以外でキー間を描画すると半透明になる時間は残る。
- 耳前の短い毛束を少し細く短くして、現れるときと消えるときの太さと不透明度を緩やかに変化させた。耳の肌を除き、近い角度の毛束の色を位置合わせして反映した。
- 頭部の光沢は左右往復で同じ角度の素材を共有。原画と両方向の面積差を参考に、画面左の帯の明るさを角度別に調整した。正面に近いほど補正を弱めた。
- 正面を通過するときの後ろ髪の変形を調整。前髪の陰影は隣の角度とつなぎ、内側の細線を強めた。前髪先端を動かすキーと頭頂は維持した。

## 再比較

|時刻と部位|v192|v193|
|---|---:|---:|
|0.033〜0.067秒、3.133〜3.167秒を含む左右の長い髪の最大残差|34.12 / 34.44|1.63 / 1.86|
|0.500、1.100、2.733秒に入るときの右耳と頬の残差|6.73 / 6.69 / 7.42|3.63 / 3.87 / 6.96|
|2.067→2.100秒の左光沢面積増加|501px²|170px²|
|2.700→2.733→2.767秒の左光沢面積|2880→2430→2006px²|2545→2334→2179px²|
|1.533→1.567秒の後ろ髪上部の移動（左 / 右）|−8 / +8px|0 / −1px|
|1.733→1.767秒の前髪の残差|3.31|3.18|
|左右の頬下の毛先Xの原画平均絶対差|8.18 / 8.79px|8.00 / 7.50px|
|前髪の影境界の原画平均絶対差|7.06ポイント|6.66ポイント|

2.100秒の左光沢は原画間の推定2393px²に対し2416px²、2.767秒は原画2156px²に対し2179px²。2.733秒は右耳付近の細線の変化がなお大きい。前髪の影境界は原画中央値15.13%に対して7.49%。1.833秒までの各コマをみると1.800秒と1.833秒の前髪残差は1.05→1.20、0.73→0.95と少し増えた。光沢の細い境界がまとまり、境界の面積率の原画平均絶対差は左3.52→3.95、右2.23→2.56ポイント。後ろ髪上部の原画平均絶対差も左3.35→3.38、右6.03→6.15pxとわずかに増えた。

[修正前後の集計](preview/delta.csv) ／ [全コマの位置](preview/hair-audit/frames.csv) ／ [移動幅](preview/hair-lines/movement.csv) ／ [光沢](preview/hair-lines/highlights.csv) ／ [半透明と明度](preview/hair-lines/fade.csv) ／ [部位別の原画比較](preview/hair-lines/pairs.csv) ／ [前後コマ](preview/hair-lines/parts.csv)

比較座標は640×768。原画との平均絶対差は重複する終端を除く34時刻の先頭原画で算出。上半身だけの原画では範囲外の測点を除いた。境界線は髪の推定範囲を明度56未満・56〜90・91以上に分けて検出。残差は隣のコマとの動きを補正した後の平均絶対明度差（0〜255）。明るさによる分類は圧縮や色の濃さに影響される。毛先の検出点は隣の束に移る場合がある。

## 保持条件と検証範囲

Cubism Coreで単体と通し該当区間を各97コマ確認。圧縮前の頭頂と前髪先の測点は各コマでv192に一致し、頭頂Yの幅4px、前髪先X・Yの幅115・7px。圧縮後の色による検出では前髪先の幅が114.5・10pxから113.5・8pxに変化する。目10パーツの頂点と不透明度、虹彩の高さの差は0。鼻は97コマとも一本。顎先はF63〜68とF80〜84の差が0px。

通し567コマのうちF399〜493の95コマのみ圧縮前の画素が変化。単体の開始と終了が一致。既存モーションファイル、モデル参照、ZIP内全ファイル、音声同期を確認。VTube Studio実機、実カメラ、任意表情の併用は未検証。

[圧縮前の頭頂・前髪](preview/fringe.csv) ／ [目の形状と頭頂](preview/guard.csv) ／ [虹彩](preview/iris.csv) ／ [鼻・顎](preview/summary.json) ／ [単体と通しの変更範囲](preview/verification.json) ／ [音声確認](preview/continuity-check.json)

## 再生成

v192とv193の作業フォルダーを順に source/prepare.py に指定。v114の source/build.ps1 でCubism 5.3用に書き出す。sourceのJavaと preview/hair-lines/HairOpacity.java をCubism Coreのライブラリを指定してJava 17でv193作業先へコンパイル。先の2引数にCubismアプリフォルダーを追加し source/verify.py と guard.py を実行。check.py は作業先を逆順、compare.ps1 は元の順で実行。continuity.py には通しRGBとv192通し動画を指定。

preview/hair-audit の hair.py、versions.py、sequence.py は引数なし、protect.py は両作業先を順に指定。v191の顔向き入力とv192の測定表を使用。HairOpacity にmoc3と各サンプルCSVを渡して preview/hair-lines の各不透明度CSVへ出力。inside.py にv193作業先を指定し、movement.py、review.py、source/delta.py を引数なしで実行。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

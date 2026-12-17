# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v192

[顔の左右往復](preview/turn-v192.mp4) ／ [v191とv192を同時再生](preview/v191-v192-turn.mp4) ／ [原画と両版を同時刻で表示](preview/hair-audit/art-versions.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v192-VTS.zip)

[全97コマ・髪の輪郭を重ねる](preview/hair-audit/index.html) ／ [6倍スロー](preview/hair-audit/review.mp4) ／ [顔の原画比較](preview/turn-audit/index.html) ／ [全6モーション](preview/continuity-v192-ritsu.mp4)

## 顔の左右往復で調整した髪

[v191の原画照合](../nagi-fullbody-new-art-v3-tracking-v191/preview/hair-audit/README.md)をもとに髪の変形を調整した。v191のモーション入力と目・鼻・顎の設定は保持した。

- [後ろ髪と肩](preview/hair-audit/seams.jpg)は、顔向きごとに耳の下から肩へ続く外縁を調整。右側がくぼむ角度では肩寄りの変形量を増やした。
- [左右の長い横髪](preview/hair-audit/versions.jpg)は顔の回転に連動して襟元が大きく振れる補正を外し、襟・胸・毛先手前の位置を原画から別々に求めて、前後のキー間で滑らかにつないだ。
- [頬と耳まわり](preview/hair-audit/tips.jpg)は短い毛束を左右に追加。画面右はF11〜36、画面左はF62〜82にキーを設定し、両端の不透明度を0にした。
- [前髪とこめかみ](preview/hair-audit/head.jpg)は前髪中央と先端の位置を参考に、頭頂を固定して中間から下を変形。往路と復路で同一の顔向きに対応する形状を共用する。

## 原画との比較

[部位別の集計](preview/hair-audit/compare.csv) ／ [97コマの軌跡](preview/hair-audit/frames.csv) ／ [全167組の個別差](preview/hair-audit/pairs.csv) ／ [腰付近の全身原画比較](preview/hair-audit/lower.jpg)

単体30 fps、0.000〜3.200秒。35時刻は同時刻、残り62コマは前後の原画と照合。F17・64は胸上と全身を併記。比較ページは左右キーでコマ送り、部位と原画を選択できる。スローは最寄りの原画を1枚表示する。平均は待機が重複するF96を除く34時刻で、別案は胸上を選び欠測を除外。画面右・下が正、単位は640×768換算のpx。原画と同じ位置で再計測した。髪色の境界は瞳や服の一部も拾い、細い毛先が欠ける場合がある。腰まで届く原画がない時刻では腰の毛先を採点していない。

| 原画との平均絶対差 | v191 | v192 |
|---|---:|---:|
| 前髪中央X | 5.13 | 3.19 |
| 前髪先端X | 5.60 | 3.34 |
| 前髪先端Y | 2.21 | 1.74 |
| 頬下の内縁X 左・右 | 10.53・10.15 | 8.18・8.79 |
| 襟の横髪中央X 左・右 | 15.91・15.44 | 1.01・1.40 |
| 後ろ髪の外縁X（Y351）左・右 | 8.24・11.24 | 3.35・6.03 |

[全区間のグラフ](preview/hair-audit/trend.png)。肩の上で縦に10 px離れた外縁同士の最大水平距離を段差とした。12 px以上のコマは左15→0、右26→0。v192の最大は左9・右8 px。F67右は18→5、F72右は16→5。Y351でF81→82（2.700→2.733秒）右は+11→0、F84→85（2.800→2.833秒）左は−10→−5。区間全体の1コマ最大変化は両側とも8 px。

襟元の横髪の振れ幅は左61→7、右59→10。原画は左11.5・右9.5。左側では原画より動きが小さい。F26右・F75左の原画との差は−39.5→+0.5、+43→0。毛先付近の平均輪郭距離も左3.15→0.57、右3.26→0.83に縮小。

F67・72・75の頬下左は原画より左へ27・23・26から7・3・6 pxに改善。F23（0.767秒）の頬下右はまだ16 px外側で、細い先端を測定行で拾いきれない箇所もある。F17・32の追加毛束は拡大時に縁がやや硬い。中央前髪はF50で原画より左へ9、F64で右へ12、F83で右へ10 px。F64の右後ろ髪は切れ込みが減った一方、Y351の外縁が原画より17 px外側に残る。

## 維持の検証

[目と頭頂](preview/guard.csv) ／ [虹彩中心の高さ](preview/iris.csv) ／ [鼻と顎先](preview/summary.json) ／ [描画差の範囲](preview/verification.json) ／ [音声同期](preview/continuity-check.json)

Cubism Coreで単体97コマと通しF398〜494を照合。左右の白目、虹彩、上まぶた、下まぶた、まつ毛の枝の10パーツで全頂点座標と不透明度がv191と一致。頭頂を含む元画像のY0〜57も画素一致。鼻は両映像とも全97コマで暗線が1成分。F63〜68・80〜84では顎先のXとYが一致した。目の周囲は前髪の重なりが変わる。画像照合による虹彩の見かけの重心とパーツの高さは区別した。

通し567コマのうちF398〜497以外は画素一致。ZIP内の全ファイルとモデル参照、動画フレーム数と音声同期を確認。VTube Studio実機、任意の表情との併用、カメラ入力は未検証。原画照合はこのモーションに限定した。

## 再生成

[v191の再生成手順](../nagi-fullbody-new-art-v3-tracking-v191/README.md)の作業先をv191とv192に読み替える。v191の髪の測定表を保持し、sourceのJavaファイルをコンパイル。source/verify.pyと同じ3引数でguard.pyを実行。通しの音声はv191動画を使用。preview/hair-auditでhair.py、compare.py、plot.py、versions.pyを引数なしで、review.pyをv192作業先指定で実行。顔の比較はface-audit/audit.pyの後にturn-audit/audit.pyを実行。[原画時刻表](../nagi-fullbody-new-art-v3-turn-midpoints-v1/README.md)。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

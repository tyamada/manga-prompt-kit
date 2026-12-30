# 瀬尾凪 全身原画v3 表情・追従試作v16

[試作v15](../nagi-fullbody-new-art-v3-tracking-v15/)を基に、＋11.43°・＋11.89°付近で直線に見えていた頬と、複数の向きで分離して見えていた首から襟のつながりを調整しました。

- [5方向と指摘角度の拡大比較](preview/v15-v16-cheek-neck-comparison.jpg)
- [6表情の左右往復比較](preview/v15-v16-six-expression-turns.mp4) · [検証記録](preview/v16-verification.json)
- [SDK 5.0ランタイム入口](runtime/nagi-fullbody-new-art-v3-tracking-v16.model3.json)

## こよみ・くるみの対処

- **こよみv33**では正面から右斜めまで、同じ原画を連続変形させ、首・肌の隠れる部分を描き足しました。正面合成は元の版と画素単位で一致しています。[v33の比較と編集データ](https://github.com/tyamada/koyomi-live2d/blob/main/development/v33-smooth-turn/README.md)
- **こよみv50**ではさらに深い中間向きの頭部下塗りに反転マスクを追加し、下端を徐々に透過させて衣装側の首になじませました。首を横切る線は弱まりましたが、襟端の短い線や頭部の二重輪郭は開発中です。[v50とマスク素材](https://github.com/tyamada/koyomi-live2d/blob/main/development/v50-collar-clip-study/README.md)
- **くるみの全身原画版v15・v17**では襟を基準に正面・±8°・±15°の5姿勢を照合し、首の顎側を頭に追従させ、襟に向かって追加移動をゼロにしました。襟と肩は胴体側に置き、v17は同じ頭部アートメッシュを連続変形させています。[v15の首と襟](https://github.com/tyamada/kurumi-live2d/blob/main/development/illustration-fullbody-v15/README.md) · [v17の5方向](https://github.com/tyamada/kurumi-live2d/blob/main/development/illustration-fullbody-v17/README.md)
- **くるみの全身原画版v6**では角度ごとに顔から襟・リボンまでを一続きで切り出し、旧首と胴の下地を隠しました。原画切り替えを使う場合の別方式で、胴体を大きく傾けると布のしわが残る場合があります。[v6の比較](https://github.com/tyamada/kurumi-live2d/blob/main/development/illustration-fullbody-v6/README.md)

## 凪への反映と確認

顎下に残っていた動く首の描線・影を整理し、顎の動きに応じて形と影が変わる肌を一続きに描きます。下端は共通の襟のV字に合わせ、顔の上下・傾きの変形も襟に近づくほど抑えています。頬は外側の短い区間を丸くし、顎先や目の位置付近で補正を弱めました。

Cubism Coreで正面と左右2段階の5方向、それぞれに上下・傾きを重ねた15条件、指摘の角度前後を確認しました。比較動画は同じ画角で、6表情、まばたき、視線、開口を重ねています。各表情で左右からの正面復帰が開始時と一致しました。頬の外側で輪郭の両端を結んだ直線からの最大の張り出しは、＋11.43°で1.2→3.8 px、＋11.89°で0.4→3.8 pxでした。襟の下部はv15・v16とも全15条件で各版の正面と一致します。肌の縁の測定には陰影と髪の被りの影響が含まれます。Mac版VTube Studioの実機表示は未確認です。

## 5方向の原画と首・襟の再比較

[5方向の重ね合わせ](preview/v16-neck-collar-five-art-overlays.png) · [途中角度一覧](preview/v16-neck-collar-intermediate.jpg) · [残る跡の拡大](preview/v16-neck-collar-residual-details.png) · [測定データ](preview/v16-neck-collar-art-measurements.json)

通常顔のCubism Core出力で、顔の角度Xだけを変えました。5方向の基準はv12で襟とリボンを基準に登録した原画です。幅は同じ640×960 pxの画面で見える肌の左右端の差、襟の内側のVの先端は首の肌色が見える最下端です。

| 顔の角度X | 首幅 y=200 原画 → v16 | 首の中心 v16と原画の差 | 襟のVの先端 原画 → v16 |
| --- | ---: | ---: | ---: |
| −16° | 36 → 30 px | 左へ2 px | y=231 → 223 |
| −8° | 32 → 30 px | 左へ1 px | y=228 → 223 |
| 0° | 31 → 30 px | 左へ0.5 px | y=226 → 223 |
| ＋8° | 32 → 30 px | 0 px | y=227 → 223 |
| ＋16° | 38 → 30 px | 右へ2 px | y=230 → 223 |

襟元に近いy=208では、左右端の原画の幅は−16°で30 px、＋16°で31 pxに対し、v16は両方20 pxです。固定したV字の開きが左右端の原画より狭く、先端も正面を含めて3〜8 px高い位置にあります。肌色で抽出した目安なので、襟の縫い目そのものの座標とは数画素ずれる場合があります。

−16°から＋16°までの0.5°刻みと指定付近6角度の計71姿勢で、襟の内側を横切る明瞭な二重線や、首の中央から襟への抜けは見当たりませんでした。首中央のx=315〜329、y=198〜204は全姿勢で肌色が連続します。首と髪の境目や襟の上には細い跡が残ります。−14°では画面右の襟上、−11.43°では画面左の首脇、＋9.75°・＋11.43°・＋14°では画面左の首脇、＋11.89°では画面右の襟上で確認しました。

`python source/compare_neck_collar_art.py <v16作業先> <Cubismのapp>` で再生成できます。

## 再生成

1. [v15](../nagi-fullbody-new-art-v3-tracking-v15/#再生成)と[v12](../nagi-fullbody-new-art-v3-tracking-v12/#再生成)の作業フォルダーを用意します。
2. `python source/prepare_v16.py <v15作業先> <v12作業先>/Body0000.png <v16作業先>` で原画補正とCubism編集モデルの作業入力を作成します。
3. [v14のビルド](../nagi-fullbody-new-art-v3-tracking-v14/#再生成)と同じスクリプトで、v16作業フォルダーを指定しCMO3とSDK 5.0ランタイムを書き出します。
4. `python source/verify_v16.py <v16作業先> <Cubismのapp>` で比較と検証、VTube Studio確認用ZIPを保存します。CMO3とZIPはv16作業フォルダーにあります。

瀬尾凪 / こまいろ日和 / [CC BY 4.0](../../LICENSE.md)

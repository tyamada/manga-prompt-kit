# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v190

[顔の左右往復](preview/turn-v190.mp4) ／ [v189とv190の同時再生](preview/v189-v190-turn.mp4) ／ [原画と両版の目を拡大](preview/turn-audit/eye-comparison.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v190-VTS.zip)

[全6モーション](preview/continuity-v190-ritsu.mp4) ／ [全97コマの原画照合](preview/turn-audit/index.html) ／ [同時刻37組の顔比較](preview/turn-audit/art.mp4) ／ [まばたき](preview/turn-audit/blink.jpg)

## 目の調整

[v189の検討](../nagi-fullbody-new-art-v3-tracking-v189/preview/eye-study/README.md)に沿って、左右それぞれの白目、上まぶたとまつ毛、下まぶたの頂点を顔向き入力 −15、−12、−8、−4、0、4、8、12、15 で設定。数値は ParamAngleX のキーで、実際の顔の回転角度とは異なる。各位置に開閉6段階を設定してCubismで補間する。虹彩は従来の白目マスクを使う。閉じると開眼向けの補正を弱める。v189のモーションファイルはすべて維持した。

## 原画との比較

[代表9時刻](preview/turn-audit/angles.jpg) ／ [全34時刻](preview/turn-audit/all-eyes.jpg) ／ [計測点](preview/turn-audit/points.png) ／ [単体の測定値](preview/turn-audit/eyes.csv) ／ [通しの開眼時](preview/turn-audit/open-continuity.csv)

単体は開眼したままの97コマ。始終の重複を除く34時刻を使用。通しはF398〜494の97コマ。原画指定35時刻と、その間の62コマを前後の原画と照合。[全167組](preview/turn-audit/frames.csv)にはF17・64の胸上と全身両方を含む。寸法比較には胸上を選び、通しのF44・47・50・94は開閉が異なるため除いた。全編30 fps。左右は画面基準。

640×768の比較画面での左右平均絶対差（px）。幅は見える上まぶたの暗線、縦は中央付近の開き。弓高は左右の約1/4地点を結んだ線と中央の差。前髪の重なり、まつ毛の太さ、画素の丸めを含む概算。調整に使った原画で再測定した値。

| 映像 | 幅 v189→v190 | 縦の開き | 上弓高 | 下弓高 |
|---|---:|---:|---:|---:|
| 単体34時刻 | 4.31→2.01 | 3.79→0.85 | 0.74→0.47 | 0.65→0.52 |
| 通し開眼30時刻 | 4.07→2.27 | 3.55→0.81 | 0.62→0.53 | 0.63→0.46 |

単体F12（0.400秒）の幅は左50→43、右57→52で原画42・51に近づいた。F23（0.767秒）の左の縦開きは21.5→15.5で原画14より1.5大きい。F72（2.400秒）は左右の縦開きが原画16・16.5と一致した。F70・72の左は前髪と目頭が接し、見える線の幅は原画61に対し69・67と広め。F75の左の縦開きは原画19に対して16.5。顔向きだけで隣接原画の異なる開きすべてを再現していない。

[単体の形状幅 v189](preview/span-189.csv) ／ [v190](preview/span-190.csv)。単体での上まぶたメッシュの1コマ最大幅変化は左右の大きい方で2.46→3.26 px。横向きでの伸縮を強めたため変化量は増えた。メッシュの全幅は髪で隠れる部分も含み、画像での可視幅とは異なる。

## 維持の確認

単体・通しの両方で[虹彩中心のY座標](preview/iris.csv)はv189と全97コマ一致。鼻は全97コマで暗線が1成分。鼻から顎までの行（元の640×960画像のY151〜214）は画素一致。特にF63〜68、80〜84の顎先X・Yは変化なし。[位置検査](preview/summary.json)の画像推定値はまぶたと髪に影響されるため、高さの判定にはCubism Coreの虹彩頂点を使用。通し567コマのうちF398〜497以外は全画素一致。ZIPの全ファイルとモデル参照、[再生範囲](preview/verification.json)、[音声同期](preview/continuity-check.json)を確認。VTube Studio実機や表情との併用は未確認。

## 再生成

v189とv190の編集作業先をこの順に source/prepare.py に渡し、v114のbuild.ps1で書き出す。source内のJavaファイルをCubism CoreのJavaライブラリを指定してJava 17でv190作業先へコンパイル。上記2引数にCubismアプリフォルダーを追加し source/verify.py を実行。EyeSpan は各版のmoc3、compare/turn各版番号-samples.csv を指定。比較用にv186のalpha45/followとv183のデータを保持。source/compare.ps1 と preview/face-audit/audit.py は先の2引数、source/check.py と preview/turn-audit/measure.py は逆順。source/continuity.py に通しRGBと音声を引き継ぐv189通し動画を渡し、preview/turn-audit/audit.py にv189の作業先を指定。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

# 瀬尾凪　3Dボーンv2

YouTube（各36.6秒、VOICEVOX：波音リツ） · [全身モーション紹介](https://www.youtube.com/watch?v=VTFXIWti9cU) · [3Dボーン・パーツ分割・完成表示の比較](https://www.youtube.com/watch?v=XgNwtm3Doa4)

[音声付き全身紹介・構造比較（横長2本）](introduction/README.md)

[全6モーション](preview/psd.mp4) ／ [原画との比較動画](preview/frame-audit/arms/arms.mp4) ／ [計測と残差](preview/frame-audit/arms/README.md)

[VTube Studio用ZIP](nagi-3d-bone-v2-VTS.zip) ／ [Cubism編集用CMO3](nagi-3d-bone-v2.cmo3) ／ [分割PSD](nagi-3d-bone-v2.psd)

[3Dボーンv1](../3d-bone-v1/README.md)を保全した別IDの開発版。全身原画v3、動作原画と[共通骨格](../psd-arm-fold/preview/frame-audit/arms/ray-fit/README.md)を使用。v1と分割PSDはバイト単位で一致。待機姿はCubism Coreの640×1024 RGBで全画素一致。おじぎと腰のカーブ、各指の曲げと開きの入力は維持した。

## 変換

元の関節中心と待機原画上の回転中心の距離の差、投影短縮の限界、補間で残る長さのずれを、各腕の局所軸に沿って原画上の軸長の±2.4%以内で補正。肩から肘を先に解き、補正後の肘から手首を求める。動作の端で補正を徐々にゼロに戻す。3D側の関節座標は変更していない。全567コマ両側で上腕125.5435、前腕134.3933、掌39.9495、中指各節合計40.2172 px。全指節の距離も検査した。

[正面投影との差](preview/frame-audit/arms/projection.csv)の両腕平均。モーションの数値から求めた肩基準の関節位置で、胸部の変形や描画された袖の輪郭は含まない。待機時は見た目を固定するため原画と骨格の中心差は残る。

| 指標 | v1 | v2 |
|---|---:|---:|
| 肘位置 | 1.764 px | 1.029 px |
| 手首位置 | 2.220 px | 0.606 px |
| 上腕角度 | 0.534° | 0.464° |
| 前腕角度 | 0.802° | 0.522° |
| 上腕投影長 | 0.918 px | 0.190 px |
| 前腕投影長 | 1.380 px | 0.326 px |

## 袖

[親子関係](preview/tree.csv)は回転36、ワープ56、メッシュ242。左右の上腕と前腕にワープを計4個追加。軸方向の補正と布の太さを別に制御する。肘まわりの絞り込みを緩め、前腕が手前に向くほど折り目の角を丸める。袖口の開きを前腕の奥行きに合わせる。傾斜30°以上で原画から読める断面を使い、5段階の太さの候補から両端幅の差、中央の膨らみ、各幅および前後の変化量を評価した。左上腕は該当姿勢がなく太さの追加補正はゼロ。評価は同じ原画に対する再計測。

## 確認範囲

編集モデルの保存・再読込、[腕の16姿勢](preview/arms.png)、[6表情](preview/expressions.png)、[6動作と呼吸の復帰](preview/checks.json)、単独と通しの各動作の一致（呼吸を除く）、ZIP内20ファイルと再生用データの一致、動画のデコードを確認。Windows版VTube Studio実機は未確認。通し動画は無音、30 fps、18.9秒。開始は手振り0.500秒、説明3.500秒、お礼6.600秒、左右の重心移動9.567秒、顔の左右往復13.267秒、口の開閉16.800秒。ZIPに設定したホットキーはF9で通し、1～4とF7、F8で単独、F1～F6で表情。

再生成は[source/build.ps1](source/build.ps1)にCubismApp（Cubism Editor 5.3のapp）、Scratch（新規作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオおよびリポジトリの制作資料を使用。幅の調整結果は[source/taper.csv](source/taper.csv)に収録。再推定時はコンパイルと動作出力後に[source/fit.py](source/fit.py)へ作業先とCubismAppを渡してから、drive.py、check.py、review.pyを再実行。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。原画の分割、補完、変形、動き付け。

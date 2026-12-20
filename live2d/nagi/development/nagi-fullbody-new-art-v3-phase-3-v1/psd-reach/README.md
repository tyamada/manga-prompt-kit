# 瀬尾凪 フェーズ3 v1　腕・手調整版

[編集用CMO3](nagi-phase3-v1-reach.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-reach-VTS.zip) ／ [通し動画](preview/psd.mp4) ／ [全567コマの腕・手比較](preview/frame-audit/arms/arms.mp4) ／ [検査記録](preview/frame-audit/arms/README.md)

[おじぎ・目幅再調整版](../psd-focus/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 腕・手の変更

[動作](source/motions.py) ／ [関節と変形](source/PsdRig.java) ／ [追加パラメータ](source/extract.py)

1. あいさつ・説明の肩の回転と上腕の見かけの長さを変更。肘の目標位置を原画の折れ目から設定。
2. 肘から手首までの方向と投影長を計算し直し、前腕の奥行きに中間の幅を追加。補正量は前後2コマずつを含む加重平均で滑らかにした。
3. 手首は腕の回転を差し引いて向きを合わせた。あいさつで開いた指を寄せるFold、説明で指先までの距離を変えるReachを追加し、手のひらを見せるときの幅を調整。
4. お礼で肩の外側を持ち上げ、両袖を細くした。肩の上下移動を考慮して手の高さを調整し、起き上がるときに手首を返す。
5. 重心移動で左右別に肘と手首を追従させ、各動作の最初と最後は待機の値に戻す。

待機PNG、[呼吸133コマ](preview/frame-audit/breath.csv)、[顔の左右往復から口の開閉までの169コマ](preview/frame-audit/tail-check.csv)は前版との一致を確認。

## 確認・再生成


[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ165、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

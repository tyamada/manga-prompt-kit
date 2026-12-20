# 瀬尾凪 フェーズ3 v1　おじぎ・目幅再調整版

[編集用CMO3](nagi-phase3-v1-focus.cmo3) ／ [VTube Studio用ZIP](nagi-phase3-v1-focus-VTS.zip) ／ [無音の通し動画](preview/psd.mp4) ／ [お礼](preview/frame-audit/bow/README.md) ／ [顔の左右往復](preview/frame-audit/eyes/README.md) ／ [全動作の腕と手](preview/frame-audit/arms/README.md)

[おじぎ調整版](../psd-dip/README.md)と[原画PSD](../original/parts-v3-fill/README.md)を保全した別IDの開発版。全身原画v3とフェーズ3のデータから制作。v195のモデルデータは使用していない。

## 前版からの変更

[変形設定](source/PsdRig.java) ／ [お礼の時間配分](source/motions.py) ／ [原画・修正前・修正後](preview/frame-audit/bow/before-after.png)

1. 深いおじぎで頭部上側を広げ、こめかみと後ろ髪の外周を別々に調整。
2. 閉眼時のまつ毛の下側を浅い弧に変更。
3. 頬と長い横髪の重なりを減らし、肩に近い後ろ髪を外側に広げた。
4. 起き上がりの頭部を2.133〜2.167秒で早めに戻すよう変更。
5. 顔の向きに合わせ、白目、虹彩、まぶた、まつ毛の横幅を連動して補正。角度Xを使う「説明」にも反映される。

腕・手の動作は比較のみ。待機PNGと[呼吸133コマ](preview/frame-audit/breath.csv)を前版と照合した。

## 確認・再生成

[待機姿](preview/rest.png) ／ [原画との差](preview/comparison.json) ／ [角度](preview/angles.png) ／ [表情](preview/expressions.png) ／ [再生記録](preview/checks.json) ／ [ハッシュ](preview/runtime.sha256)

回転36、ワープ34、メッシュ165、テクスチャ1枚。CMO3の保存と再読込、Coreで角度15姿勢、PSD131層の初期表示、6表情、6動作と呼吸の復帰、動画のデコード、ZIPの内容を確認した。単独動作は1〜4、F7、F8、通しはF9、表情はF1〜F6。Windows版VTube Studio実機とカメラ・マイクは未検証。

[source/build.ps1](source/build.ps1) に CubismApp（Cubism Editor 5.3のapp）、Scratch（新規外部作業先）、jdk（javac）、py、ff（FFmpeg）を指定。JDK 17、Python、NumPy、Pillow、OpenCV、psd-tools、メイリオを使用。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../../LICENSE.md)。全身原画v3のパーツ分割、補完、変形と動き付け。

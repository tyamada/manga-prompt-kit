# 瀬尾凪 原画v3「お礼」モーション試作 v4

[「お礼」v3](../nagi-fullbody-new-art-v3-bow-rig-v3/)を残し、0.60秒前後の襟・リボンの線と、画面左の後ろ髪に透けて見えていた境目を整えました。「お礼01〜02」の襟先、リボンの結び目と端、後ろ髪と肩の接点を対応させて中間姿勢を作っています。

開始直後の頭・肩・胴の幅も調整しました。待機原画を幅の基準にし、「お礼01〜02」を通る間に上半身の幅がゆっくり変わるようにしています。この調整ではモデル上の「お礼01〜02」の横幅を原画から補正し、元の原画データは保全しています。待機と最深姿勢はv3と一致します。

- [通し比較動画（左v3・右v4、同じ画角、無音）](preview/bow-v3-v4-before-after.mp4)
- [0.60秒前後の襟・リボンと後ろ髪](preview/bow-v3-v4-collar-hair.png) · [入りの頭・肩・上半身の幅](preview/bow-v3-v4-entry-width.png)
- [編集用CMO3](nagi-fullbody-new-art-v3-bow-rig-v4.cmo3) · [アニメーションCAN3](nagi-fullbody-new-art-v3-bow-rig-v4.can3) · [ランタイム入口](runtime/nagi-fullbody-new-art-v3-bow-rig-v4.model3.json)

同じ画角で0.43秒を測ると、頭の輪郭幅は112→約123px、肩の高さでの輪郭幅は146→159px、上半身の高さでの輪郭幅は163→175pxです。幅には外側の髪や衣装が含まれます。開始時の各幅は124、161、181pxです。[検証記録](preview/bow-v4-verification.json)

Cubism Coreで60fpsの161フレームを確認しました。腰より下の画素と裾の高さは全フレームでv3と一致し、開始時と終了時の待機画面も一致しました。CAN3は再読込を確認済みです。Cubism EditorとVTube Studioの画面上での再生は未確認です。

## 再生成

WindowsのCubism Editor 5.3、JDK 17以降、FFmpegと、NumPy・Pillow・OpenCV・psd-toolsを利用できるPython 3を使います。

1. `source/build.ps1 -BuildDirectory <作業フォルダー> -Javac <javac.exe> -Python <python.exe>` でv4を生成します。
2. `python source/preview_v4.py <作業フォルダー> <Cubismのappフォルダー> <javac.exe>` で、ランタイムと比較資料を生成し、CMO3・CAN3をこのフォルダーに保存します。

キャラクター・素材は、こまいろ日和 / Komairo Hiyori、CC BY 4.0。[利用条件](../../LICENSE.md)

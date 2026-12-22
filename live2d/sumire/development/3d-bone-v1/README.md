# 折原すみれ 全身3Dボーン版 v1

[制作計画](../../3d-bone-development-plan.md) ／ [編集用CMO3](source/sumire-3d-bone-v1.cmo3) ／ [分割PSD](source/sumire-3d-bone-v1.psd) ／ [ランタイム入口](runtime/sumire-3d-bone-v1.model3.json) ／ [掌返しの全身試写](verification/palm-prototype.mp4)

モデルID `sumire-3d-bone-v1`。初回は顔・首・胸・右腕の試作と、掌返しの入りから待機復帰までを確認した。既存の全身モデルやCMO3は比較資料として保全している。

## 原画と接地

[すみれの採用プロフィール](../../../../examples/published/sumire-profile/README.md)と[全身正面設定原画 v03](../../v03-full-body-draft/sumire-full-body-front-draft.png)を参照し、[新規正面待機](art/front.png)、[新規斜め](art/oblique.png)、[新規横](art/side.png)、[掌の表裏と中間姿勢](art/palm-study.png)を描き起こした。[生成指示](art/prompts.md)と[3方向の生成原画](art/turnaround-raw.png)を保存している。正面では頭頂・顎・床の座標から約6.3頭身。v03の投影で測った約5.8頭身より細長く、顔立ちと制服を合わせた初稿として保留し、全身に展開する前の作画確認項目とする。横はキャラクターの左側が見える図を採用した。奥の右半身は隠れている。

3方向を512×1024に切り出し、床をY=990で統一。斜めの奥靴は初稿で手前より3 px高かったため、足首より下で接地を合わせた。正面の右・左、斜めの右・左、横で見える左はすべて靴裏Y=990。横の右足は遮蔽として記録した。[重ね合わせ](verification/joint-overlay.png) ／ [関節と靴の座標CSV](verification/joints.csv)

新規正面画から固定下半身、右上腕袖・前腕袖・カフス・待機手、胸元・左腕、首、顔・眼鏡・髪を分割した。掌返し用の3姿勢は別の新規手原画から切り出し、待機手と同じ手首座標へ揃えた。袖と首の裏には試作用の補描を置いた。PSDの掌返し用3層は待機合成時に非表示。[パーツ画像と配置](source/parts/layers.csv) ／ [待機再合成](verification/parts-neutral.png)

## 試作リグ

回転デフォーマ4個、ワープデフォーマ6個、ArtMesh 11個。肩・肘・手首の回転は親子で連動する。前腕の軸を奥行き方向へ傾けて、正面投影の短縮率を計算した。前腕袖とカフスのワープ、手首の基準位置には同じ短縮率を使い、袖の厚みと掌の幅はワープで補間する。前腕の3D長は6つの姿勢キーで120.4201 px相当。奥行きとひねりは試作の設定値で、人体や横原画からの実測ではない。[キーと投影座標](verification/palm-bone-keys.csv) ／ [デフォーマの親子関係](verification/deformer-tree.csv)

| パラメータ | 既定値 | 試作範囲と用途 |
| --- | --- | --- |
| `ParamGesturePresent` | 0 | 0〜1。右腕を上げ、手首を転がして掌を見せ、0に戻る。 |
| `ParamAngleY` | 0 | −10〜+10。顔の上下と首の補間。 |
| `ParamAngleZ` | 0 | −8〜+8。首を支点とした頭部の回転。 |
| `ParamBreath` | 0 | 0〜1。肩と胸元の小さな上下。 |

## 確認結果

- Cubism Editor 5.3.05のFREE版でCMO3を再読込し、掌返しの0→約0.3→1→0を操作。前腕・カフス・手が一緒に持ち上がり、手のひらを見せて待機姿勢へ戻ることを確認した。ワープの格子は8×8。
- Cubism SDK 5.0形式で書き出したMOC3をCubism Coreで描画。24 fps、終点込み109コマの開始と終了のRGB差は0画素。靴を含むY=900以下の領域は全コマ差分0画素。右手を含む輪郭は画面左端に触れず、最小の余白は10 px。[全身試写](verification/palm-prototype.mp4) ／ [コマ比較](verification/palm-frames.png) ／ [フレーム別測定](verification/palm-frame-check.csv) ／ [集計](verification/results.json)
- 顔の上下・傾き・呼吸を重ねる別クリップで、顔と眼鏡の追従、首と襟の境目、胸元の動きを確認した。始点と終点のRGB差は0画素。[顔・首・胸の比較](verification/head-frames.png) ／ [入力モーション](verification/head-neck-chest.motion3.json)
- 掌を返す途中では、原画を重ねる短い区間で指の輪郭が薄くなる。肘を深く曲げた決め姿勢の袖じわとカフスの丸み、頭を傾けたときの髪端と首の重なりも次の調整箇所。眼鏡と顔は同じメッシュにあり、左右の顔向き、まばたき、視線、口形などの独立リグは今後の工程。Viewer・VTube Studioの実機再生、残る全身動作は未検証。

## 再生成

1. [prepare.py](source/prepare.py)をPillowが使えるPythonで実行し、透過パーツ・座標表を生成する。[layered_art.py](source/layered_art.py)はPSDの再生成に使う。依存関係はPillowとpsd-tools。
2. [drive.py](source/drive.py)で掌返しの骨格キー、モーション、モデル参照を生成する。
3. [BuildSumireBone.java](source/BuildSumireBone.java)をJDK 17以降とCubism Editor 5.3.05の `app/lib/*` および `app/lib/jogl/*` でコンパイルする。作業用ディレクトリに移り、Editor付属Javaで `sumire.bone.BuildSumireBone` にこのモデルフォルダーを渡す。クラスパスはコンパイル出力、`Live2D_Cubism.jar`、その他のJARの順とし、ネイティブライブラリの参照先に `app/dll64` と `app/dll64/windows-amd64` を指定する。CMO3を新規保存し、読み直してMOC3とテクスチャを生成する。
4. [既存のCore描画ツール](../independent-fullbody-v1/tools/RenderSumireCore.java)を作業用コピーに取り、サイズを512×1024、テクスチャパスをランタイム直下の `texture_%d.png` に設定する。24 fpsで掌返し109コマと顔・首・胸55コマを描画し、[review.py](source/review.py)に各フレームフォルダーを渡す。

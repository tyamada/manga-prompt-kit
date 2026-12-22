# 折原すみれ 全身3Dボーン版 v1

[制作計画](../../3d-bone-development-plan.md) ／ [編集用CMO3](source/sumire-3d-bone-v1.cmo3) ／ [分割PSD](source/sumire-3d-bone-v1.psd) ／ [ランタイム入口](runtime/sumire-3d-bone-v1.model3.json) ／ [掌返しの全身試写](verification/palm-prototype.mp4)

モデルID `sumire-3d-bone-v1`。初回は顔・首・胸・右腕の試作と、掌返しの入りから待機復帰までを確認した。既存の全身モデルやCMO3は比較資料として保全している。

## 原画と接地

[すみれの採用プロフィール](../../../../examples/published/sumire-profile/README.md)と[全身正面設定原画 v03](../../v03-full-body-draft/sumire-full-body-front-draft.png)を参照し、[新規正面待機](art/front.png)、[新規斜め](art/oblique.png)、[新規横](art/side.png)、[掌の表裏と中間姿勢](art/palm-study.png)を描き起こした。[生成指示](art/prompts.md)と[3方向の生成原画](art/turnaround-raw.png)を保存している。正面では頭頂・顎・床の座標から約6.3頭身。v03の投影で測った約5.8頭身より細長く、顔立ちと制服を合わせた初稿として保留し、全身に展開する前の作画確認項目とする。横はキャラクターの左側が見える図を採用した。奥の右半身は隠れている。

3方向を512×1024に切り出し、床をY=990で統一。斜めの奥靴は初稿で手前より3 px高かったため、足首より下で接地を合わせた。正面の右・左、斜めの右・左、横で見える左はすべて靴裏Y=990。横の右足は遮蔽として記録した。[重ね合わせ](verification/joint-overlay.png) ／ [関節と靴の座標CSV](verification/joints.csv)

新規正面画から固定下半身、右袖・カフス・待機手、胸元・左腕、首、顔・眼鏡・髪を分割した。掌返し用の3姿勢は別の新規手原画から切り出し、待機手と同じ手首座標へ揃えた。首の裏には試作用の補描を置いた。PSDの待機手以外の手素材は、待機合成時に非表示。[パーツ画像と配置](source/parts/layers.csv) ／ [待機再合成](verification/parts-neutral.png)

## 試作リグ

回転デフォーマ4個、ワープデフォーマ6個、ArtMesh 43個（うち手37枚）。肩・肘・手首の回転は親子で連動する。前腕の軸を奥行き方向へ傾けて、正面投影の短縮率を計算した。前腕袖とカフスのワープ、手首の基準位置には同じ短縮率を使い、袖の厚みと掌の幅はワープで補間する。前腕の3D長は6つの姿勢キーで120.4201 px相当。奥行きとひねりは試作の設定値で、人体や横原画からの実測ではない。[キーと投影座標](verification/palm-bone-keys.csv) ／ [デフォーマの親子関係](verification/deformer-tree.csv)

| パラメータ | 既定値 | 試作範囲と用途 |
| --- | --- | --- |
| `ParamGesturePresent` | 0 | 0〜1。右腕を上げ、手首を転がして掌を見せ、0に戻る。 |
| `ParamAngleY` | 0 | −10〜+10。顔の上下と首の補間。 |
| `ParamAngleZ` | 0 | −8〜+8。首を支点とした頭部の回転。 |
| `ParamBreath` | 0 | 0〜1。肩と胸元の小さな上下。 |

## 確認結果

- Cubism Editor 5.3.05のFREE版でCMO3を再読込し、掌返しの0→約0.3→1→0を操作。前腕・カフス・手が一緒に持ち上がり、手のひらを見せて待機姿勢へ戻ることを確認した。ワープの格子は8×8。
- Cubism SDK 5.0形式で書き出したMOC3をCubism Coreで描画。24 fps、終点込み109コマの開始と終了のRGB差は0画素。靴を含むY=900以下の領域は全コマ差分0画素。右手を含む輪郭は画面左端に触れず、最小の余白は13 px。[全身試写](verification/palm-prototype.mp4) ／ [コマ比較](verification/palm-frames.png) ／ [フレーム別測定](verification/palm-frame-check.csv) ／ [集計](verification/results.json)
- 顔の上下・傾き・呼吸を重ねる別クリップで、顔と眼鏡の追従、首と襟の境目、胸元の動きを確認した。始点と終点のRGB差は0画素。[顔・首・胸の比較](verification/head-frames.png) ／ [入力モーション](verification/head-neck-chest.motion3.json)
- 肘を深く曲げた決め姿勢の袖じわとカフスの丸み、頭を傾けたときの髪端と首の重なりは次の調整箇所。左右の顔向き、まばたき、視線、口形、残る全身動作は今後の工程。

## 掌返しの輪郭修正

比較元は `5bfc2c36`。以前の4枚の手は、輪郭が異なるまま透明度を交差させており、途中で指先と掌の縁が薄くなっていた。今回は右手の付け根を揃えたうえで、33枚の中間画像を作成。指先・親指側・掌の外縁を対応付けて変形し、一つの不透明な輪郭に収めた。隣の画像が不透明に達してから前の画像を消す。運動曲線、肩・肘・手首の回転と投影位置、袖とカフスのキーは比較元のまま使用した。

| 確認項目 | 結果 |
| --- | --- |
| 24 fps、終点込み109コマ | 手の領域だけ50コマで変化。待機・掌を返し切った姿勢・最終コマは修正前後で画素差0。 |
| 指先の透明度 | 途中でアルファ240以上の手の画素がゼロになったコマは40→0。キーの近傍を含む1,469入力で、その時点で最も不透明な手の層の最低値は0.50→1.00。 |
| 手首・袖口 | 比較元の4枚の手、上腕袖・前腕袖・カフス・下半身の頂点差は最大約0.00005 px相当。半分以上不透明な手とカフスは全109コマで重なり、最小重なりは112→109 px。 |
| 接地・復帰 | 靴を含むY=900以降は全コマで画素差0。開始と終了の全身・背景のRGB差も0。 |
| Editor 5.3.05 | 修正版CMO3を再読込し、掌返し0→約0.4→1→0を操作。中間、決め姿勢、待機への復帰を確認。 |

[同じ全身画角の前後動画](verification/palm-before-after.mp4) ／ [全身のコマ比較](verification/palm-before-after-full-frames.jpg) ／ [1.250〜1.458秒の指先](verification/palm-before-after-outbound.png) ／ [3.167〜3.375秒の指先](verification/palm-before-after-return.png) ／ [コマごとのアルファと袖口の測定](verification/palm-alpha-comparison.csv) ／ [集計](verification/palm-revision-results.json)

## 肘の内側の輪郭修正

比較元は `887815b6` のモデル。採用した新規正面原画から、肘の内側の濃い縁と影を取り直した。上腕袖と前腕袖を1枚の右袖 `SleeveR` にまとめ、`SleeveJoinR` で肘を丸く曲げる。原画の輪郭と布の影が同じ変形を受ける構成にし、ベスト側に残っていた袖の切れ端は胸元のレイヤーから除いた。袖口は前腕の投影に追従し、手首・掌返しのモーション曲線は比較元と同じ。

512×1024の固定全身画角、24 fps、終点込み109コマで比較した。動画の左は正面原画、中は修正前、右は修正後。左は静止の参照で、動作中の右袖の形と内縁の連続性は、修正前後のコマで確認した。Editor 5.3.05でもCMO3を再読込し、掌返しの0→約0.5→1→0を操作した。

| 確認箇所 | 結果 |
| --- | --- |
| 待機時の肘の濃い縁・影 | 比較範囲で原画から欠けていたほぼ不透明な画素は88→0。うち暗い縁と影は25→0。分割パーツの再合成とCore描画で確認。 |
| 掌返しの途中 | 入りの1.250〜1.458秒、戻りの3.250〜3.458秒を1コマずつ比較。肘をまたぐ外形をつなぎ、胸元付近に残っていた袖の二重線を解消。Coreで別々に離れた袖の島は0。 |
| 袖口・手首 | 袖とカフスの不透明部は全コマで重なり、修正後の最小重なりは147 px（修正前191 px）。手とカフスの最小重なりは前後とも109 px。全コマで手のアルファ差0。手・カフス・下半身の頂点は1,001入力で差0。 |
| 靴底と待機復帰 | 靴を含む領域は全コマでRGB差0。修正後の開始・終了の全身もRGB差0。 |

[原画・修正前・修正後の全身動画](verification/elbow-before-after.mp4) ／ [同じ全身画角のコマ一覧](verification/elbow-before-after-full-frames.jpg) ／ [待機時の原画と濃い縁の対照](verification/elbow-original-edge-detail.png) ／ [掌返しの入り](verification/elbow-palm-outbound-frames.png) ／ [戻り](verification/elbow-palm-return-frames.png) ／ [フレーム別集計](verification/elbow-continuity-frames.csv) ／ [検証結果](verification/elbow-revision-results.json)

## 採用設定画とボーン・パーツの比較

この節は肘の修正前（モデル `939e7acf`）の比較。採用設定画は全身正面v03。左右中央と靴底を揃え、頭頂から床までが新規モデルと同じ高さになるよう縮尺を合わせた。長さ・幅は512×1024の画面上の投影値、角度は画面下向きを0°とした目安。関節と指の付け根は原画上で読み取れる位置を手で指定した。動作時の3Dの奥行きやひねりは正面設定画では測れない。

| 右腕の区間 | 長さ 設定画→試作 | 角度 設定画→試作 | 試作の位置差 |
| --- | ---: | ---: | --- |
| 上腕（肩→肘） | 122.5→122.3 px | −15.0°→−15.2° | 肘が画面右へ7.6 px、上へ13.7 px |
| 前腕（肘→手首） | 125.6→120.4 px | −23.7°→−24.0° | 手首が画面右へ9.1 px、上へ18.7 px |
| 掌（手首→掌の基準点） | 41.5→39.8 px | −27.0°→−25.3° | 掌の基準点が画面右へ10.9 px、上へ19.7 px |

上腕袖の比較断面は44.4→37.0 px、前腕袖は49.8→61.0 px、カフスは32.2→34.2 px、掌は29.6→24.0 px。指は親指と輪郭を読める3本を二節に分けて投影長・幅・角度・位置を記録。隠れて重なる指は計測から外した。CMO3では肩・肘・手首が回転デフォーマ、掌はその下のワープデフォーマで、指は手の描画形状で表現する。指節の線は比較用の目安で、指を個別に動かすボーンは未実装。[腕と指の拡大図](verification/setting-arm-bone-comparison.png) ／ [長さ・角度・位置CSV](verification/setting-bone-comparison.csv) ／ [幅CSV](verification/setting-width-comparison.csv)

[全身の対照図](verification/setting-rig-full-comparison.png)は左が採用設定画、中央が新規正面、右が編集モデルの待機描画。外形や位置の主な違いを下表に記録した。[パーツ別の寸法・位置と構成CSV](verification/setting-part-comparison.csv) ／ [実際の親子構造](verification/deformer-tree.csv)

| 部位 | 設定画との比較と試作の構成 |
| --- | --- |
| 顔・眼鏡・髪 | リム全体の幅は104.3→90.0 px、髪の最大幅は199.1→184.0 px。丸眼鏡と髪の重なりは正面画にある。試作は顔・眼鏡・髪が1枚のArtMeshで、左右リム・ブリッジ・つるや髪の束は独立していない。 |
| 首・襟・胸 | 襟とリボンの中心が試作で約13.5 px上。首は独立し、襟・リボン・ベスト・左腕は胸元の共通ArtMesh。 |
| 右袖・カフス・手 | 上腕袖、前腕袖、カフス、手を分割。カフスの外接幅は44.4→44.0 px。掌だけの断面は狭いが、待機手全体の外接幅は43.7→51.0 px。今回の修正は動作途中の手に適用した。 |
| 裾・脚・靴 | スカートの中心は約18.1 px上、靴全体の外接幅は132.5→132.0 px。試作ではスカート、脚、靴が固定下半身のArtMeshにまとまっている。 |

新規正面の体格・衣装の位置差は今回は比較記録に残した。ViewerとVTube Studioでの実機再生は未検証。

右上腕の軸・袖幅・輪郭・明るさを3資料で比較した。[右上腕の追加比較](verification/upper-arm-comparison.md)

## 再生成

1. [prepare.py](source/prepare.py)をPillowが使えるPythonで実行し、透過パーツ・座標表を生成する。[hand_transitions.py](source/hand_transitions.py)をNumPy・OpenCVが使えるPythonで実行し、掌の中間画像と表示区間を作る。[layered_art.py](source/layered_art.py)はPSDの再生成に使う。依存関係はPillowとpsd-tools。
2. [drive.py](source/drive.py)で掌返しの骨格キー、モーション、モデル参照を生成する。
3. [BuildSumireBone.java](source/BuildSumireBone.java)をJDK 17以降とCubism Editor 5.3.05の `app/lib/*` および `app/lib/jogl/*` でコンパイルする。作業用ディレクトリに移り、Editor付属Javaで `sumire.bone.BuildSumireBone` にこのモデルフォルダーを渡す。クラスパスはコンパイル出力、`Live2D_Cubism.jar`、その他のJARの順とし、ネイティブライブラリの参照先に `app/dll64` と `app/dll64/windows-amd64` を指定する。CMO3を新規保存し、読み直してMOC3とテクスチャを生成する。
4. [既存のCore描画ツール](../independent-fullbody-v1/tools/RenderSumireCore.java)を作業用コピーに取り、サイズを512×1024、テクスチャパスをランタイム直下の `texture_%d.png` に設定する。24 fpsで掌返し109コマと顔・首・胸55コマを描画し、[review.py](source/review.py)に各フレームフォルダーを渡す。

5. 前版 `5bfc2c36`と掌返しの輪郭修正版 `939e7acf` を同じ条件でCore描画し、[AuditPalmHands.java](source/AuditPalmHands.java)で頂点位置・手のアルファ・袖口との重なりを測定する。[compare_palm.py](source/compare_palm.py)でコマ比較と集計、[compare_setting.py](source/compare_setting.py)で採用設定画との比較を生成する。

6. 肘の修正前 `887815b6` と現行版を同条件で描画し、[AuditElbowSleeve.java](source/AuditElbowSleeve.java)で袖とカフスの重なり、手のアルファ、頂点を比較する。[compare_elbow.py](source/compare_elbow.py)に修正前後の連続コマ、修正前のパーツ再合成画像を置いた作業先を渡し、3列の比較画像と集計を作る。

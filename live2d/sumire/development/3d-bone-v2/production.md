# すみれ全身3Dボーン版 v2 初回制作・接地検証

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [分割PSD](source/sumire-3d-bone-v2.psd) ／ [ランタイム入口](runtime/sumire-3d-bone-v2.model3.json) ／ [全身と骨格の比較試写](verification/fullbody-contact-review.mp4) ／ [主なコマ](verification/fullbody-keyframes.jpg)

[構成設計](README.md) の初回実装。採用設定用イラストを外見の参照にして、正面・斜め・横、礼の原画を新規に描いた。現行モデルのCMO3は空の編集データから作成し、使用した36 ArtMeshのテクスチャと34デフォーマをすべて新規に用意した。実装は左右重心移動と礼の確認に必要な範囲。v1のモデルデータやパーツは新規CMO3へ入れていない。

おじぎの原画比較と裾・太腿の修正結果は[追加の比較記録](bow-review.md)にまとめた。
最深部の頭頂・髪・肩と、入り・起き上がりの目元を再調整した結果は[おじぎの上半身修正](bow-upper-revision.md)を参照。
肩口に残った袖の二重輪郭は、胸と袖の素材の切り分けと袖付けの変形を調整した。[肩と袖のコマ送り比較](bow-shoulders-review.md)
最深部の腕の後傾、胸の奥行き、カーディガンとスカートの曲線は[礼の全身シルエット比較](bow-silhouette-review.md)にまとめた。
入りと起き上がりの[追加原画と登録座標](art/bow-intermediates.md)を用意し、[頭部を入れたリグとCoreの比較](bow-intermediate-rig-review.md)を記録した。
次の動作は[右手を返して紹介するモーション](palm-presentation-review.md)。既存の全身確認モーションと別に再生できる。
掌返し、おじぎ、左右の重心移動に[真横・斜め45°の原画とボーンの照合](motion-view-review.md)を追加した。
確定した3D骨格に沿った[パーツの再切り出しと接続検証](bone-recut-review.md)を行った。
再切り出しした袖・掌・指先に[左右の腕の独立操作と掌返しの調整](arm-articulation-review.md)を追加した。
左右の手に[親指から小指までの独立操作](finger-articulation-review.md)を追加した。
指の操作に[指節ごとの奥行き・描画順とVTube Studioでの修正前後の比較](finger-depth-review.md)を追加した。

## 新規原画と再計測

[正面](art/front.png) ／ [斜め](art/oblique.png) ／ [側面](art/side.png) ／ [おじぎの新規原画](art/bow-raw.png) ／ [作画指示と採用範囲](art/prompts.md)

三面を512×1024の同じキャンバスに登録し、床はY=990。靴底の読み取り点は正面が本人右(221,990)・左(291,990)、斜めが右(199,989)・左(277,990)、横が見える左(214,990)。斜めの奥の靴は原画の脚の比率を保つため、足首より下だけ2 pxまで補正し、輪郭の測定点は床線から1 px以内に収まった。横の右足は遮蔽扱いとした。正面の足首は右(217,916)・左(293,916)。関節中心は服の下のため推定を含む。隠れた指節や肩・骨盤の深度には仮値が残る。 [関節の重ね合わせ](verification/turnaround-joints.png) ／ [座標CSV](verification/measured-anchors.csv) ／ [再較正した69点](verification/recalibrated-skeleton.json)

初回は正面原画の袖・カフス・手・胸・襟・リボン・首・脚・靴・腰帯とひだを分割し、隠れる太腿と首に補描を作成した。礼の新規原画から、頭頂が見える頭部を採用した。途中の頭部形状は新規の正面原画と礼原画を位置合わせして制作した。靴の床位置を先に決め、動く骨盤と固定した足首を使って左右の膝を解く。胸郭・頭を腰から前傾させ、両腕・首・裾に別々の投影を反映する。再生時は書き出したCubismキーで描画する。[待機時の再合成](verification/parts-neutral.png) ／ [実装した親子構成](verification/implemented-tree.csv)

## 確認結果

| 項目 | 結果 |
| --- | --- |
| 左右重心移動 | `ParamWeightShift` 既定値0、範囲−1〜+1。骨盤は画面上で左右に32 px移動。両膝を足首から解き、中央で待機へ復帰。 |
| おじぎ | `ParamGestureBow` 既定値0、範囲0〜1。頭頂が見える決め姿勢から起き上がって復帰。胴体41°・頭53°は3D計算上の設定値。 |
| 接地 | Cubism Coreの24 fps・終点込み205コマで、靴底領域のRGB差は全コマ0画素。240 Hz・2,041点の靴メッシュ頂点の移動は0.0001 px未満。骨格側の足首・前足部・つま先は全コマ0 px。 |
| 復帰 | 左右移動の後とおじぎの後に、指定した待機コマで最初の全身描画とRGB差0画素。 |
| Cubism Editor | 5.3.05でCMO3を読み込み、左右の重心移動、おじぎの深い姿勢、起き上がりを操作確認。 |

[全身と骨格の比較試写](verification/fullbody-contact-review.mp4)の左はCore描画、右は同じ正面視点の骨格投影と床線。動作時間は8.5秒。 [全身コマ画像](verification/fullbody-keyframes.jpg) ／ [骨格と接地](verification/bone-contact-comparison.jpg) ／ [検証集計](verification/contact-results.json) ／ [全コマの投影座標](verification/bone-projection-frames.csv)

この版では顔・眼鏡・髪を頭部の絵として動かす。個別の指リグ、表情、呼吸、手振りは未実装。頭部の切り替えと再検証の範囲は[おじぎの上半身修正](bow-upper-revision.md)を参照。ViewerとVTube Studioの実機再生は未検証。設計書にある87デフォーマ・125基本レイヤーは、全動作と顔リグを含めた制作案。

## 再生成

1. [register_motion_views.py](source/register_motion_views.py)で動作の原画とボーンの照合値を登録する。[prepare_art.py](source/prepare_art.py)で原画を登録・分割し、[prepare_bow_head.py](source/prepare_bow_head.py)で頭部の中間画を作る。その後、[recut_bone_parts.py](source/recut_bone_parts.py)で関節に沿った切り出しと描画の共通基準を作る。必要なPythonライブラリはPillow、NumPy、OpenCV。分割PSDはpsd-toolsを使用する[layered_art.py](source/layered_art.py)で組み立てる。
2. [project_bones.py](source/project_bones.py)で関節を再較正し、投影グリッド・動作JSONを作る。[bake_finger_depth.py](source/bake_finger_depth.py)に新規の作業フォルダーを渡し、指節の切り出し、頂点・描画順のキーを組み立てる。[BuildFullBody.java](source/BuildFullBody.java)をJDK 17以降とCubism Editor 5.3.05のライブラリでコンパイルし、Editor付属Javaで `sumire.v2.BuildFullBody` にその作業フォルダーを渡す。クラスパスにEditorとJoglのJAR、ネイティブライブラリに `app/dll64` と `app/dll64/windows-amd64` を指定する。書き出したあと、同じ作業フォルダーを `bake_finger_depth.py --refresh-runtime` に渡してテクスチャ参照を更新する。
3. [既存のCore描画ツール](../independent-fullbody-v1/tools/RenderSumireCore.java)の作業用コピーを512×1024、テクスチャ参照をランタイム直下の `texture_%d.png` に設定して205コマ描く。同じ作業先で[AuditContacts.java](source/AuditContacts.java)を実行し、[review_contacts.py](source/review_contacts.py)にフレームフォルダーを渡す。

すみれの既存の利用条件を参照。試写に音声素材は含めていない。[すみれの既存の利用条件](../independent-fullbody-v1/LICENSE.md)

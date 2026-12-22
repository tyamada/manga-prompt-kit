# すみれ全身3Dボーン版 v2 指節の奥行きと描画順

比較元は `3db728dc`。左右5指の既存IDと既定値0、範囲−1〜+1を引き継いだ。各指を3つの区間に分け、親指はCMC・MCP・IP、ほかはMCP・PIP・DIPで順に回転する。指の曲げ伸ばしを−1、−0.5、0、+0.5、+1で計算し、正面へ投影したメッシュと指節の中点のZから離散化した描画順を、Cubismのキーとして保存した。素材の境目は不透明域で重ね、分割した区間が同じ変形を共有する。既存の掌返しのモーションを使い、右手の25姿勢と左手の待機素材に合計390枚の指節ArtMeshを割り当てた。

決め姿勢で右人差し指を−1から+1に動かしたとき、骨格上の指先の奥行きは220.7から203.7 px相当、右中指は227.3から213.2 px相当になった。Z正は手前。隠れた指節の初期奥行きは原画と骨格から置いた推定値。[指節ごとの頂点基準・深度・描画順CSV](verification/finger-depth-keys.csv)

## コマ送りで確認した範囲

- **正面・横・斜め45°**。掌返しの入り、保持、戻りを、対応する登録原画と骨格の投影で確認した。横の保持姿勢では指節の並びが掌の向きに沿う。斜め45°の原画は、前腕から手先にかけて引き続き投影より前へ出ている。原画のない正面の中間時刻は投影を表示した。横と45°は原画と3D骨格の照合。[正面](verification/finger-depth-reference-front.jpg) ／ [横](verification/finger-depth-reference-side.jpg) ／ [斜め45°](verification/finger-depth-reference-45.jpg)
- **Cubism Core**。左右の各指を掌返しの5姿勢で±0.5と±1に振った計200条件で、選んだ指以外の頂点移動とArtMesh描画順の変更は0。169条件で、動かした指節と同じ手のほかの指節との描画順の関係が変わった。同一の描画順に入る場合も集計に含む。掌返しの240 Hz・1,081時点で靴、反対側の袖、胸元の検査頂点は移動0 px。24 fps・109コマで、下半身の修正前後はRGB差0画素、修正版の開始と終了も全身RGB差0画素。[単独入力CSV](verification/finger-depth-core-isolation.csv) ／ [掌返しの計測CSV](verification/finger-depth-core-palm.csv)
- **Windows Steam版VTube Studio 1.35.10**。800×944の同じ全身画角で、両版の掌返しをスクリーンボタンから通し再生した。入りから戻りまで袖口と手首の間に背景が抜ける箇所は見られず、終点は待機姿勢へ戻った。指は右手を掌上向き、左手を待機姿勢にして、各指を−1・+1へ一本ずつ操作した。修正版の20条件すべてで操作した手に差があり、反対側の手と操作した腕の袖口の比較領域は、しきい値を超える差が0画素だった。ほかの指が連れて動く様子は見られなかった。全4収録・1,950コマで両靴底はY=917 px、左右端も一定だった。[掌返しの前後動画](verification/finger-depth-vts-comparison.mp4) ／ [全身コマ送り](verification/finger-depth-vts-palm-full.jpg) ／ [手首と袖口](verification/finger-depth-vts-palm-cuff.jpg)
- **指の操作を見比べる資料**。元絵で重なる指では、動かした指が隣の指を隠す範囲が変わる。比較動画は両版の袖の動きで収録を同期し、表示時刻は概算。実カメラ・マイクによる追従は未検証。[全身録画](verification/finger-depth-vts-digits.mp4) ／ [各指の拡大](verification/finger-depth-vts-individual.jpg) ／ [単独操作の検証モーション](verification/vts-fingers-isolation.motion3.json) ／ [測定CSV](verification/finger-depth-vts-individual.csv) ／ [収録集計](verification/finger-depth-vts-results.json)

[編集用CMO3](source/sumire-3d-bone-v2.cmo3) ／ [SDK 5.0ランタイム](runtime/sumire-3d-bone-v2.model3.json) ／ [原画に基づく指節キーの生成](source/bake_finger_depth.py)

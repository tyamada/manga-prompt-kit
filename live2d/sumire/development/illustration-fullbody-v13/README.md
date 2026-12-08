# 折原すみれ 全身原画版 v13

『ためし部』折原すみれの開発版。正面待機と左右の向き、右手のあいさつ、手のひらを上に向ける紹介、腰からのおじぎの全身原画を作った。3動作を、既存の顔リグを使う全身モデルに組み込んだ。VTube Studioで `FullBodyGestures` を実行すると、あいさつ、紹介、おじぎの順に再生する。

- [全20姿勢の一覧](verification/art-contact.jpg) · [原画と生成元シート](art/) · [生成指示](art/generation-prompts.json) · [採用・切り出しの記録](art/README.md)
- [姿勢と切り出し範囲](art/art-register.tsv) · [関節座標](art/joint-coordinates.tsv) · [正面の分割PSD](source/sumire-v13-separation.psd) · [透過パーツ](source/parts/)
- [編集用CMO3](source/sumire-illustration-v13.cmo3) · [VTube Studio用SDK 5.0 ZIP](sumire-illustration-v13-sdk50.zip) · [ランタイム入口](runtime/sumire-illustration-v13/sumire-illustration-v13.model3.json) · [モーション](runtime/sumire-illustration-v13/motions/)
- [Cubism Coreのv12・v13比較動画](preview/sumire-v12-v13-core-comparison.mp4) · [Windows Steam版VTube Studioの実機録画](preview/sumire-v13-vtube-studio-fullbody.mp4) · [利用条件](LICENSE.md)

## 採用資料と基準

| 対象 | 使用した資料 |
| --- | --- |
| 最新の検証済みモデル | [すみれv12](../../v12-vts-tracking/README.md)。編集用CMO3は `949a357e631abbaba0bd3e1d8de43ebf8845baee`。正面復帰の公開測定を含む最新コミットは `f42c0712933926a631d1dd0e8875b677c3dd2dc7`。CMO3のSHA-256は `f174c26ac49b0077a5e66f7876916c5684c99c41350f111cd4f913eb9371fe82`。 |
| 正面原画 | [全身v03正面原画](../../v03-full-body-draft/sumire-full-body-front-draft.png)（`00ba26b8360f4df97db8f873e648a5063ae91d01`）。v12へ引き継がれた全身原画として、生成時の画像参照と分割の基準に使用。[全身移植用v05 PSD](../../v05-rig-preparation/sumire-full-body-integration.psd)も使用。 |
| すみれの設定 | [キャラクター紹介の採用記録v1](../../../../examples/published/sumire-profile/README.md)と[冬服・室内設定](../../../../series/tameshibu/wardrobe-20261118/README.md)（衣装記録 `c3faf1be02c614dba31f0c42db3feede5050bcf6`）。162cm、茶色のボブ、丸眼鏡、紫のリボン、ラベンダーのVネックベスト、白長袖ブラウスを確認。紺のプリーツスカートとハイソックス、茶のローファーはv03・v12の作画に合わせた。 |
| 制作工程 | [くるみ全身原画版v38](../../../kurumi/development/illustration-fullbody-v38/README.md)（`307a6befdcbfd9bc0b20c25e882bac4e90ed1c67`）。原画の登録、袖・裾の重なり、24 fpsでの戻り比較を参考にした。 |

作業開始時の最新 `main` は `307a6be`。設定資料で頭身の指定値、実寸の眼鏡寸法、左右の最大許容角は確認できなかった。原画の頭頂から顎までを約249 px、頭頂から床までを約1,446 pxと読んだ約5.8頭身を作画上の目安とした。

## 原画とリグ

正面待機1、あいさつ4、紹介6、おじぎ4、左右向き5の計20枚。各生成元シートをセルごとに切り出し、1024 × 1536 pxの画面で床Y=1487、靴底の左右中心X=512に合わせた。紹介シートのみ、伸ばした右手まで収めるため横方向の登録倍率を0.90倍にした。座標表の肩・肘・手首・腰・膝は目視推定。靴底は画像の画素から読んだ外端。指差しは今回の紹介には使用していない。

袖と胴体にまたがっていたベスト端とスカートのひだを分離した。右肩の付け根を残し、肘から袖口と右手が追うようにArtMeshを補間する。開いた右手と手のひらを上に向けた右手は生成原画から切り出した。前後の手の輪郭が大きく変わる箇所は、手首を共通位置に合わせて原画を切り替える。肩は既存の胸元の呼吸に合わせた。分割PSDは19レイヤーで、統合RGBAはv03原画と画素単位で一致した。[パーツ座標](source/part-registration.tsv) · [袖・裾の登録](source/cloth-register.tsv) · [右手の登録](source/hand-register.tsv)

おじぎでは腰を基準に上体を短縮し、頭部の縦方向、視線、両腕、スカートを連動させる。腰帯と裾の後ろに脚が続くようひだの幅を補い、靴は固定した。生成したおじぎの腰帯と裾は姿勢ごとに切り出してある。右の脇と肘に用意した隠れ布は編集用PSDに非表示レイヤーとして収録した。編集用CMO3の袖は連続した一枚のメッシュで曲げている。[おじぎ原画の腰帯・裾座標](source/bow-parts-registration.tsv)

| 追加パラメータ | 既定値 | 範囲と用途 |
| --- | ---: | --- |
| `ParamSumireArmR` | 0 | 0〜1。右腕の曲げ。紹介の目安0.46、あいさつの目安0.86。 |
| `ParamSumireHandR` | 0 | 0〜2。0が通常、1が開いた手、2が上向きの手のひら。 |
| `ParamSumireBow` | 0 | 0〜1。腰、頭、両腕、ひだの前傾。 |

v12の29パラメータを同じID・既定値・範囲で継承。既存の紹介・検証モーション4本、眼鏡の左右リム・ブリッジ・左右のつる、まばたき・視線・眉・口形・呼吸の設定を収録した。Cubism Editor 5.3.05のモデル保存・SDK 5.0書き出し機能を使用した。

## 検証

**Cubism Core。** 同じ入力・全身画角で両版を24 fps、318フレーム描画した。v13の3動作で開始と終了はそれぞれ画素単位で一致し、両靴の検査範囲は318フレームで変化しなかった。右脇・肘・袖口、首・襟、腰帯、裾・脚を拡大比較した。左列のv12には新しい動作のパラメータがないため、共通の顔・呼吸入力だけが反映される。[拡大比較](verification/gesture-seams.jpg) · [測定結果](verification/core-check.json)

| 動作 | 戻りの最後1秒で変化が最大の時刻（通し） | 変化した画素数 |
| --- | ---: | ---: |
| あいさつ | 2.833秒 | 10,842 |
| 紹介 | 7.625秒 | 7,067 |
| おじぎ | 12.000秒 | 21,078 |

変化した画素数は、隣接フレームでRGBのいずれかが18階調を超えて変化した画素の数。部位の自然な移動も含む。おじぎの戻りは引き続き、上体の縮みから立体的な前傾への見え方を調整する箇所。

**顔と眼鏡。** 作画資料5姿勢でリム・ブリッジ・つると奥側の目・耳・髪の重なりを比較した。実機モデルとは別に、Coreで顔X 0・±8・±18に開眼・半目・閉眼、視線、笑い目、口開き0.55、呼吸を重ねた15姿勢を検証した。完全閉眼ではマスクと白目が消え、描画でも虹彩が隠れた。左右のリム、ブリッジ、つるの表示を確認した。[原画の比較](verification/turn-glasses.jpg) · [Coreの拡大画像](verification/face-angle-core.png) · [測定TSV](verification/face-angle-core.tsv)

**VTube Studio実機。** Windows Steam版1.35.10にSDK 5.0モデルと2枚のアトラスを読み込み、固定の全身画角で通しモーションを再生した。録画を24 fpsで保存した。アプリの公式APIで、あいさつは右腕約0.86・手1、紹介は右腕0.46・手2、おじぎは前傾1を記録した。再生開始14秒以降の22点で、追加した動作パラメータと顔X・Y・口開きが0に戻った。[実機測定CSV](verification/vts-motion.csv) · [測定要約](verification/vts-check.json)

## 導入と今後の調整

ZIPを展開し、`sumire-illustration-v13` フォルダーをVTube Studioの `Live2DModels` に置く。必要に応じてホットキー `GreetingWave`、`PresentPalm`、`PoliteBow`、`FullBodyGestures` を割り当てる。既存紹介は `Introduction` または `Introduction Tracking` から再生できる。新しい動画は無音の動作確認用。

左右を大きく向いた原画と深い礼の原画は、見え方を比較する作画資料。ランタイムの顔は既存リグを補間し、おじぎは腰からの変形で再現している。大きな斜めでの輪郭・眼鏡の遠近と、深い礼で頭頂が見える立体感は原画と差がある。右肘の内側と手形の切り替えに短い輪郭変化が残る。実カメラ・マイク入力、Windows以外のSteam版、指差しのモーションは未検証。

# 折原すみれ 新規全身モデル v1

フォルダー名は `independent-fullbody-v1`、新規モデルIDは `sumire-independent-fullbody-v1`。作業開始時の公開 `main` は `f1d806414b0d29087c5265994deb2cb6a4fb9402`。新規原画を基に作った開発用モデル。

[編集用CMO3](source/sumire-independent-fullbody-v1.cmo3) · [VTube Studio用SDK 5.0 ZIP](sumire-independent-fullbody-v1-sdk50.zip) · [ランタイム入口](runtime/sumire-independent-fullbody-v1/sumire-independent-fullbody-v1.model3.json) · [v14との音声付き比較動画](preview/sumire-v14-independent-v1-voiced-comparison.mp4)

[音声付き紹介動画（MP4）](preview/sumire-independent-fullbody-v1-introduction.mp4) · [VTube Studio用モデルZIP（SDK 5.0）](https://github.com/tyamada/manga-prompt-kit/raw/refs/heads/main/live2d/sumire/development/independent-fullbody-v1/sumire-independent-fullbody-v1-sdk50.zip) · [YouTubeで視聴](https://www.youtube.com/watch?v=V6-wctwDzqw) · [GitHub Pages](https://tyamada.github.io/manga-prompt-kit/#sumire-independent-fullbody-v1-introduction) · [日本語字幕](preview/sumire-independent-fullbody-v1-introduction.vtt)

[5.792〜5.917秒のコマ送り比較](verification/wave-grip-eased-close-frames.jpg) · [指先と袖口の拡大](verification/wave-grip-eased-close-detail.jpg) · [手を緩めるコマ送り比較](verification/wave-grip-release-frames.jpg)

[VTube Studio実機の前後比較動画](preview/vts-wave-before-after.mp4) · [実機の指先と袖口のコマ送り](verification/vts-wave-close-frames.jpg) · [実機の全身コマ送り](verification/vts-wave-fullbody-frames.jpg)

[腕を下ろすときの握り込みの3画面比較](preview/sumire-wave-grip-original-before-after.mp4) · [原画・修正前・修正後の拡大](verification/wave-grip-original-before-after.jpg)

[手首と指先の比較（音声付き）](preview/sumire-wrist-fingers-before-after-voiced.mp4) · [原画・修正前・修正後の拡大比較](verification/wrist-fingers-original-comparison.jpg)

[腕の連続動作の比較（音声付き）](preview/sumire-arm-continuity-before-after-voiced.mp4) · [中間値の比較](verification/arm-continuity-intermediate.jpg)

[腕の輪郭と裾の高さの比較（音声付き）](preview/sumire-arm-hem-before-after-voiced.mp4) · [裾の高さの測定](verification/arm-hem-height.tsv)

[おじぎの両手の外側の比較（音声付き）](preview/sumire-bow-hand-edge-before-after-voiced.mp4) · [15秒付近の拡大](verification/bow-hand-edge-before-after.jpg)

[右袖と重心移動のスカートの比較（音声付き）](preview/sumire-sleeve-skirt-before-after-voiced.mp4) · [検証結果](verification/sleeve-skirt-results.json)

[おじぎの右手・裾・脚の再比較（音声付き）](preview/sumire-bow-contact-before-after-voiced.mp4) · [右手・裾と脚の拡大比較](verification/bow-contact-before-after.jpg) · [脚の測定](verification/bow-contact-legs.tsv)

[掌返しの入り・おじぎの起き上がりの再比較（音声付き）](preview/sumire-palm-and-bow-before-after-voiced.mp4) · [輪郭の拡大比較](verification/transition-round2-before-after.jpg) · [測定結果](verification/transition-round2-results.json)

[指先・袖・髪の補間修正前後（音声付き）](preview/sumire-contour-before-after-voiced.mp4) · [修正前後の拡大比較](verification/contour-before-after.jpg) · [輪郭と接地の測定](verification/contour-results.json)

[全身原画の一覧](verification/fullbody-contact.jpg) · [採用正面との重ね合わせ](verification/fullbody-overlays.jpg) · [顔向き・表情一覧](verification/face-contact.jpg)

## 待機時の呼吸

`ParamBreath` は既定値0、範囲0〜1。0が息を吐き終えた位置、1が吸い切った位置。待機時に肩と胸元が小さく動く4.5秒のループを追加した。VTube Studio用ZIPには、このループを待機アニメーションに指定した設定を含む。[呼吸モーション](runtime/sumire-independent-fullbody-v1/motions/breathing.motion3.json)

Cubism Coreで、吸い切ったコマの変形が肩と胸元に収まり、1周期の最初と最後が全画素で一致することを確認した。既存の `FullShowcase` と各動作のモーションデータを引き継いだ。

Windows Steam版VTube Studio 1.35.10へZIPから展開して読み込み、待機画面で呼吸が自動再生されることを確認した。同じ画角で10秒間を収録し、肩と胸元の描画が108フレーム（24 fpsで4.5秒）間隔で繰り返された。

## 音声付き紹介動画

モデルは指先調整後の `2efeea5`。全身原画版v14の採用台本と収録済み音声を引き継ぎ、現行の `FullShowcase` で描画した。画面の左は終始同じ全身画角。右は手元が入る上半身を映し、最後の台詞で顔の拡大に切り替える。[採用台本と合成クエリ](../illustration-fullbody-v14-motion-showcase/README.md) · [使用モーション](runtime/sumire-independent-fullbody-v1/motions/full-showcase.motion3.json)

| 時間（秒） | 台詞・動作 |
| --- | --- |
| 0.200〜2.952 | こんにちは、折原すみれです。 |
| 3.102〜6.558 | あいさつでは、顔の横で右手を振ります。 |
| 6.978〜10.829 | 説明するときは、手のひらを上に返します。 |
| 11.249〜14.097 | お礼は、腰からゆっくりおじぎを。 |
| 14.132〜21.380 | 台詞なし。おじぎで頭頂を見せ、正面に戻ってから左右の重心移動を見せる。 |
| 21.547〜25.589 | 顔の向きや、視線、まばたきも見てください。 |

1280×720、24 fps、26.292秒。深い礼から重心移動までの閉口、終盤の左右の顔向きと正面復帰、映像と音声の全尺デコードを確認した。音声は **VOICEVOX:雨晴はう**（ノーマル、話速0.94、音高−0.04、抑揚1.07）。[比較・再利用時の利用条件](LICENSE.md)

## 基準原画

Live2D用に採用済みの[全身v03正面原画](../../v03-full-body-draft/sumire-full-body-front-draft.png)を正面の基準にする。コミット `00ba26b8360f4df97db8f873e648a5063ae91d01`、SHA-256 `e96d07a301a5fcd926b55b4202fdd08fd8bc912d77e9ba3159e754e4ddc1cc5e`。1024×1536 RGBA。顔と衣装は[採用プロフィール](../../../../examples/published/sumire-profile/README.md)および[冬服・室内設定](../../../../series/tameshibu/wardrobe-20261118/README.md)と照合した。

すみれは162 cm。茶色の波打つ肩丈のボブ、茶の瞳、薄い丸眼鏡、白い襟付き長袖、ラベンダーのVネックベスト、紫のリボン、紺のプリーツスカートと膝丈の靴下、茶のローファー。プロフィールの作画指示は約6.7頭身、Live2D用v03の正面投影は約5.8頭身。新規原画は採用済みのv03の投影と体格に合わせる。眼鏡の実寸、最大旋回角、体重は設定資料で未確認。プロフィールのノートとペンは今回の手の動作では持たせない。

動きと追従性の比較基準は公開済みの[全身原画版v14](../illustration-fullbody-v14/README.md)（`a11d9d7422a7f6c094b3da1bf9db8181df1c42a6`）。音声付き比較は[v14公開用の5台詞と合成クエリ](../illustration-fullbody-v14-motion-showcase/README.md)の雨晴はう（ノーマル、話速0.94、音高−0.04、抑揚1.07）を使用する。

## 作画一覧

| 素材 | 原画 | 動かす部位と接地 |
| --- | --- | --- |
| wave | 開始、持ち上げ途中、手振り、戻り | 右肩、ひじ、手首、指。両足の靴底を固定 |
| palm | 開始、回外途中、掌を開く、戻り | 右肩、ひじ、前腕の回外、手首、指。両足で接地 |
| bow | 開始、前傾途中、深い礼、起き上がり | 腰の前傾、首、両肩、両腕、裾。両靴底を固定 |
| weight | 中央、左へ途中、左の決め、右へ途中、右の決め、中央へ戻り | 腰、左右の膝、肩の逆傾斜。荷重側を替え、両足とも床に残す |
| direction | 左端、左中間、正面、右中間、右端、照合用正面 | 襟・首の付け根を基準に、眼鏡、目鼻口、頬、顎、耳、髪を揃える |
| expression | 通常、笑顔、控えめな驚き、ひらめき、真剣、気遣い | 眉、上・下まぶた、白目、虹彩、口を別パーツにする |

開始と戻りの絵を別々に描き、戻り終端は採用済みの正面原画に合わせる。全身の共通床はv03の靴底Y=1487、両靴の中心はX=512を基準とする。角度の絵は視聴者側の左端・左中間・正面・右中間・右端の5方向で、作画上の目安は −25°、−12°、0°、+12°、+25°。顔の方向と表情は新規に描き、既存モデルのメッシュと表情素材は比較資料に使う。分割前に頭頂・靴底・肩・ひじ・手首、袖・髪・裾の対応を確認する。

[画像生成指示](art/generation-prompts.json)

## 初回原画の確認

- 全身18姿勢、顔向き5方向と正面照合1枚、表情6種。画像生成で新たに描いた[元シート6枚](art/sheets/)と[透過の個別原画](art/poses/)を収録した。各シートに共通の縮尺を適用し、全身は靴底の中心、顔は襟元を基準に登録した。[切り出し記録](art/art-register.tsv) · [肩・ひじ・手首・腰・膝と顔の対応点](art/landmarks.tsv) · [左右の靴底](art/shoe-contact.tsv)
- あいさつでは右手を顔の横まで上げる動き、説明では前腕から掌が返る動きを確認した。説明の準備姿勢では右手が腰帯に重なるため、腕の素材を動かす前に隠れる腰帯とベスト端を補う。
- おじぎは同じ縮尺で比較し、画像上端が準備のY=39から深い礼のY=129へ下がった。腰の目視位置はY=614から619へ移り、深い礼で頭頂が見える。起き上がりの右靴底は左より約3 px高いため、接地固定時に調整する。
- 重心移動の腰は、開始X=511に対して左の決めX=558、右の決めX=459。左の決めでは左右の靴底中心の間隔が開始より約30 px広い。腰と膝の位置を動きの参照にし、靴の接地点は正面位置に揃える。左右の入りの差が小さいので、補間時は中間点の間隔を調整する。
- 中間と端の顔向きでは、手前と奥のリム、ブリッジ、見える耳を比較した。正面照合の6枚目は比較用。表情は通常、笑顔、控えめな驚き、ひらめき、真剣、気遣いの6種を採用候補とした。笑顔の閉眼原画では白目と虹彩が隠れている。表情に発話を重ねるには、閉じたまぶたと口形を別々に切り出す工程が必要。

## 分割原本

[あいさつの決め姿勢PSD](source/wave-03-separation.psd) · [手のひらを開く決め姿勢PSD](source/palm-03-separation.psd) · [透過パーツ](source/parts/) · [パーツ座標](verification/part-registration.tsv)

各PSDで、右と左の上腕袖・前腕袖・カフス・手を分け、右の袖付け根に隠れ布を描き足した。両PSDを読み戻し、表示レイヤーの合成RGBAが対応する登録済み原画に全画素一致することを確認した。顔・前髪・眼鏡は、この段階では頭部の1レイヤーにまとまっている。

## リグとランタイム

新規のCubismモデルに、採用済みの正面原画、新規動作原画と補間画像、顔向きの原画、口とまぶたのパーツを登録した。あいさつと説明では、右袖と右手のArtMeshを肩・肘・手首の対応点に沿って連続変形させる。手振りでは `ParamSumireWave` が移動先の手首を軸に手を回す。前傾は新規全身原画と中間画像を使う。重心移動では原画の対応点に合わせて、ひだを含む一枚の全身絵のメッシュを変形させる。足首より下は採用原画の固定メッシュを全キーで共有する。顔は襟を基準に5方向を合わせ、中間位置を加えた。

| パラメータ | 既定値 | 範囲・用途 |
| --- | ---: | --- |
| `ParamSumireGesture` | 0 | 0〜133。0は正面。あいさつ1〜28、説明30〜64、おじぎ66〜103、重心移動105〜133 |
| `ParamSumireWave` | 0 | −1〜+1。あいさつの決め姿勢で手首が回転 |
| `ParamAngleX` | 0 | −25〜+25。顔の左右 |
| `ParamMouthOpenY` | 0 | 0〜1。口の開き。深いおじぎ中は原画の口を保持 |
| `ParamEyeLOpen` / `ParamEyeROpen` | 各1 | 0〜1。正面近傍で独立して開閉 |

[原画とキーの対応](verification/cels.tsv) · [ArtMeshのパーツと設定値](verification/layers.tsv) · [接地点](verification/contacts.json)

ZIPを展開し、`sumire-independent-fullbody-v1` フォルダーをVTube Studioの `Live2DModels` に置く。ホットキー `GreetingWave`、`PresentPalm`、`PoliteBow`、`WeightShift`、`AngleReturn` を単独で、`FullShowcase` を通しで再生できる。

## 再生成

PythonにPillow、NumPy、OpenCVを入れ、FFmpegを利用できる状態で `python register_art.py`、`python register_landmarks.py`、`python separate_art.py` の順に実行する。原画を生成し直す場合は、同じv03を参照にして[画像生成指示](art/generation-prompts.json)を使い、元シートのセル内で対応点と切り出し境界を取り直す。座標は保存したシートに対する目視推定値。

リグは `tools/build_layers.py BUILD/parts` で描画用レイヤーを準備し、`tools/BuildSumireIndependent.java` をCubism Editor 5.3.05のライブラリとJava 17でビルドして、引数 `BUILD/parts BUILD/export` で実行する。Cubismのアプリライブラリとネイティブライブラリはインストール済みのものを使う。続いて `tools/package_model.py BUILD 収録済みWAV` でモデル一式と比較モーションを作る。WAVはv14の公開用5台詞を使用し、重心移動を見せる4.5秒を無音で加えた。公開動画から同じ音声を復元する際は、FFmpegで24 kHzのモノラルPCMに展開できる。

比較は `tools/RenderSumireCore.java` をCubism Core JNIとjson-simpleでビルドし、引数 `ランタイム ディレクトリ 631 motion3.json モデル名` の順で実行する。描画先は新規が `BUILD/new`、v14が `BUILD/old`。モーションはそれぞれ `full-showcase.motion3.json` と `BUILD/v14-comparison.motion3.json`。最後に `tools/audit_comparison.py BUILD` を実行する。

## 手を回し始める途中の指先

比較元は `de7cc7c`。手の回転が始まる区間で、外側の指が曲がり始める間も中央の指の輪郭を少し長く表示するよう、開いた手と握った手が共有する境界を調整した。

Cubism Coreの24 fps描画を固定画角で比較した。手首の位置と回転をそろえて1コマ前との輪郭差を測ると、5.792秒で701→687となり、増加前の686に近づいた。5.750秒は718→718、5.833秒は676→675、5.875秒は593→583、5.917秒は323→320。画面座標での差は5.792秒で2071→2069画素だった。[同じ画角のコマ送り](verification/wave-grip-eased-close-frames.jpg) · [指先と袖口の拡大](verification/wave-grip-eased-close-detail.jpg) · [フレーム別の測定](verification/wave-grip-eased-frames.tsv)

Cubism Coreでは手首の位置と回転が測定範囲で一致し、袖口との接続は手振り84コマと中間値327入力で確認した。手の素材同士の重複は0画素だった。6.250秒で原画の握り込みを使う姿勢と手を緩める区間は比較元と全画素で一致した。靴底は全631コマで比較元と一致し、最終コマは開始時の正面と一致した。SDK 5.0 ZIPの参照は照合済み。[検証結果](verification/wave-grip-eased-check.json)

### VTube Studioでの手振り確認

Windows Steam版VTube Studio 1.35.10で、修正前 `de7cc7c` と修正後 `2efeea5` のSDK 5.0ランタイムを同じ位置と倍率で読み込み、`FullShowcase` を再生した。手振りの入りから、手首を回して握りながら腕を下ろし、約6.83秒で正面の待機姿勢へ戻るまでを確認した。公式APIの測定は修正前375点、修正後372点。待機区間では両版とも `ParamSumireGesture` と `ParamSumireWave` が0に戻った。[測定結果](verification/vts-wave-measurements.json)

5.792〜5.917秒の固定拡大では、手首が回りながら指が順に曲がり、袖口との間に目立つ隙間や二重輪郭は見えなかった。5.792秒の修正前後の差は実機映像では小さい。各ラベルはモーション上の時刻を示し、姿勢パラメータから時刻を推定して最も近い収録コマを並べた。確認範囲はアプリ内のモーション再生で、実カメラ・実マイクへの追従は未確認。比較映像は無音。[実機の前後比較動画](preview/vts-wave-before-after.mp4) · [指先と袖口のコマ送り](verification/vts-wave-close-frames.jpg) · [手振りから待機までの全身コマ送り](verification/vts-wave-fullbody-frames.jpg)

## 握り込み始めの指先を再調整（前回）

比較元は `0999849`。手を回し始める段階から、開いた手と握った手が共有する表示境界に傾きを付けた。手首の軌道と回転、袖口、モーションの入力曲線は引き継いだ。Cubism Coreの24 fps描画で手首の位置と回転をそろえ、1コマ前との輪郭差を比較した。

| 時刻 | 修正前 | 修正後 |
| --- | ---: | ---: |
| 5.792秒 | 686 | 701 |
| 5.833秒 | 676 | 676 |
| 5.875秒 | 690 | 593 |
| 5.917秒 | 401 | 323 |
| 5.958秒 | 358 | 348 |

表の値は形が変化したサンプル数。5.875秒と5.917秒の輪郭差は減り、5.792秒には小さな増加があった。画面座標での差は5.875秒が1783→1770画素、5.917秒が1881→1900画素だった。[同じ画角のコマ送り](verification/wave-grip-balanced-close-frames.jpg) · [指先と袖口の拡大](verification/wave-grip-balanced-close-detail.jpg) · [フレーム別の測定](verification/wave-grip-balanced-frames.tsv)

全631コマで靴底は比較元と一致し、終了時の正面は開始時と全画素で一致した。6.250秒の原画の握り込みと、手を緩める区間の描画も一致した。手振り84コマと中間値327入力で、手の素材同士の重複は0画素、袖口との重なりは最小59画素。SDK 5.0 ZIPの参照を照合済み。この修正のVTube Studio実機再生は未確認。[検証結果](verification/wave-grip-balanced-check.json)

## 手を回しながら握り込む途中の指先（前回）

比較元は `11d3833`。手を回しながら閉じる途中で、開いた手から握った手の原画へ移る境界の速度と傾きを調整した。Cubism Coreの24 fps描画で変化したのは5.833〜6.042秒の6コマ。手首の位置と回転は測定した範囲で一致し、原画の握り込みを使う6.250秒と、手を緩めて待機に戻る区間も全画素で一致した。

手首の位置と回転をそろえ、1コマ前から変化した手の輪郭領域のサンプル数を比較した。5.917秒で514→401、5.958秒で487→358。直前の5.875秒では660→690。5.833〜6.083秒の合計は3322→3062だった。[同じ画角のコマ送り](verification/wave-grip-tip-close-frames.jpg) · [指先と袖口の拡大](verification/wave-grip-tip-close-detail.jpg) · [コマごとの測定](verification/wave-grip-tip-frames.tsv)

手振り84コマと中間値327入力で、手の素材同士の重複は0画素、袖口との重なりは最小59画素だった。全631コマで靴底部分は比較元と全画素一致し、終了時は開始時の正面と一致した。SDK 5.0 ZIP内の参照を照合した。この修正のVTube Studio実機再生は未確認。[検証結果](verification/wave-grip-tip-check.json)

## 握り込みと手を緩めるときの指先の補間

比較元は `46da3bc`。5.917秒付近では、指を先にすぼめ、握った手の原画へ移る境界に傾きを付けて、複数の指先が一斉に切り替わるのを抑えた。6.625〜6.667秒では、緩めた手の指先を短い形から伸ばしながら、手首側から表示する範囲を広げた。動作の入力曲線は引き継ぎ、原画の握り込みを使う6.250秒の描画は修正前と全画素で一致した。

同じ固定画角で24 fpsの隣接コマを比較した。手の移動を整数画素の平行移動で合わせた後、外形の差は5.917秒で755→653画素、6.625秒で309→172画素、6.667秒で622→193画素。握り込みの区間全体では最大値が993→992画素で、手の回転に伴う形の差は残る。緩める区間の最大値は622→320画素。[握り込みのコマ送り](verification/wave-grip-close-frames.jpg) · [緩めて待機に戻るコマ送り](verification/wave-grip-release-frames.jpg) · [フレーム別の測定](verification/wave-grip-transition-frames.tsv)

Cubism Coreで手振りの84コマと姿勢の中間値・手首回転を含む327入力を確認した。アルファ値64以上で異なる手の重複は0画素、袖口との重なりは最小59画素。指定区間で手本体から離れた領域は最大1画素だった。全631コマで靴底が固定され、最終コマは開始の正面と全画素で一致した。SDK 5.0 ZIPの参照は照合済み。この版のVTube Studio実機再生は未確認。[検証要約](verification/wave-grip-transitions-check.json)

## 手振りで腕を下ろすときの握り込み（前回）

比較元は `6b8a96a`。腕を下ろす姿勢の原画 `wave-04` から、曲げた指と掌の重なりを含む右手を切り出した。開いた手から握った手へ移り、最後は採用正面原画で力を抜いた手に戻る。肩・肘・手首が通る位置と通しモーションの入力は引き継いだ。

手の絵を重ねて半透明にする工程を、境界を共有するクリッピングに変更した。閉じるときは指先側から、力を抜くときは手首側から表示を切り替える。これにより、長い指先だけが途中で浮く形を避ける。[クリッピングの対応](verification/clipping.tsv)

比較映像は手振り区間を同じ全身画角で切り出し、左が対応する原画、中央が修正前、右が修正後。原画は姿勢キーに合わせて切り替える。拡大画像は3列とも同じ範囲。[3画面比較](preview/sumire-wave-grip-original-before-after.mp4) · [拡大比較](verification/wave-grip-original-before-after.jpg)

6.250秒では `wave-04` から切り出した握りだけが表示され、6.792秒では正面の力を抜いた手に戻った。Cubism Coreで手振り84コマと、姿勢値1〜28を0.25刻みで手首回転−1・0・+1と組み合わせた327入力を検証した。アルファ値64以上の画素で、異なる手の重複はなく、袖口との重なりは全入力で維持された。手の本体から離れた領域の最大は2画素だった。全631コマの靴底は固定され、最終コマは開始の正面と全画素で一致した。SDK 5.0 ZIPの参照は照合済み。この版のVTube Studio実機再生は未確認。[測定要約](verification/wave-grip-check.json) · [フレームと中間値の測定](verification/wave-grip-inputs.tsv)

## 手首と指先の修正（前回）

比較元は `06c8bc7`。手振りの決め姿勢で、肌色による手の抽出から指先の明るい部分が外れていた。原画の指先のアルファを残し、袖口との境界に沿って手を切り出し直した。上げ下げの途中は、各指の付け根から先にかけて曲げ量を配分し、原画のように指をすぼめる形へ近づけた。一枚の手のメッシュで補間するため、原画の強い握り込みや指が重なる線には差が残る。

掌返しでは手首の肌を袖口の下まで延長し、手の向きが変わっても袖口との重なりを保つようにした。手振り・掌返しの姿勢キーと通しモーションの曲線は引き継いだ。

比較映像は同じ全身画角・24 fps・雨晴はう（ノーマル）の同一AAC音声。左が修正前、右が修正後。再測定は修正前後のCore描画を `tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --wrist-fingers` に渡す。[音声付き比較](preview/sumire-wrist-fingers-before-after-voiced.mp4) · [原画を含む手の拡大](verification/wrist-fingers-original-comparison.jpg)

手振りの切り出し画像で、アルファ値166超の指先の上端は制作座標でY=220から203 pxに戻った。手振りと掌返しの手のメッシュで、姿勢キーにおける着色部の三角形の反転は検出されなかった。アルファ値64以上の手首と袖口の重なりがゼロの入力は、通し174コマで5→0、中間値と手首回転を含む464入力で8→0。464入力すべてで袖と手はそれぞれ一枚ずつ不透明だった。靴底の検査範囲は全631コマで固定され、最後のコマは開始時の正面と全画素で一致した。SDK 5.0 ZIPの参照を照合済み。この版のVTube Studio実機再生は未確認。[手首の重なり測定](verification/wrist-fingers-contact.tsv) · [通しの測定](verification/wrist-fingers-results.json)

## 手振り・掌返しの連続変形と中間値の二重表示（前回）

比較元は `e8e642b`。手振り3.958秒・6.000秒と掌返し10.083秒の前後では、袖・手に使う絵が別の原画へ切り替わっていた。姿勢パラメータの中間値では、隣り合う絵がそれぞれ約49.5%の不透明度で重なっていた。

右袖は採用正面の塗りを連続した一枚のメッシュへ写し、肩・肘・手首で曲がるようにした。手は動作ごとに決め姿勢の一枚を使い、手首の移動・回転と手幅の変形を連動させた。手を下ろす区間では、修正前より指を開いた形に見える。手振り・掌返しの姿勢値のみ、通しモーションと個別モーションで連続補間するようにした。おじぎ・重心移動・顔向き・まばたき・口パクの入力は引き継いだ。

指定の時刻と各直前コマを、同じ全身画角の腕周辺で比較した。RGBのいずれかが20階調を超えて変わった画素は3.958秒で7,408→3,606、6.000秒で7,998→3,362、10.083秒で7,916→3,874。手振り範囲1〜28と掌返し範囲30〜64を0.25刻みで、手振りは手首の−1・0・+1を合わせた464入力で調べ、袖と手がそれぞれ一枚ずつ不透明で表示されることを確認した。旧版で二重表示を再現した8.5・18.5・43.5・54.5も比較した。[指定フレームの測定](verification/arm-continuity-requested-frames.tsv) · [中間値の拡大比較](verification/arm-continuity-intermediate.jpg)

全631コマで靴底の検査範囲は画素単位で一致し、最終コマは開始の正面と全画素で一致。比較映像は左が修正前、右が修正後で、前回と同じ全身画角、24 fps、雨晴はう（ノーマル）の同一AAC音声。SDK 5.0 ZIPの参照ファイルを照合した。この版のVTube Studio実機再生は未確認。再測定は `tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --arm-continuity` で行う。[音声付き比較](preview/sumire-arm-continuity-before-after-voiced.mp4) · [時刻別の拡大比較](verification/arm-continuity-before-after.jpg)

## 手の動作中の腕の輪郭と、おじぎ・重心移動時の裾（前回）

比較元は `f0f6eda`。手振り・掌返しの途中で、位置の離れた袖の輪郭を混ぜると袖が細くなり、手や袖の線が離れて見えた。肩・肘・手首を基準に、上腕袖と前腕袖を別々に移動させ、肘で重ねて接続するようにした。手と袖口は同じ手首座標を基準にした。決め姿勢の原画と手振りの手首キーは引き継いだ。

おじぎでは腰帯を腰と連動させ、スカートの下端は正面の高さを保つように変形させた。重心移動では腰の横移動を残し、裾の近くで上下方向の変形を抑えた。

比較映像の左は修正前、右は修正後。24 fpsの固定全身画角、雨晴はう（ノーマル）の同一AAC音声で比較した。再測定は両版を同じCore設定で描画し、`tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --arm-hem` を実行する。[音声付き比較](preview/sumire-arm-hem-before-after-voiced.mp4) · [拡大比較](verification/arm-hem-before-after.jpg)

手振り・掌返しの腕画像59段階を単独で表示し、アルファ値96超で接続を調べた。1,000画素以上の別れた腕の領域が、修正前は手振りのキー19と25にあり、修正後は0段階だった。拡大では肘の折り目に短い切り替わりが残る。[腕の単独比較](verification/arm-hem-sleeve-parts.jpg)

画面下方向を正とする裾のY座標は、待機時に画面左・中央・画面右の順で526・535・525 px。深い礼の15.458秒は514・524・513から526・532・524 pxになった。重心移動の20.250秒では左右が518・519から526・525 pxになった。隣接コマの輪郭線の最大変化量は手振りと掌返しで増えた箇所があり、袖の形が切り替わる瞬間には差が残る。[裾の高さ](verification/arm-hem-height.tsv) · [輪郭の測定](verification/arm-hem-results.json)

両靴底の検査範囲は全631コマで一致し、最終コマは開始の正面と全画素で一致した。15秒前後で以前に修正した両手外側の布片は再検出されなかった。重心移動は111点でメッシュの反転なし。通しモーションの曲線は同一で、SDK 5.0 ZIPは参照ファイルを照合した。この版のVTube Studio実機再生は未確認。

## おじぎで両手の外側に出る布片の修正（前回）

比較元は `5bc7da2`。15秒付近では、手と袖口の切り出しに原画のスカートの縁が入り、前腕の背後にも元のひだが残っていた。手・袖口の切り出しを肌と袖の塗りに合わせ直し、腰の左右ではスカートの外形を専用レイヤーから表示するように調整した。重ね合わせのあとで、前腕の外側に離れて残る小さな布片も除いた。本来のスカートの輪郭と足の描画に使うパーツは引き継いだ。

14.55〜15.84秒を左右に分けて比較した。比較映像は前回と同じ全身画角・24 fps・雨晴はう（ノーマル）の同一AAC音声。左が修正前、右が修正後。再測定は比較元と修正後のCore描画を `tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --bow-hand-edge` に渡す。[音声付き比較](preview/sumire-bow-hand-edge-before-after-voiced.mp4) · [比較静止画](verification/bow-hand-edge-before-after.jpg) · [フレーム別の値](verification/bow-hand-edge-frames.tsv)

14.958、15.000、15.167、15.417秒の4コマで、両手の外側の検査範囲にあった独立した布片は各コマ2個から0個になった。全631コマで両靴底の検査範囲は開始時と一致し、最後は開始時の正面と全画素一致した。通しモーションの曲線は同一。SDK 5.0 ZIPは参照ファイルを照合した。この版のVTube Studio実機再生は未確認。[測定要約](verification/bow-hand-edge-results.json)

## 手を動かすときの右袖と、重心移動時のスカートの修正（前回）

比較元は `753b87a`。手振り・掌返しの固定胴体 `ArmActionTorso` と動く右袖の切り分けを、肩の縫い目から脇下の透過部分に沿って調整した。元の袖の外周と離れた点を固定胴体から除いた。

重心移動は6枚の原画の肩・腰・膝などの位置に沿って、一枚の絵の頂点を動かす方式に変更した。スカートのひだと裾は同じ絵にあり、同じメッシュ上で動く。発話用の口も同じ変形に追従する。靴底のメッシュ、既存のパラメータIDと通しモーションの曲線はそのまま使った。

再測定は比較元と修正後を同じCubism Core設定で書き出し、`tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --sleeve-skirt` を実行する。比較は前回と同じ全身画角、24 fps、雨晴はう（ノーマル）の同一AAC音声を使用。左が修正前、右が修正後。[音声付き比較](preview/sumire-sleeve-skirt-before-after-voiced.mp4) · [比較静止画](verification/sleeve-skirt-before-after.jpg)

4.917秒・5.500秒・9.333秒の胴体単独表示では、脇下の袖残りを調べた範囲で背景と異なる画素が131→0となった。重心移動の `ParamSumireGesture` を105.25〜132.75の0.25刻みで直接入力した111点で、`WeightBody` 一枚が不透明で表示され、1,800三角形に反転や潰れがなかった。旧版で横帯と二重の裾が出た105.5と117.5も拡大比較した。全631コマで両靴底の検査範囲は画素単位で固定され、最終コマは開始の正面と全画素で一致した。SDK 5.0 ZIPの参照を照合済み。VTube Studio実機での再生は未確認。[袖のレイヤー比較](verification/sleeve-isolation.jpg) · [スカートの中間値比較](verification/skirt-isolation.jpg) · [入力と描画の測定](verification/sleeve-skirt-isolation.json)

## おじぎの右手・裾と脚の再調整（前回）

比較元は `2a8f260`。16.6秒付近では、右手と裾が重なった姿勢と離れた姿勢を一枚の画像として補間していたため、手の陰影と裾の色が太もも側に短くにじんでいた。16秒付近では、靴底の位置が一定でも、姿勢ごとに異なる脚の絵を補間することで膝の輪郭と靴下の上端が揺れていた。

原画から手と袖口を切り分け、手首の対応点を通して、独立した裾と脚の手前に重ねた。手の色は基準正面に合わせ、指の線は原画から引き継いだ。脚は採用正面原画の太ももと靴下を共通にし、裾の下に隠れる部分まで延長した。膝の移動は原画の座標を参照し、最大で左右7 px、上下5 px（768×1152の制作座標）に抑え、足首に向かって移動量がゼロになるようにした。既存の通しモーションは同じ曲線を使用した。

再測定は比較元と修正後を同じCore設定で書き出し、`tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --bow-contact` を実行する。24 fpsの固定全身画角で、左が修正前、右が修正後。雨晴はう（ノーマル）の音声は前回のAACと同一。[音声付き比較](preview/sumire-bow-contact-before-after-voiced.mp4) · [フレーム別輪郭測定](verification/bow-contact-frames.tsv) · [測定要約](verification/bow-contact-results.json)

Cubism Coreの拡大確認で、16.58秒付近にあった右手と裾の間の白っぽいにじみが消えた。16.29〜16.92秒の右手と裾では、隣接フレーム間の外形変化の最大値が4,289→2,438画素だった。裾から手が離れる際の指の向きには短い切り替わりが残る。[拡大比較](verification/bow-contact-before-after.jpg)

15.55〜17.04秒の35コマで、脚の幅が隣接コマ間で変わった最大値は16→2 px、靴下上端の一コマの上下移動は4→1 px。起き上がり区間全体での靴下上端の高さの変動幅は右10→4 px、左11→4 px。両靴底の検査範囲は全631コマで変化せず、4動作からの待機復帰を確認した。通しの開始と終了は正面の全画素が一致した。SDK 5.0 ZIPはモデルが参照する18ファイルをランタイムと照合した。この版のVTube Studio実機再生は未確認。[脚の座標と靴下上端](verification/bow-contact-legs.tsv)

## 掌返しの入りと、おじぎの起き上がりの再調整（前回）

比較元は指先・袖・髪を修正した `abe8b74`。掌返しの入りでは、右腕を腰の前に運ぶ区間に時間と中間コマを配分した。おじぎは深い礼を保つ時間を調整して起き上がりの補間を増やした。起き上がりの外周は連続して補間し、髪・顔・袖の線がずれる箇所は局所的に片方の原画を優先した。襟元から手首・裾へ段階的に切り替え、全身の原画が同じコマで入れ替わるのを抑えた。全身の動作画像は101から122段階に増やした。

比較は左が修正前、右が修正後。24 fps、全631フレーム、頭頂から靴まで入る固定画角で、前回と同じ雨晴はうのAAC音声をそのまま使った。[音声付き比較](preview/sumire-palm-and-bow-before-after-voiced.mp4) · [拡大比較](verification/transition-round2-before-after.jpg) · [フレーム別測定](verification/transition-round2-frames.tsv)

Cubism Coreの全631フレームで両靴の検査範囲が開始時の画素と一致した。4動作の後に胴が待機位置に戻り、顔の左右往復後は最終フレームが開始時の正面と全画素で一致した。通しモーションの変更は `ParamSumireGesture` の曲線だけで、口の開き・まばたき・顔向きの曲線は同一。SDK 5.0 ZIPは全参照を展開してランタイムと照合した。この再調整後のVTube Studioでの再生、実カメラ・実マイクは未確認。[測定要約](verification/transition-round2-results.json)

隣接コマで外形が変わった最大画素数は、掌返しの入り（7.28〜8.80秒）で6,030→4,400、おじぎの起き上がり（15.55〜17.04秒）で18,769→14,063。輪郭線付近の変化の90パーセンタイルは、それぞれ5,894→5,302、47,266→38,704画素だった。動くコマが増えたため、比較区間の平均変化量は増えた。起き上がりの16.6秒付近では、拡大すると右手と裾の近くに短い濃淡の変化が残る。

再測定するには、比較元 `abe8b74` と修正後を同じCore設定で631フレームずつ書き出し、`tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー --repeat` を実行する。

## 指先・袖・髪の補間修正（前回）

修正前は `2ce203f`。掌返しの入りで指先の一部が消え、礼から起き上がる途中で袖が二重に見えた。顔が中間角度を通ると、髪の輪郭や眼鏡が短く薄くなる区間があった。肩・ひじ・手首・掌・指先、頭頂と髪の外形、顔の対応点を合わせてから中間画像を作った。手首と指が大きく移動する区間では原画の対応点で先に移動させ、画像同士の残りのずれだけを補間で整えた。顔の切り替えは、次の絵が重なる間も下の髪を表示し、両方が半透明になる箇所を減らした。

手振りと掌返しは右腕を胴から分け、肩位置を固定した。袖は関節に合わせて補間し、指の形が変わる区間では、どちらか一方の手の原画を手首に載せて回転させた。ベストと裾はポーズ間の腕補間から外し、手が腰帯に重なる箇所で背後の衣装が引きずられないようにした。おじぎの起き上がりでは、位置合わせ後も線が重なる箇所について片方の原画の線を優先した。

全身補間は84から101段階、顔向きの表示キーは9から17段階に増やした。両靴のレイヤーと正面原画を引き継いだ。比較動画では左が修正前、右が修正後。全身画角・26.29秒の尺を維持し、承認済みの雨晴はうの音声を再符号化せずに使用した。[比較動画](preview/sumire-contour-before-after-voiced.mp4) · [フレーム別測定](verification/contour-frames.tsv)

24 fpsの全631フレームで、修正前後の靴の画素は一致した。4動作の戻りで胴が待機位置に戻り、通しの最終フレームは開始時の正面に全画素で一致した。隣接コマで輪郭付近の変化が大きい側の目安となる90パーセンタイルは、掌返しの戻りで10,940→4,575画素、右向きから正面への戻りで17,919→6,840画素に減った。掌返しの入りでは同じ値が5,227→5,915画素に増え、手の位置が切り替わる短い変化が残る。礼の起き上がりも、袖の前後関係が大きく変わる区間に輪郭変化が残る。[拡大比較](verification/contour-before-after.jpg) · [測定要約](verification/contour-results.json)

Windows Steam版VTube Studio 1.35.10で修正版ZIPを展開して再生した。公式APIの248測定点で4動作と顔X±25°を確認し、終了後の12点で動作・顔X・手首・口の開きが0だった。[修正版の実機測定](verification/vts-contour-showcase.csv) · [実機測定要約](verification/vts-contour-showcase.json)

再測定するには、修正前コミット `2ce203f` のランタイムと通しモーションを同じCore描画設定で631フレーム書き出し、修正後のランタイムと通しモーションでも同様に書き出す。 `tools/audit_contours.py 修正前のフレームフォルダー 修正後のフレームフォルダー` で前後比較と拡大画像を再生成する。

## v14との比較記録（補間修正前）

左がv14、右が本版。24 fpsの同一全身画角で、手振り、掌返し、深い礼、左右の重心移動、顔の左右往復を比較した。重心移動の区間ではv14の従来の胴体Z傾き（±4）を使用した。両版の顔向きには同じ−25°〜+25°の入力を入れた。音声は画面全体に共通。おじぎは発話後に入る。

Cubism Coreで描画した631フレームすべてで、両靴の検査範囲は開始時と画素単位で一致した。最終フレームは開始時の正面と全画素で一致した。深い礼では全身画角における髪の上端がY=26からY=81に下がり、頭頂が見えた。発話を含めて26.29秒のMP4を全尺デコードした。[比較静止画](verification/core-comparison-stills.jpg) · [Cubism Core測定](verification/core-results.json) · [フレーム別測定](verification/core-frames.tsv)

Windows Steam版VTube Studio 1.35.10で最終ZIPを展開してSDK 5.0ランタイムを読み込み、公式APIで通しモーションを再生した。250点を取り、4動作の原画番号と顔Xの−25°、+25°を測定した。再生後の11点で動作・顔X・手首・口の開きが0に戻った。再試写でスカートとすねの分割境界が見える箇所を確認し、レイヤー境界に重なりを加えた最終版を再読み込みした。[実機測定CSV](verification/vts-full-showcase.csv) · [測定要約](verification/vts-full-showcase.json)

原画の切り替えと補間が大きい箇所には、袖・髪・指先に短い輪郭変化が残る。視線と眉の独立追従、斜め方向の独立まばたき、Cubism Viewerの再生、実カメラ・実マイクは今回の検証範囲外。編集データはCubism Editor 5.3.05ライブラリで作成し、再読み込みしてSDK 5.0で書き出した。

『ためし部』折原すみれ © こまいろ日和／校内くらし試作部。[出典と利用条件](../illustration-fullbody-v14/LICENSE.md)

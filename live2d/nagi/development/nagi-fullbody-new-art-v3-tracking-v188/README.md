# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v188

[目の拡大比較・1/4倍速](preview/eyes-alpha45.mp4) ／ [等速比較](preview/turn-alpha45.mp4) ／ [代表10コマ](preview/eyes.png) ／ [全97コマ](preview/face-audit/index.html) ／ [単体](preview/turn-v188.mp4) ／ [音声付き全6モーション](preview/continuity-v188-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v188-VTS.zip)

## 顔の左右往復

[v187](../nagi-fullbody-new-art-v3-tracking-v187/README.md)を基に、[VR alpha45の鼻の移動幅を合わせた追従維持版](../nagi-fullbody-new-art-v3-tracking-v186/preview/alpha45/README.md)の目を参考にした。比較画像の左からv187、v188、VR。左右の呼び方は画面基準。30 fps、F0〜96は通しF398〜494に対応。

- 上まぶたは外側へ向かって厚みを加え、両端で線を細くした。下まぶたは虹彩下の丸みを弱め、目尻へ向けて持ち上げた。横向きの奥の目は横幅を縮めながら縦幅を保つ。
- 閉眼時は目頭側を低くし、目尻側が上がる一続きの線に変更。開閉中も同じ上まぶたを動かす。F49（1.633秒）とF93（3.100秒）で細く残っていた白目を抑えた。
- まばたきのある通し版では、末尾の閉眼から開くF495〜497にも新しい輪郭を適用。[切り替わりの拡大](preview/transition.png)で確認できる。F498から通常の目に戻す。単体版は従来どおり開眼のまま左右を往復する。モデルの追加パラメータ ParamNagiLidStyle は通常0、対象時1。

## 確認範囲

Cubism Coreで単体97コマと通し567コマを確認。通しF398〜497以外の467コマは前版と画素一致。顔の左右往復で変更した描画範囲は目の周辺。単体の始終は一致。VTube Studio実機、カメラ、任意の表情の組み合わせは未確認。

- [虹彩中心](preview/iris.csv)は両目の虹彩メッシュ中央の頂点を直接取得。v187との高さの差は単体最大0.00018 px未満、通しの該当区間で最大0.00035 px未満。まばたき中の非表示部分を含む。比較は2倍拡大時の単位。まぶたに覆われる範囲が変わるため、開眼84コマの見えている虹彩色領域の重心は通しで最大1.583 px変わる。顔の画像照合による推定位置も輪郭の影響を受ける。
- [閉眼時の暗線](preview/closed.csv)はF46〜48とF94〜96を左右別に測定。目の暗線の中央から幅の19〜38％離れた内側と外側で平均高さを比較。目尻側の上がり幅は平均でv187が0.95 px、v188が5.35 px、VRが4.08 px。v188の傾斜はVRよりやや大きい。v188の全12例で縦に走査した線が1本に収まった。
- 単体・通しとも鼻の線は全97コマで1成分。F63〜68とF80〜84で顎先のX、Yはv187と一致。ZIPの内容、参照ファイル、動画のコマ数、全編の音声同期を検査。

[前後比較](preview/v187-v188-turn-continuity.mp4) ／ [顔の測定値](preview/face-audit/face.csv) ／ [画像比較集計](preview/summary.json) ／ [差分範囲](preview/verification.json) ／ [通し検証](preview/continuity-check.json)

## 再作成

v187の編集作業先を保持し、v186のalpha45/followとv183の比較用データを使用。v187、v188の作業先の順にsource/prepare.pyへ渡し、v114のbuild.ps1でv188を書き出す。Cubism CoreのJavaライブラリを指定し、source/IrisHeight.javaをJava 17でv188作業先へコンパイル。上記2引数にCubismアプリのフォルダーを追加してsource/verify.pyを実行。2引数でpreview/face-audit/audit.py、source/eyes.py、source/compare.ps1を実行。source/check.pyにはv188、v187の順で渡す。source/continuity.pyには通しRGBと採用音声を指定。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

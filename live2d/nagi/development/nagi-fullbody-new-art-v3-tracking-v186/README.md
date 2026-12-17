# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v186

[前後とVRの半速比較](preview/v185-v186-alpha44.mp4) ／ [等速比較](preview/v185-v186-turn-continuity.mp4) ／ [単体比較](preview/v185-v186-turn.mp4) ／ [全6モーション](preview/continuity-v186-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v186-VTS.zip)

[1コマずつ比較](preview/face-audit/index.html) ／ [耳と輪郭の1/4倍速比較](preview/face-audit/face-ears.mp4) ／ [代表8コマ](preview/comparison.jpg) ／ [耳](preview/face-audit/ears.csv) ／ [顔](preview/face-audit/face.csv) ／ [頬](preview/face-audit/cheek.csv) ／ [下顎](preview/face-audit/jaw.csv)

## 顔の左右往復

[v185の検証](../nagi-fullbody-new-art-v3-tracking-v185/preview/face-audit/ears/README.md)で挙げた4点を調整。時刻は30 fpsの区間内、F0は通しF398。画面の左右で表記。数値は640×960の顔を2倍に拡大した座標。基準は[VR alpha44の鼻の移動幅を合わせた版](../nagi-fullbody-new-art-v3-tracking-v183/preview/nagi-vr/README.md)。横髪の動きは評価外。

- 耳の外縁の平均絶対差は画面右で18.54→6.19 px、画面左で10.02→2.98 px。2.000→2.033秒、2.800→2.833秒の移動幅は7、8 pxから各2 px、3.033→3.067秒は5→3 px。見えている肌の外縁をF0〜47は画面右、F48〜96は画面左で計測。耳の露出と造形の差も含む。
- 目から顎先までの56%の高さで、0.400秒、1.200秒の左頬の外向きの差は8.0、7.3 pxから0.0、0.3 px。2.000秒、2.800秒、2.833秒の右頬の絶対差は9.3、10.3、12.0 pxから0.7、0.3、1.0 px。一方、0.800秒の左頬は左3.7 pxに変わり、v185の右1.3 pxより差が増えた。
- 0.500→0.533秒の顎先の移動幅は6→2.5 px、1.800→1.833秒は5→3 px。1.367→1.400秒の下顎幅の変化は5→1 px。幅は目から顎までの76%の高さ。
- 3.100→3.133秒の口と顎先は左2、5 pxから左1.5、2.5 pxに調整。口と顎先を部分的に下げた。原画の短い顎と待機への接続を残し、VRとの高さの平均絶対差は口5.97→4.68 px、顎先10.34→9.40 px。

## 検証範囲

[計測集計](preview/summary.json) ／ [Cubism Core描画差分](preview/verification.json) ／ [通し映像と音声](preview/continuity-check.json)

単体97コマと通し567コマを確認。F63〜68とF80〜84で顎先のX・Yは両方ともv185と一致。目の高さと鼻の線の制御を維持。両映像の各97コマで鼻先の暗線は1成分。通しの開眼84コマで目の画像照合による推定高さの差は左最大0.49、右最大0.06 px。両目の虹彩色領域の重心変化は同じ84コマで単体最大0.065、通し最大0.050 px。単体の始終は一致。通しF399〜493以外はv185と完全一致。参照とZIPの全ファイル、動画のフレーム数と音声同期を検証。

追加の変形を収めるため、30 fpsの確認モーションで選択されない顔向きの前髪だけメッシュの縦分割を8から4に削減。フレーム間の任意角度、VTube Studio実機、実カメラは未確認。

再作成は[v185](../nagi-fullbody-new-art-v3-tracking-v185/README.md)の手順でv185を基にv186を作成。v183のVR作業先を保持。preview/face-audit/audit.py の引数はv183、v186作業先。source/reference.py はその後にv185作業先を追加。source/check.py はv186、v185作業先の順。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

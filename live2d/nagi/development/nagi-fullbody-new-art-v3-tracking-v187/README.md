# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v187

[横髪を含む3者比較](preview/turn-alpha45.mp4) ／ [顔と目の全97コマ](preview/face-audit/index.html) ／ [目の代表10コマ](preview/eyes.png) ／ [耳と顔の輪郭を1/4倍速で比較](preview/face-audit/face.mp4) ／ [単体](preview/turn-v187.mp4) ／ [音声付き全6モーション](preview/continuity-v187-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v187-VTS.zip)

## 顔の左右往復

[前版のVR alpha45比較](../nagi-fullbody-new-art-v3-tracking-v186/preview/alpha45/README.md)の鼻の移動幅を合わせた追従維持版を使用。左右は画面基準。30 fpsのF0〜96で、通しではF398〜494。距離は640×800の拡大比較上のpx。Live2Dは通し映像から切り出した。

1. こめかみ側の髪を支点に、顎下から襟元へつながる左右の毛束を独立させた。正面時の塗りから分離し、背後の襟と服を補った。顔の向きに応じて左右で移動幅を変えた。
2. 胸元と毛先はalpha45の各高さの軌跡に沿わせた。左右97コマずつの正面からの水平移動量について、VRとの平均絶対差は襟元16.51→6.38、胸元11.19→1.90、毛先付近6.00→0.68。髪の太さは原画に合わせた。[比較画像](preview/locks.jpg) ／ [測定値](preview/locks.csv)
3. F24の左頬とF79の右頬を調整。目から顎までの56〜65％で外縁の平均水平差は左−3.87→−0.07、右−4.67→−3.47。左下顎の76％位置はF63〜68で305,305,305,307,307,310、F77〜84で309,307,305,305,305,305,304,304。折り返しと逆向きに戻る動きを抑えた。[頬](preview/face-audit/cheek.csv) ／ [下顎](preview/face-audit/jaw.csv)
4. 待機復帰に向けて横髪を正面へ戻し、F90〜96で左耳外縁の移動を1コマ最大3→2に抑えた。下顎幅はF93で79→81。最終コマの左耳はVRより9右、下顎はVRより細い。待機原画を保持したため、この形状差は残る。[耳](preview/face-audit/ears.csv) ／ [顔](preview/face-audit/face.csv)

## 目の輪郭の比較

目の形状は変更していない。開眼時のF0、F24、F72で、v187の上縁は目尻まで細く、alpha45は外側が太く上に伸びる。下縁はv187が虹彩の下で丸く、alpha45は中央が比較的平らで外側から目尻に向かって持ち上がる。横向きで奥の目が小さくなると、v187は縦にも浅くなる。F47〜48とF94の閉眼ではv187は中央の下がる細い弧、VRは目尻が上がるくさび形。F49とF93ではv187の白目が細く見える。拡大画像での目視比較で、輪郭線そのものの座標測定は行っていない。

## 確認範囲

Cubism Coreで単体97コマと通し567コマを確認。F63〜68とF80〜84で顎先のX・Yは両映像ともv186に一致。鼻の線は両映像とも97コマすべてで1成分。目の制御は維持。開眼84コマの虹彩色領域の重心Yの差は単体最大0.057、通し0。通しの目周辺の画像照合による推定Y差は最大0.17。単体の最初と最後は一致し、通しF399〜493以外は前版と画素一致。ZIPの内容と参照先、比較動画のコマ数と通し音声同期を検査。実機、実カメラ、任意の角度での追従は未確認。

[前後比較](preview/v186-v187-turn-continuity.mp4) ／ [検証記録](preview/verification.json) ／ [計測集計](preview/summary.json) ／ [音声同期](preview/continuity-check.json)

再作成にはv186の編集作業先と単体・通しの描画データ、alpha45/follow、v183の比較用データを使用。v186とv187の作業先を順に指定してsource/prepare.py、v114のbuild.ps1でv187を書き出し、同じ2引数にCubismアプリのフォルダーを加えてsource/verify.pyを実行。2引数でpreview/face-audit/audit.py、source/hair_eyes.py、source/compare.ps1を実行。source/check.pyのみv187、v186の順。source/continuity.pyには通しRGBと採用音声を指定。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

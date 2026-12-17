# 瀬尾凪 全身原画v3 フェーズ2.5 開発版 v189

[原画と全97コマを比較](preview/turn-audit/index.html) ／ [原画・v189・v188を並べた動画](preview/turn-audit/art.mp4) ／ [まばたきと開眼の比較](preview/turn-audit/blink.jpg) ／ [原画比較の詳細](preview/turn-audit/README.md)

[VR alpha45とのコマ送り](preview/alpha45-review/index.html) ／ [VRとの測定点付き動画](preview/alpha45-review/review.mp4) ／ [目の拡大比較](preview/eyes-alpha45.mp4) ／ [単体](preview/turn-v189.mp4) ／ [全6モーション](preview/continuity-v189-ritsu.mp4) ／ [VTube Studio用ZIP](nagi-fullbody-new-art-v3-tracking-v189-VTS.zip)

## 顔の左右往復

[v188での比較](../nagi-fullbody-new-art-v3-tracking-v188/preview/alpha45-review/README.md)と同じVR alpha45の鼻の振れ幅を合わせた追従維持版を使用。30 fpsで通しF398〜494が区間F0〜96。左右は画面基準。単位は2倍拡大した比較画像のpx。

1. 目の中心を維持して、正面に近づくほど外側に幅を足した。上まぶたの弧を弱め、下側を深くした。開眼84コマで上まぶたの暗線幅のVRとの平均絶対差は4.41→3.29、縦の開きは2.70→1.46。正面F0の幅は左48、右47で、VRの左右56より狭い。線が髪と重なる部分は推定値。
2. 閉眼時の目尻の傾きを緩め、外側の線を太くした。完全閉眼6コマの左右平均で、目頭側に対する目尻側の上がりは5.35→4.64。VRは4.08。[閉眼計測](preview/closed.csv)
3. 右頬と下顎、待機復帰時の耳と下顎幅を調整。2.167〜2.233秒の右下顎外縁が395→394→398から396→397→398に変化。2.200秒・2.633秒の右頬（目から顎の56〜65％）はVRとの差が各−3.47から−0.57、−1.67に縮小。3.133・3.167秒の下顎幅は78・78から81・80に広がった。3.100秒の左耳外縁の差は6から5へ縮小。最終コマでは待機原画に戻すため9の差が残る。
4. 襟元の横髪の追従を強めた。正面からの水平移動量のVRとの平均絶対差は襟元6.38→1.64。胸元1.90、毛先付近0.68。原画の髪型と毛束の太さは維持。[横髪の軌跡](preview/alpha45-review/hair.csv)

## 確認範囲

Cubism Coreで単体97コマと通し567コマを確認。v188と比べて両目の[虹彩中心の高さ](preview/iris.csv)は開閉中を含め全97コマ一致。鼻の暗線は両映像の全97コマで1成分。F63〜68とF80〜84の顎先X・Yは両映像とも一致。単体の始終も一致。通しでは末尾の開眼復帰3コマを含むF398〜497以外の467コマは画素一致した。ZIP内の全ファイルと参照、動画コマ数、通し音声の同期を検査した。実機・カメラ・任意の表情との併用は未確認。

まぶたの変化で見える虹彩色の重心Yは通し最大1.10変わった。画像照合のみではF23〜25の左目が前髪の影響で最大6.56ずれて推定されるため、高さの維持は虹彩メッシュの頂点で確認した。[検証記録](preview/verification.json) ／ [画像照合](preview/summary.json) ／ [通し同期](preview/continuity-check.json)

再生成は[v188の手順](../nagi-fullbody-new-art-v3-tracking-v188/README.md)の作業先をv188とv189に読み替える。v186のalpha45/followとv183の比較データは保持。顔の照合後にpreview/alpha45-review/review.pyへv189作業先を渡す。通し動画の生成後はpreview/turn-audit/audit.pyへv188作業先を渡し、同じフォルダーのlocks.pyを実行。

瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ [CC BY 4.0](../../LICENSE.md)。VRM作者 こまいろ日和 / Komairo Hiyori。[VRoid素材と利用条件](https://github.com/tyamada/manga-prompt-kit/blob/b32999823311a5f5da168e681ef71d47b7fc43f9/vrmodel/nagi/README.md)。比較用に切り出し・拡大・計測線を追加。区間動画は無音。全編は VOICEVOX:波音リツ（アクセント試聴版3）。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)と[波音リツの音源利用規約](https://www.canon-voice.com/terms/)を参照。

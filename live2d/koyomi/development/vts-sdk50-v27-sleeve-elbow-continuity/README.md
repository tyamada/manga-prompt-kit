# こよみ VTube Studio全身版 v27

> [現在の照合表](https://github.com/tyamada/manga-prompt-kit/blob/main/SHA256SUMS)
> 制作処理は[削除前の固定版](https://github.com/tyamada/manga-prompt-kit/tree/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/vts-sdk50-v27-sleeve-elbow-continuity)から取得できます。実行前に[制作時の配置と依存関係](../../../koyomi-legacy.md#restore-koyomi-688)を確認してください。
> [source/SleeveCutouts.java](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/vts-sdk50-v27-sleeve-elbow-continuity/source/SleeveCutouts.java)

> [この版の移行済みファイル](https://github.com/tyamada/koyomi-live2d/tree/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity)
> 以下の相対パスや制作コマンドは復元した作業フォルダーを基準にしています。旧版の動画・配布ZIP・編集原本・利用条件は、このページの個別リンクも確認してください。

v26（ローカルの基準コミット `3040aaa`）のMac版VTube Studio録画で8.657〜8.692秒に見えた右肘の段差を調整しました。曲げ方が近い[中間姿勢の全身立ち絵](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/reference/koyomi-fist-contour-between.png)から袖を切り出し、肩と袖口の絵を残して、各姿勢での肘の位置を個別にそろえました。27枚を独立したArtMeshとして配置し、各素材の表示中は形を固定しています。

同じ入力で比較すると、対象付近で隣り合う素材の肘の底の高さは、最大7原画pxから3原画pxの差に縮まりました。袖口と手首が重なる領域の画素をすべての姿勢で照合し、元の絵と一致することを確認しました。モーション、表情、物理設定はv26と同一です。

[同じ入力での比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/preview/v26-v27-same-input.jpg) · [袖の輪郭の測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/verification-elbow-cutout-edges.json) · [固定素材の切り替え検証](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/verification-cutout-runtime.json)

## Mac版VTube Studioの実機比較

MacのSteam版VTube Studioで採用音声I付きの紹介モーションを再生し、ウィンドウとアプリの音声を同時に録画しました。動画側で音声やフレームの時刻を補正せずに保存しています。実機の比較ではこぶしの画面上の位置をそろえ、対象の3コマでの肘の底の移動を確認しました。v26の8.657→8.675→8.692秒では3→2px、同じ姿勢のv27の8.703→8.722→8.740秒では2→2pxです。比較したコマでは袖口と手首の隙間は見当たりませんでした。

発話の3区間で測定した描画上の口の遅れは14〜20 msでした。実カメラや実マイクへの追従は今回の確認範囲外です。

[採用音声I付き実機動画](https://raw.githubusercontent.com/tyamada/koyomi-live2d/45b1724c029d682c75918399cc0f0813c18f3201/development/vts-sdk50-v27-sleeve-elbow-continuity/preview/koyomi-v27-vtube-studio-voice-i.mp4) · [v26とのコマ送り比較](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/preview/v26-v27-native-matched-frames.jpg) · [実機のコマと測定値](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/verification-native-elbow-comparison.json) · [音声同期の測定](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/verification-vts-voice-i.json)

## モデルと利用条件

[VTube Studio用 SDK 5.0 ZIP](koyomi-vts-v27-sleeve-elbow-continuity-sdk50.zip)を展開し、モデルフォルダーをVTube Studioの Live2DModels に入れてください。

[Cubism編集データ](https://raw.githubusercontent.com/tyamada/koyomi-live2d/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27.cmo3) · [VTube Studio用SDK 5.0モデル](https://github.com/tyamada/koyomi-live2d/blob/33557dd1f8d58ab2c6560c94f8538d3e4f25fff9/development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity.model3.json)

編集原本は[新公開元](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/vts-sdk50-v27-sleeve-elbow-continuity/README.md)に移行しました。Mac版Cubism Editor 5.3.05 FREE版でコピーを開いた際、原画参照171件とパラメータ階層2件が自動復旧されました。FREE版の保存制限により、復旧後の保存と再読み込みは未検証です。制作素材一式は含まれません。原本のSHA-256は[新公開元の照合表](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/SHA256SUMS)で確認できます。

独自の立ち絵、モデル、モーション、映像部分は権利の存在と保有の範囲で[CC BY 4.0](../../../koyomi-legacy.md#license)です。確認動画の合成音声は **VOICEVOX:春日部つむぎ（採用音声I）** です。音声には[モデル同梱の利用条件](koyomi-vts-v27-sleeve-elbow-continuity/LICENSE.md)に記載したVOICEVOXと春日部つむぎの規約が適用されます。

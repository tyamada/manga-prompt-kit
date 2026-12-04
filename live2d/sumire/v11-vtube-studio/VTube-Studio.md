# 折原すみれ v11 の VTube Studio 導入

1. [モデルZIP](sumire-v11-vtube-studio-sdk50.zip)を展開します。Steam版VTube Studioのモデル一覧から「自分のモデルをインポート」を選び、開いた `Live2DModels` へ `sumire-v11-vts` フォルダーごと配置します。モデル一覧を開き直し、`sumire-v11-vts` を選びます。
2. 同梱の `.vtube.json` には自動セットアップから調整した設定を収録しています。自動セットアップをやり直した場合は、[パラメータ対応表](parameter-mapping.csv)に沿って出力範囲を戻してください。左右の開閉と口の開閉の出力は各0〜1です。左右の目の開閉の平滑化は2に設定してください。口の開閉は `MouthOpen → ParamMouthOpenY`、微笑みの口形は `MouthSmile → ParamMouthForm` で別々に動きます。
3. 自己紹介にはホットキー `Introduction` を使用します。手動で登録する場合は「アニメーションを再生」で `sumire-introduction-tilt.motion3.json` を選びます。モーションは19.7秒で、アプリ内のモーション再生は無音です。ライブ追従時は待機アニメーションを空欄にし、再生が終わってから追従を確認してください。
4. 笑い目は左右とも `MouthSmile`、眉上下は `Brows`、呼吸はVTube Studioの自動呼吸を使用します。頭Zを体Zと左右の横髪にも弱く割り当てました。眉の角度・形は既存のモデルIDとして使用でき、ライブ設定は眉上下を使用します。

[公式の読み込み案内](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models) · [公式のモデル設定](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings)

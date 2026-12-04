# 折原すみれ v12 の VTube Studio 導入

1. [モデルZIP](sumire-v12-vtube-studio-sdk50.zip)を展開します。Steam版VTube Studioのモデル一覧から「自分のモデルをインポート」を選び、開いた `Live2DModels` に `sumire-v12-vts` フォルダーごと配置します。モデル一覧を開き直し、`sumire-v12-vts` を選びます。
2. 同梱の設定で、目は左右それぞれの開閉入力と平滑化2を使います。口開きは `MouthOpen`、微笑みの口形と笑い目は `MouthSmile` です。眉入力は `BrowLeftY` と `BrowRightY` を使用します。自動セットアップをやり直した場合は、出力の範囲や左右の割り当てを表に沿って戻してください。[パラメータ対応表](parameter-mapping.csv)
3. `Introduction Tracking` で、左右の眉と胴体X・Yを重ねた19.7秒の紹介モーションを再生します。`Introduction` は従来の紹介です。ホットキーにキーを割り当てる場合、同じキーが別操作に使われていないことを確認してください。ライブ追従は紹介モーションを終了してから試せます。[音声付き紹介動画](../../../docs/media/sumire-v12-introduction-preview.mp4)

[公式の読み込み案内](https://github.com/DenchiSoft/VTubeStudio/wiki/Loading-your-own-Models) · [公式のモデル設定](https://github.com/DenchiSoft/VTubeStudio/wiki/VTS-Model-Settings)

# v18制作データZIPの構成と再生成

- `originals/fullbody/art` に待機と四動作の全身原画17枚があります。
- `originals/parts/psd` に対応するレイヤー付きPSD17枚があります。各PSDのレイヤー、軸、読み戻しの記録は同階層にあります。
- `originals/expression-v2` と `originals/mid-angle` は顔の参照原画と中間角度の分割材料です。
- `editing` のCMO3は保存した編集原本です。VTube Studio用のSDK 5.0 ZIPは `runtime` にあります。
- `build/inputs` はv18の書き出しに実際に使う素材、座標CSV、生成用Javaをまとめたものです。Cubism SDK、ジャバ、フォント、音源は含みません。
- `verification` に全身4動作・襟の比較と記録、`history` に版の制作履歴があります。ZIPのファイルとハッシュの照合には `SHA256SUMS` を使います。

## 書き出し

通常の編集には `editing/nagi-fullbody-new-art-v3-tracking-v18.cmo3` をCubism Editorで開きます。

Windows上のCubism Editor 5.3のインストール、Java 17以降の `javac`、PowerShellで、ZIP展開後に次を実行すると、保存済みの入力からCMO3とSDK 5.0 MOC3・テクスチャを再生成できます。

```powershell
./build/build-inputs.ps1 -Javac 'C:/path/to/javac.exe' -CubismApp 'C:/Program Files/Live2D Cubism 5.3/app'
```

既存のVTube Studioの説明やモーション設定を保って再パッケージするには、同梱のSDK 5.0 ZIPの、同名のMOC3とテクスチャを再生成ファイルに置き換えます。原画から変更を加える場合と比較動画の再生成には、リポジトリ内のv18およびv17のREADMEを参照してください。

瀬尾凪 / こまいろ日和 / CC BY 4.0。詳細は同梱の `LICENSE.md` を参照してください。

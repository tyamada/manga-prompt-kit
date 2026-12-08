# 全身原画版 v38 の再生成

既存のモデルを使う場合は [v38の配布ZIPと編集用CMO3](../README.md) を参照してください。

再生成には Cubism Editor 5.3 と Java 21 が必要です。入力は [v37の編集用CMO3 ZIP](../../illustration-fullbody-v37/source/kurumi-illustration-v37-cmo3.zip) と [v37のランタイムZIP](../../illustration-fullbody-v37/kurumi-illustration-v37-sdk50.zip) です。編集用ZIPは v37 の `source/` に置き、ランタイムZIPは v37 の `runtime/` に展開します。展開後のパスは `illustration-fullbody-v37/runtime/kurumi-illustration-v37/` です。

保存済みのv38を上書きしないよう、出力先を指定します。Cubism Editor が別の場所にある場合は `--cubism` にそのパスを指定してください。

```sh
python3 build.py --output ./v38-build
```

[利用条件](../LICENSE.md)

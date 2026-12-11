# こよみv20のMac版VTube Studio通し確認

[実機動画](../../preview/koyomi-v20-native-vts-voice-i.mp4)は、MacのSteam版VTube Studio 1.35.10で、原画修正版v20（`dedd35bb626f3f3cb045f8272e2ec1593be4320f`）を連続再生した約50秒の録画です。ScreenCaptureKitでアプリのウィンドウ内の映像とアプリ音声を同時に収録し、録画後の音声移動、差し替え、映像の速度変更は行っていません。

| 動画の時刻の目安 | 再生内容 |
| --- | --- |
| 0:01 | 手振り |
| 0:04 | 指差し |
| 0:08 | ガッツポーズ |
| 0:11 | 手のひら返し |
| 0:14 | おじぎ |
| 0:17 | 自己紹介・採用音声I |
| 0:28 | 説明・お礼の通し・採用音声I |
| 0:38 | 重心移動 |
| 0:45 | 待機姿勢 |

8本を順番にホットキーで再生し、ある動作が終わってから次の動作を開始しました。映像で決め姿勢と復帰を確認し、VTube Studio APIの肩・ひじ・手首、手の形、頭と上体のおじぎ、重心移動などの値が各動作の後に待機値へ戻ることも確認しました。説明からおじぎへの切り替えは「説明・お礼の通し」の中で確認しています。

自己紹介と「説明・お礼の通し」は、同じローカルの採用音声IをVTube Studioの音声付きホットキーから再生しました。v20のモーションJSONは元のファイルと一致します。録画の口元の暗い画素面積を音声の強弱と照合したところ、本番録画の冒頭・中盤・後半で、自己紹介は口が約2、4、4 ms後、説明・お礼は約11、6、11 ms後でした。これはフレームの表示時刻と音声波形から推定した値です。実カメラやマイクへの追従は未検証です。[測定結果](results.json) · [APIの採取ログ](parameter-log.json)

## 再現手順

1. [録画ソース](capture_window.swift)を `swiftc -parse-as-library capture_window.swift -o capture-window` でコンパイルします。録画するMacでは画面収録の許可を使います。マイク入力は使いません。
2. `python3 replay.py prepare RUNTIME APPROVED_VOICE_I_WAV QA_FOLDER` でローカル確認用コピーを作り、VTube StudioのLive2Dモデルフォルダーへ配置します。
3. VTube Studioを前面に表示し、`python3 replay.py record TOKEN_FILE CAPTURE_BINARY QA_FOLDER VIDEO_PATH LOG_PATH` で録画します。トークンと採用音声IのWAVはローカルで扱います。
4. `python3 measure.py VIDEO_PATH APPROVED_VOICE_I_WAV LOG_PATH QA_FOLDER RESULT_PATH` で録画の音声と描画を計測します。口元の測定範囲は640×536の今回の画角に合わせています。

音声は **VOICEVOX:春日部つむぎ（採用音声I）** です。権利を有する範囲で映像部分にCC BY 4.0を適用します。合成音声はCC BY 4.0の対象外で、VOICEVOXと春日部つむぎの利用条件が適用されます。[利用条件](../../runtime/koyomi-art-revision-v20/LICENSE.md)

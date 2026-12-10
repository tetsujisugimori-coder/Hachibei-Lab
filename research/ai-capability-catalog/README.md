# 八兵衛 AI機能図鑑 v0.1（Draft）
[Issue #55](https://github.com/tetsujisugimori-coder/Hachibei-Lab/issues/55) / [基本台帳 #1](https://github.com/tetsujisugimori-coder/Hachibei-Lab/issues/1)。

`index.html` をブラウザーで直接開けます。外部ライブラリ、実サービス接続、登録機能、公開用の配信設定はありません。公開根拠へのリンクだけは外部遷移です。データの正本は `cards.json` で、HTML内の同じデータを `node --test check.test.cjs` で照合します。カードを変更したらHTMLの `catalog` JSON要素も更新し、`<` などHTMLと衝突する文字列は JSON のUnicodeエスケープへ変換します。今回の自己検証はオフライン資料・画面挙動の合成対照。dotの能力実測、独立最終受入、正式CI、公開は別判定です。

## F01〜F06と比較範囲
- [SiriAI-Lab #3](https://github.com/tetsujisugimori-coder/SiriAI-Lab/issues/3)、[#5](https://github.com/tetsujisugimori-coder/SiriAI-Lab/issues/5) は分類・カード仕様の初期案。CAP-IDは共通正式規約として扱いません。本稿の `HB-Cxx` はローカルID。F04はショートカットを製品横断のワークフローへ一般化する候補です。
- [chatGPT-lab #11](https://github.com/tetsujisugimori-coder/chatGPT-lab/issues/11) と [比較区分 #5](https://github.com/tetsujisugimori-coder/chatGPT-lab/issues/5) に倣い、起動面・実行主体・場所・権限を分離。HB-C06 の比較結果は対象を明記し、dotの使用成功に移しません。
- Codex Cloud側の比較では、タスクが作成された、識別を観測した、成果物を取得し照合できた、別環境を分離できた、を別項目として扱います。Codex Cloud研究の非公開証拠・記録・識別子は掲載しません。
- ローカル拡張候補は `route`（委任・実行の来歴）、`existence`・`availability`・`thisRun`（3軸）、`recheck`（更新時の再検証）。共通仕様の正式採択や外部リポジトリ変更はありません。
- F01は今回「自然な追加指示の取り扱い」の準備1枚です。一般的な回答能力の全体評価ではありません。F02は資料読取、F03は接続されたアプリの操作経路、F04は担当や処理の手続、F05は利用制約、F06はバイト照合です。同一カードの主分類は1つとし、重なりは記述で示します。

## 判定の読み方
原ラベルは外部研究の意味を維持して表示します。PASSは示された条件内の成立、PARTIALは成立部分と未成立を分離した評価。FAILは試行して期待を満たさない、BLOCKEDは権限・条件・手段などで進めないもの。UNKNOWNは根拠不足、INVALIDは比較に用いられない試行、NOT_RUNやNOT_TESTEDは各原資料の未実施範囲を保ちます。これらを不在や否認へ変換しません。既存H01〜H04の判定や予定観察の履歴は変更しません。開始ゲート・保全・技術判定・公開は別です。

## 版更新と独立レビュー
モデル・サービス・権限・実行先や保存要件が変わったときは、公開根拠を再取得し、同じ対象と条件で新しい行を追記。過去値を上書きしません。同条件が揃わない場合は順位をつけず、NOT_TESTED・UNKNOWNを維持します。レビューでは8件の原判定と計数、参照リンク、モード分離、能力実測0、原稿への非公開情報混入がないことを確認します。共通スキーマ確定は別工程です。

## 制作時の記録
2026-12-10 UTC / 2026-12-11 JST。制作担当は図鑑担当、親担当は統括・提出確認。GitHubの公開成果を読取、Work Cloud（Node.js v24.22.3、V8）でHTML/JSON・分類・表示ロジックの合成対照を7/7で確認。読取専用環境のためデータをメモリー上で渡して検証しました。検証用DOMは合成で、実ブラウザー・iPhone・支援技術は未試験です。GitHubにDraftだけを作り、公開サイトへの配信・正式採用・マージはしません。

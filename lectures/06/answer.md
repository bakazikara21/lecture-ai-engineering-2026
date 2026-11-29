# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：app.agent=[search_materials], app.mcp_agent=[glossary_search_glossary]
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：aws_aws___search_documentation({'search_phrase': 'Amazon S3 versioning overview', 'topics': ['general']})
- 気づき・疑問：思っていたよりも簡単に、公開されているサーバーの取得したり、外部で動くMCPサーバーに接続したりできることに気づいた。.jsonでMCPサーバーを管理できるこの仕組みはどうなっているのか疑問に思った。

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎
- やったこと：mcp_server.pyに1行追加することで演習で使った用語集の MCP サーバーに、get_lecture_summaryツールを追加で公開した。
- 結果：mcp_server.pyでserverにツールを追加するだけでモデルがそのツールを認識し、利用してくれた。
LLMへの質問："第2回では何を学びますか？"
[tool call]   glossary_get_lecture_summary({'lecture': 2})
- 気づき・疑問：MCPサーバーのツールに追加するだけで.jsonに変更を加えずにそのまま使えるようになったのが不思議に感じた。どういう仕組みなのか気になった。

- 取り組んだレベル：実装
- やったこと：第3回で作った make_quiz を、app/mcp_server.py で公開した。このとき、引数が範囲外のとき（存在しない回）に、分かりやすいメッセージを return で返すようにしたときと例外（raise）にした場合で比較した。
- 結果（return）：エラー出力は出さずに、範囲外であることをLLMが出力した。
[tool return] glossary_make_quiz -> 第99回の用語は用語集にありません。用語がある回: 第1回, 第2回, 第3回, 第4回, 第6回…
- 結果（raise）：エラー出力UnexpectedToolErrorをだしたのち、範囲外であることをLLMが出力した。
[tool error]  glossary_make_quiz -> Error executing tool make_quiz
- 気づき・疑問：INSTRUCTIONSでmake_quizを必ず使うように指示しないと使わずにLLMが勝手に回答してしまうことに気づいた。また、raiseで例外エラーをLLMに返しても、ちゃんと日本語の文章で回答を生成してくれるのだと気づいた。

- 取り組んだレベル：発展
- やったこと：普段使用しているClaude Codeの公式ドキュメントで、MCP サーバーの設定方法を調べた。また、演習で使った app/mcp_servers.json との違いを調べた。
- 調べた日付：2026/11/29
- 参照したドキュメント：https://code.claude.com/docs/ja/mcp-quickstart
- 結果：
MCPサーバー登録コマンド：claude mcp add ...
設定を書く場所：
claude mcp add --scope local としたとき、~/.claude.json
claude mcp add --scope project としたとき、プロジェクトルートの.mcp.json
claude mcp add --scope user としたとき、~/.claude.json
コマンドで起動する書き方：
claude mcp add playwright -- npx -y @playwright/mcp@latest
または
.mcp.json
```json
{
    "mcpServers": {
        "playwright": {
            "type": "stdio",
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```
URLで接続する書き方：
claude mcp add --transport http claude-code-docs https://code.claude.com/docs/mcp
または
.mcp.json
```json
{
  "mcpServers": {
    "claude-code-docs": {
      "type": "http",
      "url": "https://code.claude.com/docs/mcp"
    }
  }
}
```
有効になる範囲：
claude mcp add --scope local としたとき、そのプロジェクトのみ。自分のみ。
claude mcp add --scope project としたとき、そのプロジェクトのみ。Gitで共有可能。
claude mcp add --scope user としたとき、すべてのプロジェクト。自分のみ。
- mcp_servers.json との違い：jsonの書き方としてurlだけでなくtypeという項目も存在する。またclaude mcp addでMCPサーバーを登録することが可能で、スコープが3種類存在する。
- 気づき・疑問：Claude Codeでも個人が手軽にMCPサーバーを登録することが可能であることに気づいた。さらにscopeごとに分けることができて便利な仕組みになっていることにも気づけた。
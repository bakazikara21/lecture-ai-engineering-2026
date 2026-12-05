# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
# aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`："EM3ADTMTV4M71"
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401 
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-03T06:25:48.124000+00:00 2026/12/03/[$LATEST]a6497f3f3d324e16a3bcffb344c88f7c Using model: us.amazon.nova-lite-v1:0
2026-12-03T06:25:48.711000+00:00 2026/12/03/[$LATEST]a6497f3f3d324e16a3bcffb344c88f7c Bedrock response: {"output": {"message": {"content": [{"text": "Hello! How can I assist you today? If you have any questions or need information on a specific topic, feel free to ask, and I'll do my best to help."}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 1817, "outputTokens": 38, "totalTokens": 1855, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-03T06:25:48.713000+00:00 2026/12/03/[$LATEST]a6497f3f3d324e16a3bcffb344c88f7c REPORT RequestId: 66dfd6c3-cabd-4abc-9fe7-a6f42013bcf0      Duration: 588.80 ms     Billed Duration: 589 ms Memory Size: 128 MB     Max Memory Used: 90 MB
```

- 気づき・疑問：AWSが想像通り複雑なシステムであることに気づけた。このシステムの仕組みが全くわからず、全体像が掴めず気になった。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：基礎 / 実装
- やったこと：宿題の基礎と実装を行なった。宿題の基礎では、利用しているAWSのシステムの概要を調べて整理した。宿題の実装では、modelを変更してplanとapplyを適用して実際にAIのモデルを変更し出力の変化を観測した。
- AI ツールを使った箇所：基礎の記録や実装の記録のレビューにAIツールを使用した。また、宿題の基礎の公開範囲と構成の「回答の生成」にAIツールを利用した。
- 自分で確かめた範囲：ログインしなくても、画面（ログインフォーム）は表示できることと
ログインしないと、APIを使用できないことは確かめた。
- 気づき・疑問：宿題の基礎では月額で利用者一人あたり0.03ドル以下程度で抑えられることに気づいた。ただ出力がとにかく速いので用途によってはモデルの精度が不足しそうだと思った。宿題の実装では、モデルをAmazon Nova LiteからAmazon Nova Microに変更して質問に対する回答が的外れになったことが判明した。具体的には、Liteは少年漫画のバトル・冒険ものを中心に挙げた一方で、Microはスポーツ漫画やラブコメ漫画など私の質問とジャンルの合わない作品が混じった。その理由としてMicroの単価がLiteよりも安いことが挙げられる。MicroはLiteに比べて約半額である。

### 基礎の記録
- 動作：使ったモデルはus.amazon.nova-lite-v1:0
入力トークン数1817, 出力トークン数38, 実行時間588.80 ms
- 公開範囲：URLを知っていれば誰でも画面（ログインフォーム）は開ける。APIはログインに成功した人だけが使える。利用者自身のサインアップは許可されない。ログインしないとチャット画面の表示、質問の送信、回答の取得ができない。
- 構成：`terraform state list` で確認した。

| 役割 | 対応するリソース |
|---|---|---|
| 画面の配信（CDN） | `aws_cloudfront_*` | 
| 画面ファイルの保存 | `aws_s3_*` | 
| 利用者の認証 | `aws_cognito_*` | 
| API の入口 | `aws_api_gateway_*` |
| アプリの処理 | `aws_lambda_*` |
| 回答の生成 | **該当するリソースなし**（AWS が提供する Bedrock のモデルを呼ぶだけ） |
| ログ | `aws_cloudwatch_log_group.chat_lambda` |
- 月額試算：
1. 1 か月の質問数（仮定）：利用者 10,000 人 × 1 日 10 回 × 20 日 = 2,000,000 回
2. 1 回あたりの入力・出力のトークン数（STEP 5のusage） = 入力1,817・出力38
3. 使ったモデル（`Amazon Nova Lite`）の入力・出力の1MTokenあたりの単価 = 入力USD 0.06	出力USD 0.24
4. 推論の月額 = 質問数 ×（入力トークン数 × 入力単価 ＋ 出力トークン数 × 出力単価）= 2,000,000 回 ×（1,817 × 0.06/1,000,000 ＋ 38 × 0.24/1,000,000）= USD236

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：モデルを変更したときの挙動の変化具合を知りたいため、terraform.tfvarsのmodel_idを"us.amazon.nova-lite-v1:0"から"us.amazon.nova-micro-v1:0"に変更した。
- plan の差分（最後の行と、変わるリソース）：  
```text
Terraform used the selected providers to generate the following execution
plan. Resource actions are indicated with the following symbols:
  ~ update in-place

Terraform will perform the following actions:

  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
        tags                           = {}
        # (32 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.

Changes to Outputs:
  ~ model_id                   = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"
```
変わるリソースはaws_lambda_function.chatである。
- 変更前に使ったモデル（`Amazon Nova Lite`）の入力・出力の1MTokenあたりの単価 = 入力USD 0.06	出力USD 0.24
- 変更前に使ったモデル（`Amazon Nova Micro`）の入力・出力の1MTokenあたりの単価 = 入力USD 0.035	出力USD 0.14
- 質問内容："私は今ワンピースとハンターハンターにハマっています。他におすすめの漫画を5つ列挙して。"
- 変更の前後の結果（同じ質問での違い）：出力の概要のみ掲載する。説明は一部を除いて省略した。
変更前：
```text
ワンピースやハンターハンターのような人気シリーズにハマる人には、以下の漫画もおすすめです。

- **進撃の巨人**：人間が巨人と呼ばれる怪物に脅かされる近未来の物語で、戦争や人類の未来をテーマにしています。
- **NARUTO**：
- **BLEACH**：
- **デスノート**：犯罪者を裁く能力を得た高校生と、その能力に目をつけた犯罪者との対決が描かれています。
- **鋼の錬金術師**：
```
変更後：
```text
ワンピースとハンターハンターは人気のある漫画ですね。両方とも壮大なストーリーと魅力的なキャラクターが特徴です。他のおすすめ漫画を5つ紹介します。

- **フルメタル・パニック！**
- **進撃の巨人**
ポストアポカリプスの世界で人間が巨人との戦いを繰り広げるSF・ファンタジー作品。緻密な世界観と深いテーマが話題です。
- **黒子のバスケ**
- **ソードアート・オンライン**
- **からかい上手の高木さん**
```
- 戻し方と、戻した結果：戻し方はterraform.tfvarsファイルにおいて、
```text
# model_id = "us.amazon.nova-lite-v1:0"
model_id = "us.amazon.nova-micro-v1:0"
```
から
```text
model_id = "us.amazon.nova-lite-v1:0"
# model_id = "us.amazon.nova-micro-v1:0"
```
に変更して、もう一度 plan と apply をして戻した。
戻した結果のplanの差分は以下のとおりである。
```text
Terraform used the selected providers to generate the following execution
plan. Resource actions are indicated with the following symbols:
  ~ update in-place

Terraform will perform the following actions:

  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
        tags                           = {}
        # (32 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              ~ "MODEL_ID"                = "us.amazon.nova-micro-v1:0" -> "us.amazon.nova-lite-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.

Changes to Outputs:
  ~ model_id                   = "us.amazon.nova-micro-v1:0" -> "us.amazon.nova-lite-v1:0"
```
### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済
- `terraform destroy` の最後の行：出力を保存しておらず確認できず。実行したことと、コンソールで Lambda・CloudFront 等が残っていないことを確認済み
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：出力を保存しておらず確認できず。head-bucket でバケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 が存在しないことを確認済み
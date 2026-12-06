level: L0
call_A: OK（2回試行）
  call_A試行履歴（リトライ発生・劣化の兆候として記録）:
    1試行目: AuditLedgerReconstructionError: tier3のuse:trueだが独立2ソースの相方が成立しない候補ID: [17, 19, 24]
      相方が成立しなかった候補の内訳（1試行目）:
        - 候補ID17 [The Block] 「NSA weighs restrictions on AI-powered cryptography research as Google,…」
            ・自身の申告→ID24 [Cointelegraph] 「OpenAI, Anthropic say cryptography has weaknesses …」: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.27＜閾値0.4）
            ・ID24 [Cointelegraph] 「OpenAI, Anthropic say cryptography has weaknesses …」からの申告: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.27＜閾値0.4）
        - 候補ID19 [The Block] 「Ethereum Foundation says widely used cryptography is weak, urges Torna…」
            ・自身の申告: no_claim（相方の申告なし（pairs_with_candidate_id=null））
        - 候補ID24 [Cointelegraph] 「OpenAI, Anthropic say cryptography has weaknesses but faces no immedia…」
            ・自身の申告→ID17 [The Block] 「NSA weighs restrictions on AI-powered cryptography…」: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.27＜閾値0.4）
            ・ID17 [The Block] 「NSA weighs restrictions on AI-powered cryptography…」からの申告: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.27＜閾値0.4）
    2試行目: 成功
call_B: OK（1回試行）
call_B フロー書式の再生成（v1.101）: 【市場のフロー】の書式のWARNが2本出たため、call_Bを1回再生成しました。採用: 再生成後の版（再生成後は書式違反が解消しました）。
  再生成前の連鎖（WARN2件）:
    ・【出来事・ニュース】Reutersによると、フーシ派がリヤドの象徴的な高層ビルをドローンで攻撃したと報じられ、サウジアラビアとフーシ派の緊張激化が湾岸市場の重荷となっていると伝えられました（Reuters、12月6日） → 【地政学・マクロの変化】中東情勢の緊迫化がリスク回避の心理を強めた可能性があります → 【暗号通貨価格】 #BTC +5.41%、 #ETH +7.09%（24時間比）で、同時期はBTCが一時的に上下に振れる展開となる中、ETH・BNBも底堅さを示す値動きでした。
    ・【出来事・ニュース】Reutersによると、米軍のF-16戦闘機がホルムズ海峡付近で別の米軍機により撃墜されたと米軍が明らかにしたと報じられました（Reuters、12月6日） → 【地政学・マクロの変化】ホルムズ海峡周辺での軍事的緊張の高まりが市場で意識された可能性があります → 【暗号通貨価格】 #BTC +5.41%、 #ETH +7.09%（24時間比）で、同時期は主要銘柄がそろって上昇する展開でした。
    ↳ 1本目の違反: ①②③の付け方が違う（複数なら①から連番、1本なら付けない）
    ↳ 2本目の違反: ①②③の付け方が違う（複数なら①から連番、1本なら付けない）
  再生成後の連鎖（WARN0件）:
    ①【出来事・ニュース】Reutersによると、フーシ派がリヤドの象徴的な高層ビルをドローンで攻撃したと報じられ、サウジアラビアとフーシ派の緊張激化が湾岸市場の重荷となっていると伝えられました（Reuters、12月6日） → 【地政学・マクロの変化】中東情勢の緊迫化がリスク回避の心理を強めた可能性があります → 【暗号通貨価格】 #BTC +5.41%、 #ETH +7.09%（24時間比）で、同時期はBTCが一時的に上下に振れる展開となる中、ETH・BNBも底堅さを示す値動きでした。
    ②【出来事・ニュース】Reutersによると、米軍のF-16戦闘機がホルムズ海峡付近で別の米軍機により撃墜されたと米軍が明らかにしたと報じられました（Reuters、12月6日） → 【地政学・マクロの変化】ホルムズ海峡周辺での軍事的緊張の高まりが市場で意識された可能性があります → 【暗号通貨価格】 #BTC +5.41%、 #ETH +7.09%（24時間比）で、同時期は主要銘柄がそろって上昇する展開でした。
  再生成の使用量は、token_usageの合計に含まれています（再生成分: 入力8907・出力472トークン）。
token_usage（実消費量）: input=85947, output=7292 (call_A: in=69606 out=6350 / call_B: in=7434 out=470)
news_sources:
  - SEC: ok（対象日0件／取得25件）
  - FRB: ok（対象日0件／取得20件）
  - FRB（speeches）: ok（対象日0件／取得15件）
  - FRB（testimony）: ok（対象日0件／取得15件）
  - BLS: failed（HTTP 403）・連続102日以上
  - OCC: ok（対象日0件／取得10件）
  - CFTC: ok（対象日0件／取得10件）
  - 金融庁: ok（対象日0件／取得15件）
  - 日本銀行: ok（対象日0件／取得50件）
  - 米財務省: failed（HTTP 404）・連続6日
  - USTR: ok（対象日0件／取得10件）
  - ホワイトハウス: ok（対象日1件／取得30件）
  - ホワイトハウス（大統領令等）: ok（対象日0件／取得30件）
  - ADP: ok（対象日0件／取得10件）
  - CoinDesk: failed（HTTP 429）・連続3日
  - Cointelegraph: ok（対象日5件／取得30件）
  - Cointelegraph Japan: failed（HTTP 410）・連続102日以上
  - The Block: ok（対象日3件／取得20件）
  - Google News (Reuters検索): ok（対象日48件／取得50件）
  ※「連続○日」は本日を含み、GENERATION_STATUS.mdが残っている日だけを数えます（記録の無い日は数えず、連続を途切れさせません）。「以上」は、最も古い記録まで遡っても回復が見つからず、それ以前の状況が不明なことを表します。
news_candidates_today: 24件 / audit_ledger: 24件（候補があるのにaudit_ledgerが0件の場合はC19がFAILする想定。要目視確認）
reusable_for_summary（前日以前の投稿で扱った継続材料のみ。v1.92）: 保持0件／除外0件（call_Aへ渡した前日以前の投稿: 2026-12-04・2026-12-03・2026-12-02）
tier2候補（Reuters）: 収集窓内48件 → 15件を選定（関連度順）・33件を件数上限（15件）により除外
  選定した記事の公開時刻: GMT 12/05 22:40〜12/06 21:40（JST 12/06 07:40〜12/07 06:40）
  除外した記事の公開時刻: GMT 12/05 22:39〜12/06 14:35（JST 12/06 07:39〜12/06 23:35）
収集窓: GMT 12/05 22:00〜12/06 22:00（JST 12/06 07:00〜12/07 07:00）（NY 17:00基準・半開区間）
取得上限（50件）に達した情報源: 日本銀行・Google News (Reuters検索)（上限を超える分は取得していないため、窓内の記事を取りこぼしている可能性があります）
候補の記録: outputs/2026-12-06/candidates_log.json（全57件の選定状態・公開時刻・呼び出しAの採否と理由）

手当が必要な箇所:
  （なし）

自動生成できた箇所:
  - 前編【ヘッドライン】【主要なポイント】
  - 数値全項目（numeric_record.md）
  - 後編【LP運用者向けに一言】
  - 後編【市場のフロー】【総括】

本文機械監査（C12〜C24・C26〜C28・計17項目）: overall=PASS（内訳 PASS17・SKIP0・FAIL0）
  FAILしたチェックはありません。
向きの食い違い・その他の警告チェック（警告のみ・FAILにしない）: 警告なし（向きの食い違い0・見出しのタグ0・指標日の見出し0・フロー書式0・媒体名照合0・地政学の不採用0・行頭の記号0・見出し理由の不採用0・見出しの繰り返し0・重複の根拠が弱い0）

月次累計（2026-12）: input=521697, output=66995（outputs/token_usage_log.csv集計・同日複数回実行分を含む）

⚠⚠ 警告1件（向きの食い違い0・見出しのタグ0・指標日の見出し0・フロー書式0・媒体名照合0・地政学の不採用1・行頭の記号0・見出し理由の不採用0・見出しの繰り返し0・重複の根拠が弱い0） — FAILではありません（機械監査の合否には影響しません）。投稿前に本文を見直してください。
  ⚠ [地政学の不採用] 【ヘッドライン】が定型文（材料なし）のまま、呼び出しAが波及経路のある材料（B）と判定した地政学・エネルギー関連の候補が4件、不採用になっています（「内容が薄い」「単独報道」だけで不採用にしていないか要確認。解説・論評・人事など、優先の対象外として不採用にした妥当なものも含まれえます。題名の語による目印で、記事の内容は見ていません）。 ・Reuters「Poland says Russian drone crashed on its territory - Reuters」［地政学］（理由: B: ロシア・ウクライナの一般的な戦況の記事で、優先して掲載する対象に当たらない） ・Reuters「Iraq puts security forces on highest alert after militia threat - Reuters」［地政学］（理由: B: 地政学の一般的な警戒態勢の記事で、優先して掲載する対象に当たらない） ・Reuters「Finland says object it shot down was 'highly likely' Russian cruise missile, rep…」［地政学］（理由: B: 地政学の軍事事案だが、優先して掲載する対象（産油国・主要海上輸送路関連等）に当たらない） ・The Block「UAE ‘spy sheikh’ gives up 49% stakes in Trump-backed World Liberty Financial and…」［地政学］（理由: B: 見出しだけでは「誰が・何を・どこで」を具体的に書けない単独tier3報道）

level: L0
call_A: OK（2回試行）
  call_A試行履歴（リトライ発生・劣化の兆候として記録）:
    1試行目: AuditLedgerReconstructionError: tier3のuse:trueだが独立2ソースの相方が成立しない候補ID: [18, 30]
      相方が成立しなかった候補の内訳（1試行目）:
        - 候補ID18 [The Block] 「Coinbase loses $86 million, more than last quarter’s operating income,…」
            ・自身の申告→ID30 [Cointelegraph Japan] 「コインベース、入金処理の不具合で自社資金が流出 「顧客資産に影響なし」被害額は公表せず」: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.00＜閾値0.4）
            ・ID30 [Cointelegraph Japan] 「コインベース、入金処理の不具合で自社資金が流出 「顧客資産に影響なし」被害額は公表せず」からの申告: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.00＜閾値0.4）
        - 候補ID30 [Cointelegraph Japan] 「コインベース、入金処理の不具合で自社資金が流出 「顧客資産に影響なし」被害額は公表せず」
            ・自身の申告→ID18 [The Block] 「Coinbase loses $86 million, more than last quarter…」: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.00＜閾値0.4）
            ・ID18 [The Block] 「Coinbase loses $86 million, more than last quarter…」からの申告: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.00＜閾値0.4）
    2試行目: 成功
call_B: OK（1回試行）
token_usage（実消費量）: input=80985, output=8030 (call_A: in=73670 out=7908 / call_B: in=7315 out=122)
news_sources:
  - SEC: ok（対象日0件／取得25件）
  - FRB: ok（対象日0件／取得20件）
  - FRB（speeches）: ok（対象日0件／取得15件）
  - FRB（testimony）: ok（対象日0件／取得15件）
  - BLS: failed（HTTP 403）・連続122日以上
  - OCC: ok（対象日0件／取得10件）
  - CFTC: ok（対象日0件／取得10件）
  - 金融庁: ok（対象日0件／取得15件）
  - 日本銀行: ok（対象日0件／取得50件）
  - 米財務省: failed（HTTP 404）・連続26日
  - USTR: ok（対象日0件／取得10件）
  - ホワイトハウス: ok（対象日0件／取得30件）
  - ホワイトハウス（大統領令等）: ok（対象日0件／取得30件）
  - ADP: ok（対象日0件／取得10件）
  - CoinDesk: failed（HTTP 429）・連続23日
  - Cointelegraph: ok（対象日2件／取得30件）
  - Cointelegraph Japan: ok（対象日11件／取得30件）
  - The Block: ok（対象日3件／取得19件）
  - Google News (Reuters検索): ok（対象日49件／取得50件）
  ※「連続○日」は本日を含み、GENERATION_STATUS.mdが残っている日だけを数えます（記録の無い日は数えず、連続を途切れさせません）。「以上」は、最も古い記録まで遡っても回復が見つからず、それ以前の状況が不明なことを表します。
news_candidates_today: 30件 / audit_ledger: 30件（候補があるのにaudit_ledgerが0件の場合はC19がFAILする想定。要目視確認）
reusable_for_summary（前日以前の投稿で扱った継続材料のみ。v1.92）: 保持0件／除外0件（call_Aへ渡した前日以前の投稿: 2026-12-24・2026-12-22・2026-12-21）
tier2候補（Reuters）: 収集窓内49件 → 15件を選定（関連度順）・34件を件数上限（15件）により除外
  選定した記事の公開時刻: GMT 12/26 03:17〜12/26 21:40（JST 12/26 12:17〜12/27 06:40）
  除外した記事の公開時刻: GMT 12/25 23:12〜12/26 16:25（JST 12/26 08:12〜12/27 01:25）
tier3候補 16件中 15件を選定（1件を件数上限により除外）
収集窓: GMT 12/25 22:00〜12/26 22:00（JST 12/26 07:00〜12/27 07:00）（NY 17:00基準・半開区間）
取得上限（50件）に達した情報源: 日本銀行・Google News (Reuters検索)（上限を超える分は取得していないため、窓内の記事を取りこぼしている可能性があります）
候補の記録: outputs/2026-12-26/candidates_log.json（全65件の選定状態・公開時刻・呼び出しAの採否と理由）

手当が必要な箇所:
  （なし）

自動生成できた箇所:
  - 前編【ヘッドライン】【主要なポイント】
  - 数値全項目（numeric_record.md）
  - 後編【LP運用者向けに一言】
  - 後編【市場のフロー】【総括】

本文機械監査（C12〜C24・C26〜C28・計17項目）: overall=PASS（内訳 PASS15・SKIP2〔C22・C26〕・FAIL0）
  FAILしたチェックはありません。
向きの食い違い・その他の警告チェック（警告のみ・FAILにしない）: 警告1件（向きの食い違い0・見出しのタグ0・指標日の見出し0・フロー書式0・媒体名照合0・地政学の不採用1・行頭の記号0・見出し理由の不採用0・見出しの繰り返し0・重複の根拠が弱い0）（ファイル先頭に表示）

月次累計（2026-12）: input=2385304, output=307538（outputs/token_usage_log.csv集計・同日複数回実行分を含む）

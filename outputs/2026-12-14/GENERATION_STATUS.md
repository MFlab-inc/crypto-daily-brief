⚠⚠ 警告1件（向きの食い違い0・見出しのタグ0・指標日の見出し0・フロー書式0・媒体名照合0・地政学の不採用0・行頭の記号0・見出し理由の不採用0・見出しの繰り返し0・重複の根拠が弱い1） — FAILではありません（機械監査の合否には影響しません）。投稿前に本文を見直してください。
  ⚠ [重複の根拠が弱い] 「重複」を理由に不採用にした候補のうち、根拠が弱いものが1件あります。同じ区分でも発言者や内容が違えば別の事実です（Bの扱いの基準の4(c)）。重複先と同じ事実かを確認してください（題名の語の重なりによる検知で、実際の重複でも言い換えで拾うことがあります）。 ・候補15「Gold falls on dollar strength, higher energy prices stir haw…」（重複先の候補IDが書かれていない。理由: B: ドル高・原油高でFRBのタカ派観測という内容だが、原油・地政学の主材料と重複するため見送り）

level: L0
call_A: OK（3回試行）
  call_A試行履歴（リトライ発生・劣化の兆候として記録）:
    1試行目: OutputTruncatedError: 出力が上限（max_tokens=8000）で打ち切られた
    2試行目: AuditLedgerReconstructionError: tier3のuse:trueだが独立2ソースの相方が成立しない候補ID: [29, 30, 31]
      相方が成立しなかった候補の内訳（2試行目）:
        - 候補ID29 [Cointelegraph] 「US regulator kicks off stablecoin licensing under new federal rules」
            ・自身の申告→ID31 [The Block] 「OCC opens stablecoin license window ahead of GENIU…」: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.10＜閾値0.4）
            ・ID31 [The Block] 「OCC opens stablecoin license window ahead of GENIU…」からの申告: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.10＜閾値0.4）
        - 候補ID30 [Cointelegraph] 「US disrupts Akira ransomware network following $3M USDT seizure」
            ・自身の申告: no_claim（相方の申告なし（pairs_with_candidate_id=null））
        - 候補ID31 [The Block] 「OCC opens stablecoin license window ahead of GENIUS Act, setting up ho…」
            ・自身の申告→ID29 [Cointelegraph] 「US regulator kicks off stablecoin licensing under …」: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.10＜閾値0.4）
            ・ID29 [Cointelegraph] 「US regulator kicks off stablecoin licensing under …」からの申告: overlap_below_threshold（タイトルの重なり係数が閾値未満・重なり係数0.10＜閾値0.4）
    3試行目: 成功
call_B: OK（1回試行）
token_usage（実消費量）: input=141222, output=18709 (call_A: in=133451 out=17915 / call_B: in=7771 out=794)
news_sources:
  - SEC: ok（対象日1件／取得25件）
  - FRB: ok（対象日0件／取得20件）
  - FRB（speeches）: ok（対象日0件／取得15件）
  - FRB（testimony）: ok（対象日1件／取得15件）
  - BLS: failed（HTTP 403）・連続110日以上
  - OCC: ok（対象日0件／取得10件）
  - CFTC: ok（対象日1件／取得10件）
  - 金融庁: ok（対象日0件／取得15件）
  - 日本銀行: ok（対象日3件／取得50件）
  - 米財務省: failed（HTTP 404）・連続14日
  - USTR: ok（対象日1件／取得10件）
  - ホワイトハウス: ok（対象日6件／取得30件）
  - ホワイトハウス（大統領令等）: ok（対象日0件／取得30件）
  - ADP: ok（対象日0件／取得10件）
  - CoinDesk: failed（HTTP 429）・連続11日
  - Cointelegraph: ok（対象日16件／取得30件）
  - Cointelegraph Japan: failed（HTTP 410）・連続110日以上
  - The Block: ok（対象日12件／取得20件）
  - Google News (Reuters検索): ok（対象日49件／取得50件）
  ※「連続○日」は本日を含み、GENERATION_STATUS.mdが残っている日だけを数えます（記録の無い日は数えず、連続を途切れさせません）。「以上」は、最も古い記録まで遡っても回復が見つからず、それ以前の状況が不明なことを表します。
news_candidates_today: 44件 / audit_ledger: 44件（候補があるのにaudit_ledgerが0件の場合はC19がFAILする想定。要目視確認）
reusable_for_summary（前日以前の投稿で扱った継続材料のみ。v1.92）: 保持0件／除外0件（call_Aへ渡した前日以前の投稿: 2026-12-12・2026-12-11・2026-12-10）
tier2候補（Reuters）: 収集窓内49件 → 15件を選定（関連度順）・34件を件数上限（15件）により除外
  選定した記事の公開時刻: GMT 12/14 01:27〜12/14 20:37（JST 12/14 10:27〜12/15 05:37）
  除外した記事の公開時刻: GMT 12/14 01:18〜12/14 21:03（JST 12/14 10:18〜12/15 06:03）
tier3候補 28件中 16件を選定（12件を件数上限により除外）
独立2媒体ペア救済: 1組（1件を上限外で追加）
収集窓: GMT 12/13 22:00〜12/14 22:00（JST 12/14 07:00〜12/15 07:00）（NY 17:00基準・半開区間）
取得上限（50件）に達した情報源: 日本銀行・Google News (Reuters検索)（上限を超える分は取得していないため、窓内の記事を取りこぼしている可能性があります）
候補の記録: outputs/2026-12-14/candidates_log.json（全90件の選定状態・公開時刻・呼び出しAの採否と理由）
24時間レンジ不整合検出: BTC・ETH・BNB（終値が取得したレンジの範囲外のため、本文の24時間レンジ行を省略）

手当が必要な箇所:
  （なし）

自動生成できた箇所:
  - 前編【ヘッドライン】【主要なポイント】
  - 数値全項目（numeric_record.md）
  - 後編【LP運用者向けに一言】
  - 後編【市場のフロー】【総括】

本文機械監査（C12〜C24・C26〜C28・計17項目）: overall=FAIL（内訳 PASS16・SKIP0・FAIL1）
  FAIL: C28_headline_points_role_separation — ヘッドラインにdaily_data.jsonの表示値の再掲を検出: ['5']
向きの食い違い・その他の警告チェック（警告のみ・FAILにしない）: 警告1件（向きの食い違い0・見出しのタグ0・指標日の見出し0・フロー書式0・媒体名照合0・地政学の不採用0・行頭の記号0・見出し理由の不採用0・見出しの繰り返し0・重複の根拠が弱い1）（ファイル先頭に表示）

月次累計（2026-12）: input=1161638, output=139364（outputs/token_usage_log.csv集計・同日複数回実行分を含む）

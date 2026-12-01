# -*- coding: utf-8 -*-
"""
家庭资产配置实验室 V7
运行：
    pip install -r requirements.txt
    streamlit run family_asset_planner_v7.py

Supports 简体中文 / English / 日本語.
"""
from datetime import date
import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="家庭资产配置实验室",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
.block-container { padding-top: 1.1rem; padding-bottom: 2.4rem; max-width: 1440px; }
.hero {
  padding: 1.3rem 1.55rem; border-radius: 18px;
  background: linear-gradient(120deg,#102a43 0%,#1d5278 55%,#397c91 100%);
  color: white; margin-bottom: 1rem;
}
.hero h1 { color:white; font-size:2rem; margin:0 0 .35rem 0; }
.hero p { color:#e4eff7; margin:0; font-size:1rem; }
div[data-testid="stMetric"] {
  background:#f7f9fc; border:1px solid #e8edf4;
  padding:12px 14px; border-radius:13px;
}
div[data-testid="stMetricLabel"] { color:#52637a; }
.section-hint { color:#64748b; font-size:.9rem; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- Language -------------------------------------
LANGUAGE_OPTIONS = ["简体中文", "English", "日本語"]
lang_choice = st.selectbox(
    "语言 / Language / 言語",
    LANGUAGE_OPTIONS,
    index=0,
    key="ui_language",
)
LANG = {"简体中文": "zh", "English": "en", "日本語": "ja"}[lang_choice]

TEXT = {
    "en": {
        "app_title": "Family Asset Allocation Lab",
        "app_subtitle": "Compare strategies first, then explore recurring investments, costs, taxes, and compliance.",
        "disclaimer": "For personal education and scenario analysis only. This tool is not investment, legal, tax, or foreign-exchange advice. Returns are assumptions, not promises. ETFs such as VOO and QQQM are not principal-protected and may incur substantial losses.",
        "tab_home": "🏠 Home: Allocation & comparison",
        "tab_dca": "🔁 Recurring investments",
        "tab_returns": "⚙️ Return assumptions",
        "tab_costs": "🧾 Costs & tax",
        "tab_compliance": "🛡️ Compliance",
        "tab_risk": "⚠️ Risk & methodology",
        "funding_heading": "① Set your investment amount",
        "principal": "Initial investment (CNY)",
        "years": "Investment horizon (years)",
        "allocation_heading": "② Adjust your allocation with sliders",
        "allocation_intro": "Choose the total equity ETF share, then split the equity portion between VOO and QQQM. The remainder is held in deposits, which can be split between CNY and USD.",
        "equity_slider": "Total equity ETF allocation (VOO + QQQM)",
        "voo_slider": "VOO share within equity ETFs (the remainder goes to QQQM)",
        "usd_cash_slider": "USD share within the deposit portion (the remainder stays in CNY)",
        "auto_cash_note": "The CNY deposit share is calculated automatically. The four asset weights always add up to 100%.",
        "asset_cny": "CNY deposits",
        "asset_usd": "USD deposits",
        "asset_voo": "VOO (S&P 500)",
        "asset_qqqm": "QQQM (NASDAQ-100)",
        "allocation_center": "Allocation",
        "dca_heading": "VOO / QQQM recurring investment settings",
        "dca_intro": "These recurring contributions are additional to the initial amount allocated on the Home page.",
        "voo_initial": "VOO initial additional investment (USD)",
        "voo_monthly": "VOO monthly contribution (USD/month)",
        "qqqm_initial": "QQQM initial additional investment (USD)",
        "qqqm_monthly": "QQQM monthly contribution (USD/month)",
        "monthly_cny": "Additional monthly contribution (CNY/month)",
        "period_caption": "Current horizon: {years} years ({months} monthly contributions).",
        "monthly_etf": "Monthly ETF contribution",
        "etf_total": "Total additional ETF contributions",
        "monthly_cny_metric": "Additional monthly CNY",
        "dca_results_heading": "Projected portfolio value with current recurring contributions",
        "dca_results_caption": "Includes the initial portfolio allocation, any additional VOO/QQQM investment, monthly ETF contributions, and additional monthly CNY contributions.",
        "returns_heading": "Annualized return assumptions",
        "returns_caption": "The Home page recalculates automatically using these assumptions. Base, optimistic, and pessimistic cases are user-defined scenarios, not market forecasts.",
        "base_return": "Base annual return (%)",
        "bull_return": "Optimistic annual return (%)",
        "bear_return": "Pessimistic annual return (%)",
        "expense_heading": "ETF annual expense ratios",
        "voo_expense": "VOO annual expense ratio (%)",
        "qqqm_expense": "QQQM annual expense ratio (%)",
        "cost_heading": "Exchange rates and transaction costs",
        "fx_current": "Current USD/CNY (initial conversion)",
        "fx_cny_hkd": "CNY/HKD (HKD received for 1 CNY)",
        "fx_hkd_usd": "HKD/USD (USD received for 1 HKD)",
        "fx_base": "Base-case ending USD/CNY",
        "fx_bull": "Optimistic ending USD/CNY",
        "fx_bear": "Pessimistic ending USD/CNY",
        "fees_heading": "Cost assumptions",
        "fx_spread": "FX spread / conversion loss (%)",
        "remittance_fee": "Fixed cross-border remittance fee (CNY)",
        "account_fee": "Annual account / custody fee (CNY)",
        "transaction_fee": "Commission per ETF monthly purchase (USD)",
        "tax_rate": "Assumed tax on positive final gain (%)",
        "tax_help": "Sensitivity analysis only; not a statutory tax rate. The app does not determine tax residency.",
        "fx_compare_heading": "Currency conversion path comparison",
        "fx_compare_caption": "Compares theoretical conversions using your entered rates. These are not bank execution quotes and do not establish that a transfer route is permitted.",
        "compliance_heading": "Compliance and policy references",
        "compliance_warning": "The USD 50,000 annual individual FX settlement/purchase facilitation quota does not mean funds may be freely remitted abroad for investment. Purpose of FX purchase, remittance channel, transaction authenticity review, and overseas securities investment restrictions must be checked separately.",
        "checklist_heading": "Pre-transaction checklist",
        "check1": "I have disclosed the true purpose to the mainland bank and confirmed that the FX purchase is permitted.",
        "check2": "I have confirmed the remittance channel, beneficiary account, and permitted purpose with the remitting bank.",
        "check3": "For any dedicated cross-border channel, I have checked eligibility, limits, and permitted uses.",
        "check4": "I am not borrowing or lending another person's quota or splitting transactions to avoid review.",
        "check5": "I have checked the Hong Kong receiving bank's source-of-funds and crediting requirements.",
        "check6": "I have reviewed my tax residency status and potential overseas income reporting obligations.",
        "checks_completed": "Checklist completed: {done}/{total}. Checking these items does not mean a bank or regulator has approved a transaction.",
        "official_links": "Official reference links",
        "policy_note": "These are reference links only. Recheck current rules and confirm the specific route with the handling bank before a transaction.",
        "risk_heading": "Portfolio risk analysis",
        "risk_intro": "Risk notes are based on the allocation selected on the Home page. Stress parameters are user-defined shocks, not maximum-loss estimates.",
        "stress_voo": "Assumed VOO decline (%)",
        "stress_qqqm": "Assumed QQQM decline (%)",
        "stress_fx": "Change in USD/CNY (%)",
        "method_heading": "Model assumptions and limitations",
        "method_bullets": [
            "The Home page sets initial capital, investment horizon, and three allocation sliders; CNY deposits are calculated as the residual.",
            "USD deposits, VOO, and QQQM are converted using the starting USD/CNY rate and translated back using the scenario ending rate.",
            "VOO/QQQM expense ratios are deducted from assumed returns. Monthly ETF commissions are simplified as a fixed fee per monthly purchase.",
            "Contributions are made at month-end. Daily prices and real trade execution are not simulated.",
            "Inflation, dividend taxes, dynamic rebalancing, random market paths, maximum drawdown, and asset correlations are not modeled.",
            "The tax section is a simplified sensitivity estimate using a user-entered rate, not an actual tax assessment.",
        ],
        "privacy_heading": "Use and privacy",
        "privacy1": "The program does not connect to bank or brokerage accounts, does not place orders, and does not intentionally upload the asset values you enter.",
        "privacy2": "If deployed as an online service later, a privacy policy, data minimization, encryption, access controls, and backups should be designed separately.",
        "comparison_heading": "③ Long-term growth comparison across strategies",
        "comparison_caption": "Curves use your return, contribution, and FX assumptions. The horizontal axis is the investment year; the vertical axis is portfolio value in CNY.",
        "strategy_conservative": "Conservative mix",
        "strategy_balanced": "Balanced mix",
        "strategy_growth": "Equity-heavy mix",
        "strategy_custom": "Custom allocation",
        "final_heading": "④ Custom allocation: ending portfolio value",
        "scenario_base": "Base",
        "scenario_bull": "Optimistic",
        "scenario_bear": "Pessimistic",
        "scenario_base_end": "Base-case ending value",
        "scenario_bull_end": "Optimistic ending value",
        "scenario_bear_end": "Pessimistic ending value",
        "gain_delta": "Change vs. total contributions: {gain:+,.0f} CNY",
        "scenario_note": "The pessimistic, base, and optimistic cases are outputs of your assumptions, not guaranteed returns or statistical confidence intervals.",
        "table_heading": "⑤ Strategy comparison table",
        "strategy_col": "Strategy",
        "cny_col": "CNY deposits",
        "usd_col": "USD deposits",
        "voo_col": "VOO",
        "qqqm_col": "QQQM",
        "pess_end": "Pessimistic ending value",
        "base_end": "Base ending value",
        "bull_end": "Optimistic ending value",
        "download_csv": "Download strategy comparison CSV",
        "cost_rows": ["Estimated FX conversion spread", "Fixed remittance fee", "Total annual account/custody fees", "Estimated ETF recurring-investment commissions", "ETF expense ratios"],
        "currency_via_hkd": "Theoretical USD via HKD route",
        "currency_direct": "Theoretical USD via direct conversion",
        "currency_difference": "Difference between routes",
        "fx_arithmetic_note": "Arithmetic comparison only. Excludes actual spreads, fixed charges, and intermediary-bank fees, and does not establish that a transfer route is permitted.",
        "cost_estimate_heading": "Estimated transaction costs",
        "tax_scenario_heading": "Simplified tax scenario",
        "tax_amount": "Assumed tax in base case",
        "after_tax_value": "Assumed after-tax portfolio value",
        "tax_disclaimer": "Tax is estimated by applying your input rate to positive total nominal gain only. It does not distinguish interest, dividends, or securities gains, and does not model tax residency, foreign tax credits, tax treaties, or filing rules. It is not your actual tax liability.",
        "risk_current": "Risk notes for the current allocation",
        "risk_high_equity": "Equity ETF exposure is high. The portfolio may experience substantial drawdowns, and you should be able to tolerate extended periods of losses or recovery.",
        "risk_mid_equity": "The portfolio has meaningful equity ETF exposure and remains sensitive to market valuations, economic cycles, and exchange rates.",
        "risk_low_equity": "The deposit share is relatively high, but interest-rate changes, inflation, and CNY purchasing power still matter.",
        "risk_qqqm": "A high QQQM allocation increases concentration in large growth/technology companies and sensitivity to valuation changes.",
        "risk_usd": "USD-related assets make up a high share of the portfolio. Its CNY value will be sensitive to USD/CNY movements.",
        "risk_liquidity": "Deposit liquidity is relatively low. Near-term cash needs could force ETF sales during a market downturn.",
        "stress_pnl": "Stress-scenario P/L on initial capital",
        "stress_note": "A simplified static shock, not VaR, a maximum-drawdown forecast, or a worst-case estimate. Asset correlations, cash flows, and rebalancing are not included.",
        "chart_hover": "Year %{x}<br>Portfolio value: ¥%{y:,.0f}",
        "xaxis": "Investment horizon (years)",
        "yaxis": "Portfolio value (CNY)",
        "conversion_fee_row": "Estimated FX conversion spread",
        "remittance_fee_row": "Fixed cross-border remittance fee",
        "account_fee_row": "Total annual account/custody fee",
        "commission_row": "Estimated ETF recurring commissions",
        "expense_row": "ETF expense ratios",
        "amount_col": "Estimated amount (CNY)", "item_col": "Cost item",
    },
    "ja": {
        "app_title": "家庭資産配分ラボ",
        "app_subtitle": "まず投資戦略の違いを比較し、その後、積立・コスト・税金・コンプライアンスを確認できます。",
        "disclaimer": "本ツールは個人学習およびシナリオ分析用であり、投資・法律・税務・外国為替に関する助言ではありません。利回りは仮定であり、将来の成果を保証しません。VOOやQQQMなどのETFは元本保証ではなく、大きな損失が生じる可能性があります。",
        "tab_home": "🏠 ホーム：配分と比較",
        "tab_dca": "🔁 積立設定",
        "tab_returns": "⚙️ リターン仮定",
        "tab_costs": "🧾 コスト・税金",
        "tab_compliance": "🛡️ コンプライアンス",
        "tab_risk": "⚠️ リスク・計算条件",
        "funding_heading": "① 投資資金を設定",
        "principal": "初期投資額（CNY）",
        "years": "投資期間（年）",
        "allocation_heading": "② スライダーで資産配分を調整",
        "allocation_intro": "株式ETF全体の割合を決め、株式部分をVOOとQQQMに配分します。残りは預金とし、CNYとUSDの割合を調整できます。",
        "equity_slider": "株式ETFの合計割合（VOO + QQQM）",
        "voo_slider": "株式ETF内のVOO割合（残りはQQQM）",
        "usd_cash_slider": "預金部分に占めるUSD預金の割合（残りはCNY預金）",
        "auto_cash_note": "CNY預金の割合は自動計算されます。4資産の合計は常に100%です。",
        "asset_cny": "CNY預金",
        "asset_usd": "USD預金",
        "asset_voo": "VOO（S&P 500）",
        "asset_qqqm": "QQQM（NASDAQ-100）",
        "allocation_center": "資産配分",
        "dca_heading": "VOO / QQQM 積立設定",
        "dca_intro": "積立金額は、ホーム画面で配分した初期投資額に追加されます。",
        "voo_initial": "VOO初回追加投資額（USD）",
        "voo_monthly": "VOO毎月積立額（USD/月）",
        "qqqm_initial": "QQQM初回追加投資額（USD）",
        "qqqm_monthly": "QQQM毎月積立額（USD/月）",
        "monthly_cny": "毎月の追加投資額（CNY/月）",
        "period_caption": "現在の投資期間：{years}年（毎月積立は{months}回）。",
        "monthly_etf": "ETF毎月積立額",
        "etf_total": "ETF追加投資総額",
        "monthly_cny_metric": "毎月のCNY追加額",
        "dca_results_heading": "現在の積立条件による資産予測",
        "dca_results_caption": "初期配分、VOO/QQQMの追加初期投資、毎月ETF積立、および毎月のCNY追加投資を含みます。",
        "returns_heading": "年率リターンの仮定",
        "returns_caption": "ホーム画面の曲線はここで設定した仮定に基づいて再計算されます。標準・楽観・悲観はユーザー設定のシナリオであり、市場予測ではありません。",
        "base_return": "基準年率リターン（%）",
        "bull_return": "楽観年率リターン（%）",
        "bear_return": "悲観年率リターン（%）",
        "expense_heading": "ETF年間経費率",
        "voo_expense": "VOO年間経費率（%）",
        "qqqm_expense": "QQQM年間経費率（%）",
        "cost_heading": "為替レートと取引コスト",
        "fx_current": "現在のUSD/CNY（初期換算）",
        "fx_cny_hkd": "CNY/HKD（1 CNYで受け取るHKD）",
        "fx_hkd_usd": "HKD/USD（1 HKDで受け取るUSD）",
        "fx_base": "基準シナリオの期末USD/CNY",
        "fx_bull": "楽観シナリオの期末USD/CNY",
        "fx_bear": "悲観シナリオの期末USD/CNY",
        "fees_heading": "コスト条件",
        "fx_spread": "為替スプレッド・換算損失（%）",
        "remittance_fee": "海外送金固定手数料（CNY）",
        "account_fee": "年間口座・保管手数料（CNY）",
        "transaction_fee": "ETF毎月購入1回あたりの手数料（USD）",
        "tax_rate": "最終利益に対する仮定税率（%）",
        "tax_help": "感度分析用の仮定であり、法定税率ではありません。本アプリは税務上の居住者判定を行いません。",
        "fx_compare_heading": "通貨換算ルートの比較",
        "fx_compare_caption": "入力した為替レートによる理論値の比較です。銀行の実際の約定レートではなく、送金ルートの利用可能性を示すものでもありません。",
        "compliance_heading": "コンプライアンス・政策情報",
        "compliance_warning": "年間5万米ドル相当の個人向け外貨決済・購入の便宜枠は、海外投資目的で自由に送金できることを意味しません。外貨購入目的、送金ルート、取引の真正性確認、海外証券投資の制限を個別に確認してください。",
        "checklist_heading": "取引前チェックリスト",
        "check1": "中国本土の取扱銀行に実際の外貨購入目的を伝え、手続き可能であることを確認しました。",
        "check2": "送金銀行に送金ルート、受取口座、使用目的の要件を確認しました。",
        "check3": "専用の越境送金ルートを利用する場合、資格・上限・認められる用途を確認しました。",
        "check4": "他人の枠を借りる・貸す、または審査回避のために取引を分割していません。",
        "check5": "香港の受取銀行に資金源泉と入金書類の要件を確認しました。",
        "check6": "税務上の居住者区分と海外所得の申告義務を確認しました。",
        "checks_completed": "チェック済み：{done}/{total}項目。チェックしても銀行や規制当局の承認を意味しません。",
        "official_links": "公式参考リンク",
        "policy_note": "以下は参考リンクです。実際の取引前に最新規則を確認し、取扱銀行に具体的な送金ルートを確認してください。",
        "risk_heading": "ポートフォリオのリスク分析",
        "risk_intro": "リスク説明はホーム画面で選択した配分に基づきます。ストレス条件は仮定のショックであり、最大損失の推定ではありません。",
        "stress_voo": "VOOの想定下落率（%）",
        "stress_qqqm": "QQQMの想定下落率（%）",
        "stress_fx": "USD/CNYの変化率（%）",
        "method_heading": "計算方法と制約",
        "method_bullets": [
            "ホーム画面で初期資金、投資期間、3つの配分スライダーを設定します。CNY預金は残額として自動計算されます。",
            "USD預金、VOO、QQQMは開始時のUSD/CNYで換算し、各シナリオの期末レートでCNYに戻します。",
            "VOO/QQQMの経費率は想定リターンから差し引きます。毎月のETF手数料は1回あたりの固定費として簡略化しています。",
            "積立は各月末に行います。日次価格や実際の約定はシミュレーションしません。",
            "インフレ、配当課税、動的リバランス、ランダムな市場経路、最大ドローダウン、資産相関はモデル化していません。",
            "税金欄はユーザー入力税率による簡易感度分析であり、実際の納税額ではありません。",
        ],
        "privacy_heading": "利用方法とプライバシー",
        "privacy1": "本プログラムは銀行・証券口座に接続せず、注文を行わず、入力した資産情報を意図的にアップロードしません。",
        "privacy2": "将来オンラインサービスとして公開する場合は、プライバシーポリシー、データ最小化、暗号化、アクセス制御、バックアップを別途設計してください。",
        "comparison_heading": "③ 投資戦略ごとの長期成長比較",
        "comparison_caption": "曲線は設定した年率リターン、積立額、為替シナリオに基づきます。横軸は投資年数、縦軸はCNY換算の資産額です。",
        "strategy_conservative": "保守的配分",
        "strategy_balanced": "バランス配分",
        "strategy_growth": "株式比率高め",
        "strategy_custom": "カスタム配分",
        "final_heading": "④ カスタム配分：期末資産額",
        "scenario_base": "基準",
        "scenario_bull": "楽観",
        "scenario_bear": "悲観",
        "scenario_base_end": "基準シナリオ期末資産",
        "scenario_bull_end": "楽観シナリオ期末資産",
        "scenario_bear_end": "悲観シナリオ期末資産",
        "gain_delta": "累計投資額との差：{gain:+,.0f} CNY",
        "scenario_note": "悲観・基準・楽観は入力条件から算出したシナリオであり、収益保証や統計的信頼区間ではありません。",
        "table_heading": "⑤ 投資戦略の比較表",
        "strategy_col": "戦略",
        "cny_col": "CNY預金",
        "usd_col": "USD預金",
        "voo_col": "VOO",
        "qqqm_col": "QQQM",
        "pess_end": "悲観シナリオ期末",
        "base_end": "基準シナリオ期末",
        "bull_end": "楽観シナリオ期末",
        "download_csv": "戦略比較CSVをダウンロード",
        "cost_rows": ["為替換算スプレッド概算", "海外送金固定手数料", "年間口座・保管費用合計", "ETF積立手数料概算", "ETF経費率"],
        "currency_via_hkd": "HKD経由で換算した理論USD額",
        "currency_direct": "USDへ直接換算した理論額",
        "currency_difference": "換算ルート間の差額",
        "fx_arithmetic_note": "為替計算上の比較のみです。実際のスプレッド、固定手数料、中継銀行手数料を含まず、この送金ルートの利用可否を示すものでもありません。",
        "cost_estimate_heading": "取引コスト概算",
        "tax_scenario_heading": "簡易税務シナリオ",
        "tax_amount": "基準シナリオの仮定税額",
        "after_tax_value": "基準シナリオの仮定税引後資産",
        "tax_disclaimer": "税額は期末の正の名目利益に入力税率を適用した概算です。利息・配当・証券譲渡益を区別せず、税務上の居住者区分、外国税額控除、租税条約、申告規則も反映しません。実際の納税額ではありません。",
        "risk_current": "現在の配分に関するリスク説明",
        "risk_high_equity": "株式ETFの比率が高く、大幅な下落が起こる可能性があります。長期間の含み損や回復期間に耐えられるか確認してください。",
        "risk_mid_equity": "株式ETFを一定割合含むため、市場評価、景気循環、為替変動の影響を受けます。",
        "risk_low_equity": "預金の比率は比較的高いものの、金利変動、インフレ、人民元の購買力にも注意が必要です。",
        "risk_qqqm": "QQQMの比率が高い場合、大型成長企業・テクノロジー企業への集中とバリュエーション変化への感応度が高まります。",
        "risk_usd": "USD関連資産の割合が高いため、CNY換算後の資産額はUSD/CNYの変動を受けやすくなります。",
        "risk_liquidity": "預金など流動性資産の割合が低めです。短期資金が必要になると、市場下落時にETFを売却せざるを得ない可能性があります。",
        "stress_pnl": "初期資金に対するストレスシナリオ損益",
        "stress_note": "簡易的な静的ショック計算であり、VaR、最大ドローダウン予測、最悪ケースではありません。資産相関、キャッシュフロー、リバランスは考慮していません。",
        "chart_hover": "投資%{x}年目<br>資産額：¥%{y:,.0f}",
        "xaxis": "投資期間（年）",
        "yaxis": "資産額（CNY）",
        "conversion_fee_row": "為替換算スプレッド概算",
        "remittance_fee_row": "海外送金固定手数料",
        "account_fee_row": "年間口座・保管費用合計",
        "commission_row": "ETF積立手数料概算",
        "expense_row": "ETF経費率",
        "amount_col": "概算金額（CNY）", "item_col": "コスト項目",
    },
}

ZH_TEXT = {'app_title': '家庭资产配置实验室', 'app_subtitle': '先看策略差异，再按需进入定投、成本、税务和合规设置。', 'disclaimer': '本工具仅用于个人教育和情景模拟，不构成投资、法律、税务或外汇业务建议。所有收益假设均不保证实现；VOO、QQQM等ETF不保本，可能发生较大亏损。', 'tab_home': '🏠 首页：配置与收益对比', 'tab_dca': '🔁 定投设置', 'tab_returns': '⚙️ 收益假设', 'tab_costs': '🧾 成本与税务', 'tab_compliance': '🛡️ 合规信息', 'tab_risk': '⚠️ 风险与说明', 'funding_heading': '① 设置模拟资金', 'principal': '初始投入资金（人民币）', 'years': '投资年限', 'allocation_heading': '② 用三个滑块调整资产配比', 'allocation_intro': '先决定股票ETF总比例，再决定VOO与QQQM在股票部分中的分配；剩余资金放在存款，其中可再设美元存款比例。', 'equity_slider': '股票ETF总比例（VOO + QQQM）', 'voo_slider': '股票部分中 VOO 的比例（其余自动分配给 QQQM）', 'usd_cash_slider': '存款部分中美元存款的比例（其余为人民币存款）', 'auto_cash_note': '人民币存款比例由系统自动计算为剩余比例，四类资产总和始终为100%。', 'asset_cny': '人民币存款', 'asset_usd': '美元存款', 'asset_voo': 'VOO（标普500）', 'asset_qqqm': 'QQQM（纳斯达克100）', 'allocation_center': '资产配置', 'dca_heading': 'VOO / QQQM 定投设置', 'dca_intro': '定投金额是额外投入，会叠加在首页按比例分配的初始资金之上。', 'voo_initial': 'VOO 初始专项投入（USD）', 'voo_monthly': 'VOO 每月定投（USD/月）', 'qqqm_initial': 'QQQM 初始专项投入（USD）', 'qqqm_monthly': 'QQQM 每月定投（USD/月）', 'monthly_cny': '每月额外投入人民币（CNY/月）', 'period_caption': '当前首页投资期限：{years}年，共 {months} 期。', 'monthly_etf': '每月ETF定投', 'etf_total': 'ETF专项累计投入', 'monthly_cny_metric': '每月人民币追加', 'dca_results_heading': '按当前首页配置计算定投结果', 'dca_results_caption': '已包含首页初始本金、当前配置、VOO/QQQM专项初始投入和每月定投，以及这里填写的每月人民币追加投入。', 'returns_heading': '年化收益率假设', 'returns_caption': '首页会自动使用这里的假设重新计算曲线。基准、乐观和悲观情景是人为设定的情景，不是市场预测。', 'base_return': '基准年化回报（%）', 'bull_return': '乐观年化回报（%）', 'bear_return': '悲观年化回报（%）', 'expense_heading': '基金年费率', 'voo_expense': 'VOO 年费率（%）', 'qqqm_expense': 'QQQM 年费率（%）', 'cost_heading': '汇率与真实交易成本', 'fx_current': '当前 USD/CNY（初始换算）', 'fx_cny_hkd': 'CNY/HKD（1 CNY兑换HKD）', 'fx_hkd_usd': 'HKD/USD（1 HKD兑换USD）', 'fx_base': '基准情景期末 USD/CNY', 'fx_bull': '乐观情景期末 USD/CNY', 'fx_bear': '悲观情景期末 USD/CNY', 'fees_heading': '费用参数', 'fx_spread': '外币资产换汇点差/损耗（%）', 'remittance_fee': '跨境汇款固定费用（CNY）', 'account_fee': '年度账户/托管费用（CNY）', 'transaction_fee': '每只ETF每月定投佣金（USD）', 'tax_rate': '期末正收益假设税负（%）', 'tax_help': '仅供敏感性分析，不代表法定税率；软件不判断税务居民身份。', 'fx_compare_heading': '换汇路径比较', 'fx_compare_caption': '根据你录入的参考汇率比较理论换算金额；不等于银行成交报价，也不代表该跨境路径必然可办理。', 'compliance_heading': '合规与政策查阅', 'compliance_warning': '年度等值5万美元个人结售汇便利化额度，不等于可以无条件将资金汇往境外投资。购汇用途、汇款渠道、资金真实性审核和境外证券投资限制需要分别核实。', 'checklist_heading': '交易前自检', 'check1': '已向内地办理银行如实说明购汇用途，并确认该用途可以办理。', 'check2': '已向汇出行确认具体汇款渠道、收款账户及用途要求。', 'check3': '如使用专门跨境渠道，已核实其适用资格、额度及允许用途。', 'check4': '没有借用他人额度、出借本人额度或拆分交易规避审核。', 'check5': '已确认香港收款银行对资金来源和入账材料的要求。', 'check6': '已核实本人税务居民身份及境外所得申报义务。', 'checks_completed': '已完成自检：{done}/{total}项。勾选不代表银行或监管机构已批准交易。', 'official_links': '官方资料链接', 'policy_note': '以上是政策查阅入口。请在实际交易前重新核对最新规定，并向经办银行确认具体路径。', 'risk_heading': '组合风险分析', 'risk_intro': '根据首页所选配置结构自动解释风险；以下压力参数是用户设定的假设冲击，不是最大损失预测。', 'stress_voo': 'VOO 假设跌幅（%）', 'stress_qqqm': 'QQQM 假设跌幅（%）', 'stress_fx': '美元兑人民币变化（%）', 'method_heading': '模型口径', 'method_bullets': ['首页提供初始本金、期限和三个比例滑块；人民币存款为自动计算的剩余比例。', '美元存款、VOO、QQQM先按当前 USD/CNY 换算投入，再按所选情景的期末 USD/CNY 折算回人民币。', 'VOO/QQQM基金费率从假设年化回报中扣除；定投交易佣金按每月每只定投ETF简化扣除。', '定投按月末投入；不模拟每日价格和真实交易撮合。', '模型不包含通胀、股息税、动态再平衡、随机市场波动、最大回撤和资产相关性。', '税务部分为用户自填税负的简化敏感性估算，不是实际应纳税额。'], 'privacy_heading': '使用与隐私', 'privacy1': '程序不连接银行账户、不读取券商账户、不自动下单，也不主动上传用户输入的资产数据。', 'privacy2': '如后续部署为在线服务，应另行设计隐私政策、数据最小化、加密、访问控制和备份机制。', 'comparison_heading': '③ 不同投资策略的长期增长对比', 'comparison_caption': '曲线按你设置的年化收益假设、定投金额和汇率情景计算。横轴为投资年限，纵轴为折合人民币的组合资产。', 'strategy_conservative': '偏稳健组合', 'strategy_balanced': '均衡组合', 'strategy_growth': '权益偏高组合', 'strategy_custom': '当前自定义组合', 'final_heading': '④ 当前自定义组合：期末结果', 'scenario_base': '基准', 'scenario_bull': '乐观', 'scenario_bear': '悲观', 'scenario_base_end': '基准情景期末资产', 'scenario_bull_end': '乐观情景期末资产', 'scenario_bear_end': '悲观情景期末资产', 'gain_delta': '相对累计投入 {gain:+,.0f} CNY', 'scenario_note': '悲观/基准/乐观为输入假设得到的三种结果，不是收益保证或统计学置信区间。', 'table_heading': '⑤ 策略结果对照表', 'strategy_col': '策略', 'cny_col': '人民币存款', 'usd_col': '美元存款', 'voo_col': 'VOO', 'qqqm_col': 'QQQM', 'pess_end': '悲观情景期末', 'base_end': '基准情景期末', 'bull_end': '乐观情景期末', 'download_csv': '下载策略对比表 CSV', 'currency_via_hkd': '经港币路径理论美元金额', 'currency_direct': '直接换美元理论金额', 'currency_difference': '两种路径差额', 'fx_arithmetic_note': '仅作汇率算术比较，不包含实际点差、固定费用、中转行费用，也不代表跨境路径一定符合规定。', 'cost_estimate_heading': '成本估算', 'tax_scenario_heading': '简化税务情景', 'tax_amount': '基准情景假设税额', 'after_tax_value': '基准情景假设税后资产', 'tax_disclaimer': '税额仅按期末正的总名义收益乘以用户自填比例，未区分利息、股息红利、证券转让所得，未处理税务居民身份、境外税额抵免、税收协定及申报规则，不代表真实应纳税额。', 'risk_current': '当前配置风险提示', 'risk_high_equity': '股票ETF比例较高，组合净值可能经历明显回撤；需要能够承受较长时间的亏损或恢复期。', 'risk_mid_equity': '组合包含一定比例股票ETF，仍会受到市场估值、经济周期和汇率变化影响。', 'risk_low_equity': '存款类资产比例相对较高，但仍需关注利率变化、通胀和人民币购买力。', 'risk_qqqm': 'QQQM占比较高时，科技及成长型大型企业集中度与估值敏感性会更突出。', 'risk_usd': '美元相关资产比例较高，折算成人民币后的资产规模会明显受到汇率波动影响。', 'risk_liquidity': '存款类流动性储备偏低，若短期需要资金，可能需要在市场下跌时出售ETF。', 'stress_pnl': '初始本金部分的压力情景损益', 'stress_note': '仅为静态冲击估算，不是VaR、最大回撤预测或最坏情况；未纳入资产相关性、现金流及再平衡。', 'chart_hover': '第%{x}年<br>资产：¥%{y:,.0f}', 'xaxis': '投资年限（年）', 'yaxis': '资产总额（CNY）', 'conversion_fee_row': '外币资产换汇点差估算', 'remittance_fee_row': '跨境汇款固定费用', 'account_fee_row': '年度账户/托管费合计', 'commission_row': 'ETF定投佣金估算', 'expense_row': '基金年费率', 'amount_col': '估算金额（CNY)', 'item_col': '成本项目'}

def tr(key):
    """Translate a UI string; internal asset keys remain Simplified Chinese."""
    if LANG == "zh":
        return ZH_TEXT.get(key, key)
    return TEXT.get(LANG, {}).get(key, ZH_TEXT.get(key, key))

ASSETS = ["人民币存款", "美元存款", "VOO（标普500）", "QQQM（纳斯达克100）"]
ASSET_LABELS = {
    "人民币存款": tr("asset_cny"),
    "美元存款": tr("asset_usd"),
    "VOO（标普500）": tr("asset_voo"),
    "QQQM（纳斯达克100）": tr("asset_qqqm"),
}
DEFAULT_RETURNS = {
    "人民币存款": {"base": 1.2, "bull": 1.2, "bear": 1.2},
    "美元存款": {"base": 3.0, "bull": 3.0, "bear": 3.0},
    "VOO（标普500）": {"base": 7.0, "bull": 11.0, "bear": -15.0},
    "QQQM（纳斯达克100）": {"base": 8.0, "bull": 14.0, "bear": -22.0},
}
POLICY_LINKS = [
    ("国家外汇管理局", "https://www.safe.gov.cn/"),
    ("国家税务总局：境外所得个人所得税政策说明", "https://www.chinatax.gov.cn/chinatax/n810219/n810780/c5241796/content.html"),
    ("财政部、税务总局：关于境外所得有关个人所得税政策的公告", "https://www.chinatax.gov.cn/chinatax/n810219/n810744/n3752930/n3752974/c5143076/content.html"),
    ("香港税务局：自动交换财务账户资料（AEOI/CRS）", "https://www.ird.gov.hk/chs/tax/dta_aeoi.htm"),
]

POLICY_TRANSLATIONS = {
    "en": [
        "State Administration of Foreign Exchange",
        "STA: Individual income tax on foreign-sourced income",
        "MOF / STA: Individual income tax policy for foreign-sourced income",
        "Hong Kong IRD: Automatic Exchange of Financial Account Information (AEOI/CRS)",
    ],
    "ja": [
        "国家外貨管理局",
        "国家税務総局：国外源泉所得に関する個人所得税",
        "財政部・国家税務総局：国外源泉所得に関する個人所得税政策",
        "香港税務局：金融口座情報の自動交換（AEOI/CRS）",
    ],
}

def policy_title(index, chinese_title):
    if LANG == "zh":
        return chinese_title
    return POLICY_TRANSLATIONS[LANG][index]

def fmt_money(value, currency="CNY", digits=0):
    symbol = {"CNY": "¥", "USD": "$", "HKD": "HK$"}.get(currency, "")
    return f"{symbol}{value:,.{digits}f}"

def monthly_future_value(initial, monthly, annual_return, months, monthly_fee=0.0):
    """Monthly compounding with contributions at the end of each month."""
    annual_return = max(float(annual_return), -0.999)
    monthly_rate = (1.0 + annual_return) ** (1.0 / 12.0) - 1.0
    balance = float(initial)
    values = [balance]
    for _ in range(months):
        balance *= (1.0 + monthly_rate)
        balance += max(0.0, float(monthly) - float(monthly_fee))
        values.append(balance)
    return np.asarray(values, dtype=float)

def weights_from_sliders(equity_share, voo_share_in_equity, usd_share_in_cash):
    equity = equity_share / 100.0
    voo = equity * voo_share_in_equity / 100.0
    qqqm = equity - voo
    cash = 1.0 - equity
    usd_cash = cash * usd_share_in_cash / 100.0
    rmb_cash = cash - usd_cash
    return {
        "人民币存款": rmb_cash * 100.0,
        "美元存款": usd_cash * 100.0,
        "VOO（标普500）": voo * 100.0,
        "QQQM（纳斯达克100）": qqqm * 100.0,
    }

def portfolio_path(
    principal_cny, monthly_cny, years, weights, return_set, scenario,
    fx_start=7.15, fx_end=7.15, fx_spread_pct=0.0, remittance_fee_cny=0.0,
    annual_account_fee_cny=0.0, monthly_voo_usd=0.0, monthly_qqqm_usd=0.0,
    initial_voo_usd=0.0, initial_qqqm_usd=0.0, transaction_fee_usd=0.0,
    expense_rates=None,
):
    """Calculate monthly portfolio values and convert them to CNY."""
    expense_rates = expense_rates or {}
    months = int(years * 12)
    foreign_weight = weights["美元存款"] + weights["VOO（标普500）"] + weights["QQQM（纳斯达克100）"]
    initial_cost = float(remittance_fee_cny) + float(principal_cny) * foreign_weight / 100.0 * float(fx_spread_pct) / 100.0
    investable = max(0.0, float(principal_cny) - initial_cost)

    rmb_path = monthly_future_value(
        investable * weights["人民币存款"] / 100.0,
        monthly_cny * weights["人民币存款"] / 100.0,
        return_set["人民币存款"][scenario] / 100.0, months
    )
    usd_cash_path = monthly_future_value(
        investable * weights["美元存款"] / 100.0 / fx_start,
        monthly_cny * weights["美元存款"] / 100.0 / fx_start,
        return_set["美元存款"][scenario] / 100.0, months
    ) * fx_end

    voo_monthly = monthly_cny * weights["VOO（标普500）"] / 100.0 / fx_start + monthly_voo_usd
    qqqm_monthly = monthly_cny * weights["QQQM（纳斯达克100）"] / 100.0 / fx_start + monthly_qqqm_usd
    voo_initial = investable * weights["VOO（标普500）"] / 100.0 / fx_start + initial_voo_usd
    qqqm_initial = investable * weights["QQQM（纳斯达克100）"] / 100.0 / fx_start + initial_qqqm_usd

    voo_net = return_set["VOO（标普500）"][scenario] / 100.0 - expense_rates.get("VOO（标普500）", 0.0) / 100.0
    qqqm_net = return_set["QQQM（纳斯达克100）"][scenario] / 100.0 - expense_rates.get("QQQM（纳斯达克100）", 0.0) / 100.0

    voo_path = monthly_future_value(
        voo_initial, voo_monthly, voo_net, months,
        monthly_fee=transaction_fee_usd if voo_monthly > 0 else 0.0
    ) * fx_end
    qqqm_path = monthly_future_value(
        qqqm_initial, qqqm_monthly, qqqm_net, months,
        monthly_fee=transaction_fee_usd if qqqm_monthly > 0 else 0.0
    ) * fx_end

    total = rmb_path + usd_cash_path + voo_path + qqqm_path
    if annual_account_fee_cny:
        total = np.maximum(0.0, total - np.arange(months + 1) * annual_account_fee_cny / 12.0)

    contributed = (
        float(principal_cny) + float(monthly_cny) * months
        + (initial_voo_usd + initial_qqqm_usd
           + (monthly_voo_usd + monthly_qqqm_usd) * months) * fx_start
    )
    return {
        "total": total,
        "months": months,
        "initial_cost": initial_cost,
        "contributed": contributed,
        "final": float(total[-1]),
        "gain": float(total[-1] - contributed),
    }

def build_return_set(base, bull, bear):
    return {asset: (base[asset], bull[asset], bear[asset]) for asset in ASSETS}

# ----------------------------- Header ---------------------------------------

st.markdown(f"""
<div class="hero">
  <div style="font-size:.82rem;font-weight:700;letter-spacing:.05em;color:#b9dbe8">
    PERSONAL FINANCE · SCENARIO LAB
  </div>
  <h1>{tr("app_title")}</h1>
  <p>{tr("app_subtitle")}</p>
</div>
""", unsafe_allow_html=True)

st.warning(tr("disclaimer"))

tabs = st.tabs([
    tr("tab_home"), tr("tab_dca"), tr("tab_returns"),
    tr("tab_costs"), tr("tab_compliance"), tr("tab_risk")
])

# ----------------------------- Page 1: simple controls ----------------------
with tabs[0]:
    st.markdown(f"### {tr('funding_heading')}")
    pcol, ycol = st.columns([2, 1])
    with pcol:
        principal = st.slider(
            tr("principal"),
            min_value=10000, max_value=5000000, value=300000, step=10000,
            format="¥%d"
        )
    with ycol:
        years = st.slider(tr("years"), min_value=1, max_value=40, value=20, step=1)

    st.markdown(f"### {tr('allocation_heading')}")
    st.caption(tr("allocation_intro"))
    equity_share = st.slider(tr("equity_slider"), 0, 100, 50, 1, format="%d%%")
    voo_share_in_equity = st.slider(tr("voo_slider"), 0, 100, 75, 1, format="%d%%")
    usd_share_in_cash = st.slider(tr("usd_cash_slider"), 0, 100, 40, 1, format="%d%%")

    weights = weights_from_sliders(equity_share, voo_share_in_equity, usd_share_in_cash)
    allocation_cols = st.columns(4)
    for col, asset in zip(allocation_cols, ASSETS):
        col.metric(ASSET_LABELS[asset], f"{weights[asset]:.1f}%", fmt_money(principal * weights[asset] / 100.0))

    alloc_fig = go.Figure(go.Pie(
        labels=[ASSET_LABELS[a] for a in ASSETS],
        values=[weights[a] for a in ASSETS],
        hole=0.62,
        textinfo="label+percent",
        sort=False,
    ))
    alloc_fig.update_layout(
        height=300, margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
        annotations=[dict(text=tr("allocation_center"), x=.5, y=.5, showarrow=False,
                          font=dict(size=17, color="#26384a"))]
    )
    st.plotly_chart(alloc_fig, width="stretch")
    st.caption(tr("auto_cash_note"))

# ----------------------------- Page 2: DCA settings -------------------------
with tabs[1]:
    st.markdown(f"### {tr('dca_heading')}")
    st.caption(tr("dca_intro"))
    dca_col1, dca_col2 = st.columns(2)
    with dca_col1:
        st.markdown(f"#### {tr('asset_voo')}")
        initial_voo = st.number_input(tr("voo_initial"), 0.0, 10000000.0, 0.0, 100.0, key="initial_voo")
        monthly_voo = st.number_input(tr("voo_monthly"), 0.0, 100000.0, 0.0, 10.0, key="monthly_voo")
    with dca_col2:
        st.markdown(f"#### {tr('asset_qqqm')}")
        initial_qqqm = st.number_input(tr("qqqm_initial"), 0.0, 10000000.0, 0.0, 100.0, key="initial_qqqm")
        monthly_qqqm = st.number_input(tr("qqqm_monthly"), 0.0, 100000.0, 0.0, 10.0, key="monthly_qqqm")
    monthly_cny = st.number_input(tr("monthly_cny"), 0.0, 1000000.0, 0.0, 500.0, key="monthly_cny")
    st.caption(tr("period_caption").format(years=years, months=years * 12))
    dca_total_usd = initial_voo + initial_qqqm + (monthly_voo + monthly_qqqm) * years * 12
    dca_metrics = st.columns(3)
    dca_metrics[0].metric(tr("monthly_etf"), fmt_money(monthly_voo + monthly_qqqm, "USD"))
    dca_metrics[1].metric(tr("etf_total"), fmt_money(dca_total_usd, "USD"))
    dca_metrics[2].metric(tr("monthly_cny_metric"), fmt_money(monthly_cny))

# ----------------------------- Page 3: return assumptions -------------------
with tabs[2]:
    st.markdown(f"### {tr('returns_heading')}")
    st.caption(tr("returns_caption"))
    base_returns, bull_returns, bear_returns = {}, {}, {}
    for asset in ASSETS:
        defaults = DEFAULT_RETURNS[asset]
        with st.expander(ASSET_LABELS[asset], expanded=asset.startswith("VOO") or asset.startswith("QQQM")):
            r1, r2, r3 = st.columns(3)
            base_returns[asset] = r1.number_input(tr("base_return"), -50.0, 50.0,
                                                  float(defaults["base"]), 0.5, key=f"base_{asset}")
            bull_returns[asset] = r2.number_input(tr("bull_return"), -50.0, 60.0,
                                                  float(defaults["bull"]), 0.5, key=f"bull_{asset}")
            bear_returns[asset] = r3.number_input(tr("bear_return"), -80.0, 50.0,
                                                  float(defaults["bear"]), 0.5, key=f"bear_{asset}")
    st.markdown(f"#### {tr('expense_heading')}")
    f1, f2 = st.columns(2)
    voo_expense = f1.number_input(tr("voo_expense"), 0.0, 5.0, 0.03, 0.01)
    qqqm_expense = f2.number_input(tr("qqqm_expense"), 0.0, 5.0, 0.15, 0.01)
    expense_rates = {"VOO（标普500）": voo_expense, "QQQM（纳斯达克100）": qqqm_expense}

# ----------------------------- Page 4: costs/tax ----------------------------
with tabs[3]:
    st.markdown(f"### {tr('cost_heading')}")
    fxcol1, fxcol2 = st.columns(2)
    with fxcol1:
        fx_start = st.number_input(tr("fx_current"), 4.0, 10.0, 7.15, 0.01)
        fx_cny_hkd = st.number_input(tr("fx_cny_hkd"), 0.5, 2.0, 1.08, 0.001)
        fx_hkd_usd = st.number_input(tr("fx_hkd_usd"), 0.05, 0.20, 0.128, 0.001)
    with fxcol2:
        fx_end_base = st.number_input(tr("fx_base"), 4.0, 10.0, 7.15, 0.01)
        fx_end_bull = st.number_input(tr("fx_bull"), 4.0, 10.0, 7.35, 0.01)
        fx_end_bear = st.number_input(tr("fx_bear"), 4.0, 10.0, 6.85, 0.01)
    st.markdown(f"#### {tr('fees_heading')}")
    c1, c2, c3 = st.columns(3)
    fx_spread = c1.number_input(tr("fx_spread"), 0.0, 10.0, 0.30, 0.05)
    remittance_fee = c2.number_input(tr("remittance_fee"), 0.0, 100000.0, 100.0, 10.0)
    annual_account_fee = c3.number_input(tr("account_fee"), 0.0, 100000.0, 0.0, 10.0)
    c4, c5 = st.columns(2)
    transaction_fee_usd = c4.number_input(tr("transaction_fee"), 0.0, 1000.0, 0.0, 0.5)
    tax_rate = c5.number_input(tr("tax_rate"), 0.0, 100.0, 0.0, 0.5, help=tr("tax_help"))
    st.markdown(f"#### {tr('fx_compare_heading')}")
    st.caption(tr("fx_compare_caption"))

# ----------------------------- Page 5: compliance ---------------------------
with tabs[4]:
    st.markdown(f"### {tr('compliance_heading')}")
    st.warning(tr("compliance_warning"))
    st.markdown(f"#### {tr('checklist_heading')}")
    compliance_items = [tr(f"check{i}") for i in range(1, 7)]
    completed = 0
    for i, item in enumerate(compliance_items):
        completed += int(st.checkbox(item, key=f"compliance_{i}"))
    st.caption(tr("checks_completed").format(done=completed, total=len(compliance_items)))
    st.markdown(f"#### {tr('official_links')}")
    for idx, (title, url) in enumerate(POLICY_LINKS):
        st.markdown(f"- [{policy_title(idx, title)}]({url})")
    st.caption(tr("policy_note"))

# ----------------------------- Page 6: risk & methodology --------------------
with tabs[5]:
    st.markdown(f"### {tr('risk_heading')}")
    st.caption(tr("risk_intro"))
    stress_voo = st.slider(tr("stress_voo"), -80, 0, -30)
    stress_qqqm = st.slider(tr("stress_qqqm"), -90, 0, -40)
    stress_fx = st.slider(tr("stress_fx"), -30, 30, 5)
    st.markdown(f"### {tr('method_heading')}")
    for bullet in TEXT.get(LANG, {}).get("method_bullets", [
        "首页提供初始本金、期限和三个比例滑块；人民币存款为自动计算的剩余比例。",
        "美元存款、VOO、QQQM先按当前 USD/CNY 换算投入，再按所选情景的期末 USD/CNY 折算回人民币。",
        "VOO/QQQM基金费率从假设年化回报中扣除；定投交易佣金按每月每只定投ETF简化扣除。",
        "定投按月末投入；不模拟每日价格和真实交易撮合。",
        "模型不包含通胀、股息税、动态再平衡、随机市场波动、最大回撤和资产相关性。",
        "税务部分为用户自填税负的简化敏感性估算，不是实际应纳税额。",
    ]):
        st.markdown(f"- {bullet}")
    st.markdown(f"### {tr('privacy_heading')}")
    st.write(tr("privacy1"))
    st.write(tr("privacy2"))

# ----------------------------- Calculations ---------------------------------
return_set = build_return_set(base_returns, bull_returns, bear_returns)
expense_rates = {"VOO（标普500）": voo_expense, "QQQM（纳斯达克100）": qqqm_expense}
scenario_fx = [fx_end_base, fx_end_bull, fx_end_bear]
scenario_names = [tr("scenario_base"), tr("scenario_bull"), tr("scenario_bear")]

def calc(weights, scenario):
    return portfolio_path(
        principal_cny=principal,
        monthly_cny=monthly_cny,
        years=years,
        weights=weights,
        return_set=return_set,
        scenario=scenario,
        fx_start=fx_start,
        fx_end=scenario_fx[scenario],
        fx_spread_pct=fx_spread,
        remittance_fee_cny=remittance_fee,
        annual_account_fee_cny=annual_account_fee,
        monthly_voo_usd=monthly_voo,
        monthly_qqqm_usd=monthly_qqqm,
        initial_voo_usd=initial_voo,
        initial_qqqm_usd=initial_qqqm,
        transaction_fee_usd=transaction_fee_usd,
        expense_rates=expense_rates,
    )

custom_results = [calc(weights, s) for s in range(3)]

# ----------------------------- Page 1: charts/results -----------------------
with tabs[0]:
    st.markdown("---")
    st.markdown(f"### {tr('comparison_heading')}")
    st.caption(tr("comparison_caption"))
    strategy_keys = {
        "偏稳健组合": "strategy_conservative",
        "均衡组合": "strategy_balanced",
        "权益偏高组合": "strategy_growth",
        "当前自定义组合": "strategy_custom",
    }
    presets = {
        "偏稳健组合": {
            "人民币存款": 60.0, "美元存款": 30.0,
            "VOO（标普500）": 8.0, "QQQM（纳斯达克100）": 2.0,
        },
        "均衡组合": {
            "人民币存款": 30.0, "美元存款": 20.0,
            "VOO（标普500）": 37.5, "QQQM（纳斯达克100）": 12.5,
        },
        "权益偏高组合": {
            "人民币存款": 10.0, "美元存款": 10.0,
            "VOO（标普500）": 52.5, "QQQM（纳斯达克100）": 27.5,
        },
    }
    strategy_outputs = {name: calc(w, 0) for name, w in presets.items()}
    strategy_outputs["当前自定义组合"] = custom_results[0]

    x_years = np.arange(years + 1)
    fig = go.Figure()
    for name in ["偏稳健组合", "均衡组合", "权益偏高组合", "当前自定义组合"]:
        result = strategy_outputs[name]
        annual_values = result["total"][::12][:years + 1]
        if len(annual_values) < years + 1:
            annual_values = np.append(annual_values, result["total"][-1])
        display_name = tr(strategy_keys[name])
        fig.add_trace(go.Scatter(
            x=x_years, y=annual_values, mode="lines", name=display_name,
            line=dict(width=3 if name == "当前自定义组合" else 2),
            hovertemplate=tr("chart_hover") + f"<extra>{display_name}</extra>"
        ))

    for scenario, line_dash, label_key in [
        (2, "dash", "scenario_bear"), (1, "dash", "scenario_bull")
    ]:
        result = custom_results[scenario]
        annual_values = result["total"][::12][:years + 1]
        if len(annual_values) < years + 1:
            annual_values = np.append(annual_values, result["total"][-1])
        label = f"{tr('strategy_custom')} · {tr(label_key)}"
        fig.add_trace(go.Scatter(
            x=x_years, y=annual_values, mode="lines", name=label,
            line=dict(width=1.8, dash=line_dash),
            hovertemplate=tr("chart_hover") + f"<extra>{label}</extra>"
        ))
    fig.update_layout(
        height=480, xaxis_title=tr("xaxis"), yaxis_title=tr("yaxis"),
        hovermode="x unified", legend=dict(orientation="h", y=1.13),
        margin=dict(l=10, r=20, t=45, b=10), yaxis_tickformat=",.0f"
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown(f"### {tr('final_heading')}")
    k1, k2, k3 = st.columns(3)
    metric_labels = [tr("scenario_base_end"), tr("scenario_bull_end"), tr("scenario_bear_end")]
    for col, result, label in zip([k1, k2, k3], custom_results, metric_labels):
        col.metric(label, fmt_money(result["final"]),
                   tr("gain_delta").format(gain=result["gain"]))
    st.caption(tr("scenario_note"))

    rows = []
    for name, result in strategy_outputs.items():
        w = weights if name == "当前自定义组合" else presets[name]
        pess = custom_results[2]["final"] if name == "当前自定义组合" else calc(w, 2)["final"]
        bull = custom_results[1]["final"] if name == "当前自定义组合" else calc(w, 1)["final"]
        rows.append({
            tr("strategy_col"): tr(strategy_keys[name]),
            tr("cny_col"): f'{w["人民币存款"]:.1f}%',
            tr("usd_col"): f'{w["美元存款"]:.1f}%',
            tr("voo_col"): f'{w["VOO（标普500）"]:.1f}%',
            tr("qqqm_col"): f'{w["QQQM（纳斯达克100）"]:.1f}%',
            tr("pess_end"): pess,
            tr("base_end"): result["final"],
            tr("bull_end"): bull,
        })
    strategy_df = pd.DataFrame(rows)
    st.markdown(f"### {tr('table_heading')}")
    st.dataframe(strategy_df.style.format({
        tr("pess_end"): "¥{:,.0f}",
        tr("base_end"): "¥{:,.0f}",
        tr("bull_end"): "¥{:,.0f}",
    }), width="stretch", hide_index=True)
    st.download_button(
        tr("download_csv"),
        strategy_df.to_csv(index=False).encode("utf-8-sig"),
        "family_asset_strategy_comparison.csv",
        "text/csv"
    )

# ----------------------------- Page 2: DCA results --------------------------
with tabs[1]:
    st.markdown("---")
    st.markdown(f"### {tr('dca_results_heading')}")
    dca_results = [calc(weights, s) for s in range(3)]
    dca_cols = st.columns(3)
    dca_labels = [tr("scenario_base_end"), tr("scenario_bull_end"), tr("scenario_bear_end")]
    for col, result, label in zip(dca_cols, dca_results, dca_labels):
        col.metric(label, fmt_money(result["final"]))
    st.caption(tr("dca_results_caption"))

# ----------------------------- Page 4: cost/tax outputs ---------------------
with tabs[3]:
    cny_to_hkd = principal * fx_cny_hkd
    usd_via_hkd = cny_to_hkd * fx_hkd_usd
    usd_direct = principal / fx_start
    x1, x2, x3 = st.columns(3)
    x1.metric(tr("currency_via_hkd"), fmt_money(usd_via_hkd, "USD", 2))
    x2.metric(tr("currency_direct"), fmt_money(usd_direct, "USD", 2))
    x3.metric(tr("currency_difference"), fmt_money(usd_via_hkd - usd_direct, "USD", 2))
    st.caption(tr("fx_arithmetic_note"))

    base_result = custom_results[0]
    foreign_amount = principal * (
        weights["美元存款"] + weights["VOO（标普500）"] + weights["QQQM（纳斯达克100）"]
    ) / 100.0
    cost_rows = [
        (tr("conversion_fee_row"), foreign_amount * fx_spread / 100.0),
        (tr("remittance_fee_row"), remittance_fee),
        (tr("account_fee_row"), annual_account_fee * years),
        (tr("commission_row"), transaction_fee_usd * ((monthly_voo > 0) + (monthly_qqqm > 0)) * years * 12 * fx_start),
        (tr("expense_row"), 0.0),
    ]
    st.markdown(f"### {tr('cost_estimate_heading')}")
    amount_col = tr("amount_col")
    item_col = tr("item_col")
    st.dataframe(pd.DataFrame(cost_rows, columns=[item_col, amount_col]).style.format(
        {amount_col: "¥{:,.2f}"}
    ), width="stretch", hide_index=True)
    tax_estimate = max(0.0, base_result["final"] - base_result["contributed"]) * tax_rate / 100.0
    st.markdown(f"### {tr('tax_scenario_heading')}")
    t1, t2 = st.columns(2)
    t1.metric(tr("tax_amount"), fmt_money(tax_estimate))
    t2.metric(tr("after_tax_value"), fmt_money(base_result["final"] - tax_estimate))
    st.warning(tr("tax_disclaimer"))

# ----------------------------- Page 6: risk outputs -------------------------
with tabs[5]:
    equity_weight = weights["VOO（标普500）"] + weights["QQQM（纳斯达克100）"]
    cash_weight = weights["人民币存款"] + weights["美元存款"]
    usd_weight = weights["美元存款"] + equity_weight
    st.markdown(f"#### {tr('risk_current')}")
    if equity_weight >= 70:
        st.info(tr("risk_high_equity"))
    elif equity_weight >= 40:
        st.info(tr("risk_mid_equity"))
    else:
        st.info(tr("risk_low_equity"))
    if weights["QQQM（纳斯达克100）"] >= 20:
        st.info(tr("risk_qqqm"))
    if usd_weight >= 50:
        st.info(tr("risk_usd"))
    if cash_weight < 20:
        st.info(tr("risk_liquidity"))

    stress_loss = (
        principal * weights["VOO（标普500）"] / 100.0
        * ((1 + stress_voo / 100.0) * (1 + stress_fx / 100.0) - 1)
        + principal * weights["QQQM（纳斯达克100）"] / 100.0
        * ((1 + stress_qqqm / 100.0) * (1 + stress_fx / 100.0) - 1)
        + principal * weights["美元存款"] / 100.0 * stress_fx / 100.0
    )
    st.metric(tr("stress_pnl"), fmt_money(stress_loss),
              f"{stress_loss / principal * 100 if principal else 0:+.2f}%")
    st.caption(tr("stress_note"))

# ----------------------------- Footer ---------------------------------------
st.markdown("---")
st.caption(tr("disclaimer"))

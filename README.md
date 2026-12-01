# 家庭资产配置实验室 | Family Asset Allocation Lab

一个基于 **Python + Streamlit** 的个人家庭资产配置与长期收益情景模拟工具。通过滑块调整资金规模、投资期限和资产比例，比较不同配置策略的长期资产变化，并进一步模拟 VOO / QQQM 定投、换汇成本、税务假设及组合压力情景。

**界面语言：简体中文 · English · 日本語**

> 本项目仅用于个人教育、预算规划和情景模拟，不构成投资、证券、法律、税务或外汇业务建议。模型中的收益率、汇率、费用和税务参数均为用户输入的假设，不代表未来表现或实际应纳税额。ETF 不保本，可能发生本金损失。

---

## 主要功能

### 1. 首页资产配置与策略比较

首页以滑块为主要交互方式，尽量减少手动输入：

- 设置初始投入资金。
- 设置投资期限。
- 调整股票 ETF 总比例。
- 调整股票部分中 VOO 与 QQQM 的比例。
- 调整存款部分中美元存款的比例。
- 人民币存款作为剩余比例自动计算，四类资产合计始终为 100%。

首页提供不同组合的长期增长曲线和期末资产对照表，包括：

- 偏稳健组合
- 均衡组合
- 权益偏高组合
- 当前自定义组合

自定义组合还会展示基准、乐观和悲观情景。策略比较表支持导出 CSV。

### 2. 支持的资产类别

| 资产类别 | 说明 |
|---|---|
| 人民币存款 | 以人民币计价的存款类资产 |
| 美元存款 | 以美元计价的存款类资产 |
| VOO | Vanguard S&P 500 ETF，标普 500 指数 ETF |
| QQQM | Invesco NASDAQ-100 ETF，纳斯达克 100 指数 ETF |

本版本不包含沪深 300 指数基金。

### 3. VOO / QQQM 定投模拟

可分别设置：

- VOO 初始专项投入金额（USD）。
- VOO 每月定投金额（USD）。
- QQQM 初始专项投入金额（USD）。
- QQQM 每月定投金额（USD）。
- 每月额外投入人民币金额（CNY）。

定投金额会叠加在首页资产配置所分配的资金之上。请留意首页配置金额与专项定投金额之间的关系，避免重复计算自己原本打算投入的资金。

### 4. 收益率与费用假设

可以分别调整各类资产的：

- 基准年化回报率
- 乐观情景年化回报率
- 悲观情景年化回报率

并设置 VOO、QQQM 的年度基金费用率。

### 5. 汇率与交易成本

支持输入以下汇率假设：

- 当前 USD/CNY
- CNY/HKD
- HKD/USD
- 基准、乐观、悲观情景下的期末 USD/CNY

支持模拟以下成本：

- 外币资产换汇点差 / 损耗
- 跨境汇款固定费用
- 年度账户 / 托管费用
- ETF 定投交易佣金
- ETF 年度费用率

汇率路径比较只进行数学换算，不代表某条跨境资金路径一定可以办理，也不代表银行实际成交报价。

### 6. 税务情景估算

用户可以输入一个假设税负比例，查看其对模拟期末资产的敏感性影响。

该功能是高度简化的演示模型，不区分利息、股息红利、证券转让所得等税务类别，不自动判断税务居民身份，也不替代正式税务计算或申报。

### 7. 合规信息与风险提示

- 提供购汇、跨境汇款和境外所得相关的官方资料入口。
- 提供交易前自检清单。
- 根据资产配置比例生成组合风险提示。
- 支持设置 VOO、QQQM 和汇率的假设冲击，观察静态压力情景下的影响。

自检清单仅供个人核对，不代表银行或监管机构已批准任何交易。

---

## 界面语言

应用内置三种界面语言，可在页面顶部切换：

| 语言 | 选项 |
|---|---|
| 简体中文 | 简体中文 |
| English | English |
| 日本語 | 日本語 |

语言切换仅改变界面显示，不改变资产配置、收益率和复利计算逻辑。

---

## 技术栈

- Python 3.10
- Streamlit
- NumPy
- Pandas
- Plotly
- PyInstaller（Windows EXE 打包）

---

## 安装与运行

建议使用独立的 Conda 环境，避免与 PyTorch、TensorFlow、MONAI 等医学 AI 项目的大型依赖发生冲突。

### 1. 克隆仓库

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_REPOSITORY_FOLDER>
```

将上面的仓库地址和文件夹名称替换为你自己的 GitHub 仓库信息。

### 2. 创建 Python 环境

```bash
conda create -n familyasset python=3.10 -y
conda activate familyasset
```

也可以使用其他 Python 3.10 环境；本项目的依赖范围以 `requirements.txt` 为准。

### 3. 安装依赖

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. 启动应用

```bash
streamlit run family_asset_planner_v7.py
```

Streamlit 启动后会在终端显示本地访问地址，通常为：

```text
http://localhost:8501
```

---

## Windows EXE 打包

仓库提供 `build_v7.py`，用于在 Windows 环境中通过 PyInstaller 构建本地应用。

### 1. 准备独立打包环境

```bash
conda create -n familyasset python=3.10 -y
conda activate familyasset
```

### 2. 安装依赖

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. 执行打包

```bash
python build_v7.py
```

打包脚本默认采用 PyInstaller `onedir` 模式，并会尝试：

- 提高 PyInstaller 分析阶段的递归限制。
- 收集 Streamlit、Plotly 等运行所需资源。
- 排除应用不使用的 PyTorch、TensorFlow、SciPy、IPython、pytest 等可选模块。
- 生成 Windows 启动批处理文件和运行说明。
- 将发布目录压缩为 ZIP 文件。

预计输出结构：

```text
dist/
└── FamilyAssetPlanner/
    ├── FamilyAssetPlanner.exe
    ├── _internal/
    ├── 启动家庭资产配置实验室.bat
    └── 运行说明.txt

FamilyAssetPlanner_Windows.zip
```

**注意：** `onedir` 模式需要整体分发 `FamilyAssetPlanner` 文件夹，不能只复制 EXE 文件。打包结果应在目标 Windows 电脑上实际启动测试后再发布。

---

## 模型计算口径与局限

本项目采用简化的确定性情景模型，主要计算逻辑如下：

1. 初始本金按照首页设置的资产比例分配。
2. 年化收益率转换为月收益率，按月复利计算。
3. 月度追加资金按月末投入方式计入。
4. 美元资产按用户输入的起始 USD/CNY 汇率换算投入，并按对应情景的期末 USD/CNY 汇率折算回人民币。
5. VOO / QQQM 的基金费用率从假设年化回报率中扣除。
6. ETF 定投佣金、换汇点差、汇款固定费用及年度账户费用按用户录入的参数进行简化估算。

当前版本**不包含**：

- 实时或历史行情自动下载与历史回测。
- 蒙特卡洛模拟或统计学意义上的概率区间。
- 真实的每日价格路径、波动聚集和最大回撤建模。
- 资产间相关性、动态再平衡和自动交易。
- 通胀及未来购买力折算。
- 完整的股息预扣税、税务居民身份判断、境外税额抵免和正式税务申报计算。
- 对跨境资金用途、银行审核或监管许可的自动法律判断。

基准、乐观和悲观曲线是用户输入假设的情景输出，**不是收益保证，也不是统计学置信区间或最大 / 最小收益边界**。

---

## 合规与免责声明

本工具不连接银行或券商账户、不自动下单，也不提供资金跨境操作功能。

关于外汇便利化额度、购汇用途、汇款渠道、境外投资限制、税务居民身份、境外所得申报和 CRS / AEOI 等事项，用户应以适用地区的现行法律法规、主管机关发布的信息及银行实际审核要求为准。

本软件提供的政策链接仅作为信息查阅入口。政策可能变化，链接内容不构成法律意见。实际交易前请自行核实，并在必要时咨询银行、税务或法律专业人士。

使用者应自行判断模型假设是否适合自己的情况，并独立承担基于模拟结果作出的决策后果。

---

## 隐私说明

本项目按本地 Streamlit 应用设计，不要求用户登录，不连接银行或券商账户，也不主动上传用户输入的资产配置数据。

请勿在公开 GitHub 仓库中提交个人资产记录、银行账户信息、交易凭证、税务资料、API 密钥或其他敏感信息。

---

## 项目结构

```text
.
├── family_asset_planner_v7.py   # Streamlit 主程序
├── requirements.txt             # Python 运行与打包依赖
├── build_v7.py                  # Windows PyInstaller 打包脚本
└── README.md                    # 项目说明
```

---

## License

本仓库尚未在 README 中声明开源许可证。公开发布前，请根据自己的发布意愿添加相应的 `LICENSE` 文件；在没有许可证的情况下，其他用户不应默认拥有复制、修改或再分发代码的授权。

---

## English

**Family Asset Allocation Lab** is a Python/Streamlit application for educational household portfolio allocation and long-term scenario analysis. It supports Simplified Chinese, English, and Japanese interfaces; allocation sliders; strategy comparisons; VOO and QQQM recurring-investment scenarios; FX and cost assumptions; simplified tax sensitivity analysis; compliance reference links; and portfolio stress scenarios.

It is a deterministic educational simulator, not an investment, legal, tax, or foreign-exchange advisory service. Scenario outputs are assumptions, not forecasts or guarantees.

## 日本語

**家庭資産配分ラボ（Family Asset Allocation Lab）** は、Python と Streamlit を使用した、個人向けの資産配分・長期シナリオ分析ツールです。簡体字中国語、英語、日本語に対応し、資産配分スライダー、投資戦略の比較、VOO / QQQM の積立シミュレーション、為替・取引コストの仮定、簡易税務シナリオ、コンプライアンス参考情報、ストレスシナリオを提供します。

本ツールは教育・シミュレーション目的であり、投資・法律・税務・外国為替に関する助言ではありません。シナリオ結果は仮定に基づくもので、将来の成果を保証するものではありません。

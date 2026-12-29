# ClosureLens Review Engine 核心引擎

獨立 Engine 2.2.0，新增本機唯讀 MCP 及 SOC evidence-review Skill，源自 ClosureLens v2.1.0。此 repo 的原創程式碼採用 Apache-2.0，第三方材料保留原授權；完整 Dashboard 不在此 repo，原有授權維持不變。未發布至 PyPI。

**本機 MCP + Skill：** 原有 CLI、Library 同授權不變。預設只可讀取六個內置合成案例；操作員須明確啟用及授權才可傳入個案 JSON，不支援任意檔案、直接 SIEM 連線或結案動作。[設定與驗證](docs/MCP.md)。

適合 SOC 分析員將已正規化的合成證據做離線核查：比較原始和最新覆核時點、按來源及事件 ID 去重、核對證據覆蓋及引證，列出需要人工覆核的阻塞項目。

安裝需 Python 3.12+，建議使用獨立虛擬環境：

```sh
python -m pip install .
closurelens-review "examples/01 Late evidence.json"
```

預期：兩項聲明、一項支持、一項改變、兩個阻塞，狀態 pending。成功退出只代表完成分析，不代表個案可結案。輸出 JSON 未遮罩，不要分享真實事件、公司名稱或敏感識別資料。

```sh
python -W error -m unittest -v test_standalone test_examples
python -m pip wheel --no-deps --wheel-dir dist .
python verify_wheel.py dist
```

詳細語義見 [Engine 文件](docs/ENGINE.md)。本套件沒有 Dashboard、SIEM 連線器、AI 模型或自動結案操作。完整產品原有授權不變。

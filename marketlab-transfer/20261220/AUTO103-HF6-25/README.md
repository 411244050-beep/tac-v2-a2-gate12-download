# AUTO103 HF6-25 关闭交易候选适配说明
仅限隔离核查，禁止读取账户、接触运行实例、下单、撤单、推送、试运行、部署、打开交易开关。禁止覆盖已有版本。若获得另存授权，只能用独立策略 ID st_rank48_auto103_hf6_25。未授权保存时仅在工作副本校验。

1. 核对 strategy.py，126931 字节，126607 字符，SHA256 5e5755ff44dd3f665f2155e9d7c1cec0004ecd6f566fe755179690b49a74c28d。EXECUTION_ENABLED=False，单一 execute_strategy 工作流。禁止改源码。只读备份 HF6-20 r1，其 strategy.py 哈希 ce87baa406d3b8c5dbd4d54b62374fc6fc05c31aa701c40270fcf13214d7c35c，spec.yaml 哈希 af57daa0cfcefcb69ee44c162ee845031d033d1a3a0e88db4c4b4f5786db4e3a。不符即停。
2. 对照 HF6-20 r1 适配 spec 工作副本，核实 92 处显式节点赋值。保留原条件执行和提前返回。新增 last_open、last_algo、last_pos 仅在成功准备 ENTRY 后依次执行，均为 seg=23，在最终校验及 persist_unsent_entry 或 entry_open 之前。更新原四个首读账户节点 seg=0，四个 slot 账户节点 seg=1。seg 仅为本地检查点参数。核实两种读取函数 step_key 可区分步骤，行情键包含市场、合约、周期和 seg。禁止改 SDK 或导入私有接口。
3. 断网验证平台原始返回不带 complete 时，risk_type=positions 加 records，以及 order_scope=futures_open / futures_algo_open 加 orders 可通过空仓检查。缺类型、错类型、错误、截断、分页未完、已有同币持仓或挂单必须拦截。明确 complete=True 的旧格式允许不带类型，但类型如存在须一致。检查 account_info 与其他节点兼容性。未能证实的完整性不能写成保证。
4. 执行代码和规格静态校验，记录映射与警告、节点边数、源码与 spec 哈希。工作区还原原件。若阻断，报告证据和最小方案。禁止自动重调开仓补挂止损、跨版本接管、跳写历史日志。UNKNOWN 保护恢复与 GAP 自动恢复仍未接入。

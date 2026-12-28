# Design — skillscope

## 设计身份

**证据式输出**：每条结论必须带 `file:line`（或 `task:line` / `skill:line` / `ledger:line`）
与规则 ID，让结论可复核而非被信任。

**静默即失败**：跳过、返回零结果、无上限输出，都比显式报错更危险。
所有跳过路径都产出可见提示，输出有上限且写出被抑制数量。

**text/json 双出口共用同一份 Report**：两个出口必须给出同一结论，
避免「同一命令一个退出码一个裸栈」。

**零第三方依赖**：能在标准库内实现的解析不引第三方包。

## 规则表

| 规则 ID | 级别 | 说明 |
|---|---|---|
| `SS001` | critical | 技能使用了清单未声明的运行时依赖 |
| `SS002` | high | 技能访问声明范围之外的文件路径 |
| `SS003` | high | 技能未声明即开启网络出口 |
| `SS004` | medium | 技能版本缺失或未钉版本 |
| `SS005` | medium | 技能读取凭据或密钥路径 |
| `SS006` | low | 技能包无任何能力声明 |

## 数据流

```
config/skillscope.json  →  analyze()  →  Report  →  text / json 渲染  →  --fail-on 门禁
```

`analyze()` 是纯函数，输入 dict 输出 Report，无副作用，便于测试。

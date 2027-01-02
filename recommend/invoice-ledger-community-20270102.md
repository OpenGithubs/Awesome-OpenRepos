## 📌 项目信息

**项目名称**　invoice-ledger-community（票册社区版）

**项目地址**　[https://github.com/tudou123456/invoice-ledger-community](https://github.com/tudou123456/invoice-ledger-community)

**项目简介**　用 Excel 管理票款的小团队，可以按客户或供应商核对跨月往来，查看发票原件，导出对账单。MIT 开源，支持本地部署。

## ✍️ 推荐原因

我想自荐一下票册。收款表按到账日期记，开票表按发票日期记，两张表按月相减很容易漏掉上月预收的款。票册把两类记录排在同一张对账单上，保留期初差额，按发生日逐笔更新累计差额。例如，上月预收 3 万元，本月开票 10 万元、到账 7 万元，这个客户的期末差额就是零。要确认一笔款对应哪张发票，还可以点回原单核对。

导入收付款时能调整列映射、检查疑似重复项。确认请求带有唯一编号，网络中断后可在原窗口重试。项目用 TypeScript、React、Node.js 和 SQLite 实现，提供一套独立演示账本。

## 🔗 站外链接

| 内容 | 链接 |
| --- | --- |
| 免安装示例 | [试一下跨月对账](https://tudou123456.github.io/invoice-ledger-community/) |
| 视频介绍 | [25 秒图解](https://tudou123456.github.io/invoice-ledger-community/#video) |
| 下载 | [社区版 v0.1.0](https://github.com/tudou123456/invoice-ledger-community/releases/tag/v0.1.0) |

## 🖼️ 项目图片

![客户台账，按单位查看开票、收款与差额](https://tudou123456.github.io/invoice-ledger-community/img/customers.png)

![跨月对账单，含虚构的预收款、发票和尾款](https://tudou123456.github.io/invoice-ledger-community/img/statement.png)

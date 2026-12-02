# 订单发货造数

本文件用于创建订单后的仓库发货回调。需要发货的任务必须先按 `allocation-and-orders.md` 创建订单，并固定使用：

```text
comboGoodId = "58932622-05ef-4f51-997c-75a86e95b5df"
amount = 598
```

## 强制执行顺序

1. 创建订单并校验订单金额为 `598`。
2. 等待订单生成出库单。
3. 使用 `playwright-cli` 打开测试环境 Shadow 的 `发货管理 / 发货管理`：
   `https://shadow-test.yangcong345.com/shadow/#/delivery`。
4. 按订单号查询并展开订单，读取真实的**出库单号**，作为回调的 `orderCode`。
5. 在该出库单详情或页面 Network 响应中读取仓库订单 ID，补充为回调的 `orderid`。必须使用该出库单对应的真实值，禁止复用示例值或把业务订单号当成 `orderid`。
6. 同时读取该出库单的实际 `extHouseId`、`warehouseId`、SKU 编码、`materialId`、数量等。组合商品有多个出库明细时，`orderItemlist` 和 `tmsItemList` 必须完整覆盖，不得只发送其中一个 SKU。
7. 平板商品必须补充未使用过的 SN：`orderItemlist[].tagList[].tag1` 与对应 `tmsItemList[].tagList[].tag1` 保持一致；非平板商品不传 `tagList`。
8. 顺丰或圆通任选其一，按下表填写物流字段，然后调用回调。
9. 回调成功后回到发货管理查询，确认发货状态和快递信息已更新。

## 快递字段

| 快递 | `extCarrierId` | `tmsSubOrder` / `tmsorder` |
| --- | --- | --- |
| 顺丰 | `SF` | 填写本次唯一的顺丰测试快递单号 |
| 圆通 | `1008882223` | 填写本次唯一的圆通测试快递单号 |

`tmsSubOrder` 与 `tmsorder` 使用同一个快递单号。不要复用历史订单中的快递单号。

## 发货回调

接口：

```text
POST http://warehouse.7to12/warehouse/dongguan/outorder/callback
Content-Type: text/plain; charset=UTF-8
```

以下是单个平板 SKU、顺丰快递的模板。所有尖括号字段都必须先从本次出库单详情/Network 回填，正文必须是合法 JSON，不能保留注释：

```bash
curl --location 'http://warehouse.7to12/warehouse/dongguan/outorder/callback' \
  --header 'Content-Type: text/plain; charset=UTF-8' \
  --data-raw '{
    "carrierId": "463584757300",
    "confirmType": 0,
    "custId": "120000045284",
    "doVolume": 0.001,
    "doWeight": 1.0,
    "extCarrierId": "ZTO",
    "extCustId": "120000045284",
    "extHouseId": "<出库单实际 extHouseId>",
    "extOrderType": "XSCK",
    "extStatus": "CHECK",
    "handoverStatus": "0",
    "logisticsFlag": "",
    "msgid": "<本次唯一 msgid>",
    "operateTime": "<当前时间 YYYY-MM-DD HH:mm:ss>",
    "operator": "test-agent",
    "orderCode": "<先查询得到的真实出库单号>",
    "orderItemlist": [
      {
        "actualQty": "<实际数量>",
        "expDate": "",
        "extStockId": "<出库单实际 extStockId>",
        "extmaterialId": "<出库单实际 SKU 编码>",
        "extmaterialName": "<出库单实际商品名>",
        "extorderItem": "1",
        "handoveredQty": 0,
        "handoveringQty": 0,
        "item": 1,
        "materType": "pad",
        "materialId": "<出库单实际 materialId>",
        "materialQuality": 0,
        "oriQty": 1,
        "pn": "1",
        "proDate": "",
        "stockId": "<出库单实际 stockId>",
        "tagList": [
          {
            "tag1": "<本次未使用的平板 SN>"
          }
        ],
        "unitCode": "GE",
        "volume": 0.001
      }
    ],
    "orderid": "<查询出库单后补充的真实仓库 orderid>",
    "packageCount": 1,
    "postIds": [
      "<本次唯一 postId>"
    ],
    "postOrderTime": "<当前时间 YYYY-MM-DD HH:mm:ss>",
    "sendStatus": "1",
    "shopId": "<出库单实际 shopId>",
    "shopName": "<出库单实际 shopName>",
    "status": "CHECK",
    "statusRemark": "复核",
    "tmslist": [
      {
        "boxId": "<本次唯一 boxId>",
        "carrierId": "",
        "carrierName": "顺丰快递",
        "sfAccount": "",
        "tmsItemList": [
          {
            "actualQty": "<实际数量>",
            "extmaterialId": "<与 orderItemlist 一致的实际 SKU 编码>",
            "extmaterialName": "<出库单实际商品名>",
            "item": 1,
            "materialId": "<与 orderItemlist 一致的 materialId>",
            "materialQuality": 0,
            "tagList": [
              {
                "tag1": "<与 orderItemlist 一致的平板 SN>"
              }
            ]
          }
        ],
        "tmsSubOrder": "<本次唯一顺丰测试快递单号>",
        "tmsorder": "<本次唯一顺丰测试快递单号>",
        "extCarrierId": "SF",
        "volume": 0.001,
        "weight": 1.0
      }
    ],
    "tradeId": "<本次业务订单 tradeId>",
    "warehouseId": "<出库单实际 warehouseId>"
  }'
```

## 成功判定与输出

- HTTP 状态为 `2xx`，且响应业务字段表示成功。
- 发货管理中目标订单不再停留在待发货/待推送状态。
- 页面显示的快递公司与快递单号和回调一致。
- 回报并记录：固定组合商品 ID、金额、业务订单号、`tradeId`、`orderCode`、`orderid`、实际 SKU、SN、快递公司、快递单号及回调结果摘要。

任一真实字段无法取得时立即停止，不得用示例中的历史 `orderCode`、`orderid`、SKU、SN 或物流单号猜测补齐。

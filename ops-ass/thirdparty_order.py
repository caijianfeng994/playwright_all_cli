import os

import requests

testBaseUrl = "http://growth-order-thirdparty.7to12"


def jd_order(orderId, ycSkuId):
    """
    京东商城订单接口
    :param jd_sku_id:京麦上的订单里的skuId
    :param yc_sku_code: shadow后台创建与京麦上价钱一致的组合商品
    :return:
    """
    url= "/growth-order-thirdparty/jd/try/order/test"
    body = {
            "id": orderId,
            "skuGroupId": ycSkuId
        }

    res = requests.post(url=testBaseUrl+url, json=body)
    print(res.text)
    print(res.status_code)
    return res.json()


def weidian_order(orderId, ycSkuId):
    """
    微店商城订单
            "id":"837390109311750",
        "shopId":"1836207821",
        "skuGroupId":"80b6f5a8-c841-475c-9ddf-2e1ddcd74519"
    :return:
    """
    url= "/growth-order-thirdparty/weidian/try/order/test"

    body = {
        "id": orderId,
        "shopId":"1836207821",
        "skuGroupId": ycSkuId
    }
    res = requests.post(url=testBaseUrl+url, json=body)
    print(res.text)
    print(res.status_code)



def doudian_order(orderId, ycSkuId):
    """
    抖店商城订单
    :return:
    """
    url = "/growth-order-thirdparty/dou-dian/try/order/test"
    body = {
        "id": orderId,
        "shopId":"144247392",
        "skuGroupId": ycSkuId
    }
    res = requests.post(url=testBaseUrl+url, json=body)
    print(res.text)
    print(res.status_code)


def tmall_order(orderId, ycSkuId):
    """
    天猫商城订单
    :param spuId: 父订单
    :param ycSkuId: 对应的组合商品id
    :return:
    """
    url = "/growth-order-thirdparty/tmall/try/order/test"
    body = {
        "tid": orderId,
        "skuGroupId": ycSkuId
    }
    res = requests.post(url=testBaseUrl+url, json=body)
    return res.json()


def shiPinHao_order(orderId, ycSkuId, shopId=None):
    """
    视频号订单
    由于线上1天1刷新，所以token需要定时更新，不容易实现
    :param orderId:  订单
    :param ycSkuId: 组合商品id
    :param shopId: 店铺id（微信 AppID）；未传时读环境变量 WECHAT_SHIPINHAO_SHOP_ID
    :return:
    """
    shop_id = shopId or os.environ.get("WECHAT_SHIPINHAO_SHOP_ID")
    if not shop_id:
        raise ValueError(
            "缺少视频号 shopId，请传入 shopId 或设置环境变量 WECHAT_SHIPINHAO_SHOP_ID"
        )
    url = "/growth-order-thirdparty/wechat/try/order/test"
    body = {
        "id": orderId,
        "shopId": shop_id,
        "skuGroupId": ycSkuId
    }
    res = requests.post(url=testBaseUrl+url, json=body)
    print(res.text)
    print(res.status_code)
    return res.json()


def xhs_order(orderId, ycSkuId, authorName):
    """
    小红书订单 需要token
    :param orderId:
    :param authorName: 达人信息
    :param ycSkuId:
    :return:
    """
    url = "http://growth-order-thirdparty.7to12/growth-order-thirdparty/xhs/try/order/test?shopId=637391e2f3e1aa0001e67954"
    body = {
        "id": orderId,
        "skuGroupId": ycSkuId,
        "authorName": authorName
    }
    res = requests.post(url=url, json=body)
    print(res.text)
    print(res.json())
    return res.json()


def pdd_order(orderId, subOrderId, ycSkuId, accountName):
    """
    拼多多订单 需要缓存token
    :param orderId:
    :param subOrderId:
    :param ycSkuId:
    :param accountName:
    :return:
    """
    url = "/pdd/supplement/order?orderId={orderId}&subOrderId={subOrderId}&ycSkuId={ycSkuId}&accountName={accountName}".format(orderId=orderId, subOrderId=subOrderId, ycSkuId=ycSkuId, accountName=accountName)
    res = requests.get(url=testBaseUrl+url)
    return res.json()


def ks_order(orderId, ycSkuId, authorName):
    """
    快手订单
    :param spuId: 父订单
    :param ycSkuId: 对应的组合商品id
    :param authorName 达人信息
    :return:

    """
    url = "/growth-order-thirdparty/kuaishou/try/order/test"
    body = {
        "id": orderId,
        "skuGroupId": ycSkuId,
        "authorName": authorName,
    }
    res = requests.post(url=testBaseUrl+url, json=body)
    print(res.text)
    print(res.status_code)
    return res.json()


if __name__ == '__main__':
    """
    "981c7330-f9f2-4085-a114-a1c7497e3ce1" 9.9
    "aebdadd1-32a0-4dda-8a2e-2fdb264f893c" 498
    """
    # ks = ks_order(orderId="2522800481317868", ycSkuId="a31898fb-b36a-491f-9409-62fcd7c6df6f", authorName="dasda")
    # print(ks)
    # ycSkuId = "7b3cf5d7-d8f0-40d8-8252-7de8fb3f74aa"
    # ycSkuId = "a31898fb-b36a-491f-9409-62fcd7c6df6f"
    # doudian = doudian_order(orderId="6926845263871442120",ycSkuId=ycSkuId)
    # print(doudian)
    # shiPinHao_order(orderId="3733063158526002432",ycSkuId="a31898fb-b36a-491f-9409-62fcd7c6df6f")
    # xhs_order(orderId="3733063158526002432",ycSkuId="a31898fb-b36a-491f-9409-62fcd7c6df6f")
    # 京东商城
    # orderId, ycSkuId = "P793686517681451261","678c3573-a05c-46fb-a714-86384a8a8d7b"
    # # jd_sku_id, yc_sku_code
    # oo = jd_order(jd_sku_id="3568446007870195", yc_sku_code="a31898fb-b36a-491f-9409-62fcd7c6df6f")
    # print(oo)

    # # 天猫商城
    # spuId, ycSkuId = "6927730813765582388", "5d3f632a-d861-4772-b1b0-277c1525ec72"
    # oo = doudian_order(orderId=spuId, ycSkuId=ycSkuId)
    # print(oo)
    # 视频号订单
    orderId, skuGroupId = "P800687109149170351", "58932622-05ef-4f51-997c-75a86e95b5df"
    oo = xhs_order(orderId, skuGroupId)
    print(oo)

    # 拼多多订单
    # orderId, subOrderId, ycSkuId = "P761485120498420441","P761485120498420441","aebdadd1-32a0-4dda-8a2e-2fdb264f893c"
    # shiPinHao_order(orderId, subOrderId, ycSkuId)
import redis

# r = redis.Redis(host='10.8.8.117', port=6379, decode_responses=True, db=15)
# print(r.keys())
# print(r.get("device_60ee671788994300018660f6_auth_cache"))
# r.delete("device_60ee671788994300018660f6_auth_cache")


class redisUtil(object):

    def __init__(self, host, db=0):
        self.host = host
        self.db = db
        self.conn = redis.Redis(host=host, port=6379, decode_responses=True, db=db)

    def setKey(self, key, value):
        """
        添加redis的key
        :param key:
        :param value:
        :return:
        """
        self.conn.set(key, value)

    def getKeys(self):
        """
        获取redis的db下所有的key
        :return:
        """
        return self.conn.keys()

    def getKey(self, key):
        """
        获取key的值
        :param key:
        :return:
        """

        return self.conn.get(key)

    def deleKey(self, key):
        """
        删除redis的key
        :param key:
        :return:
        """
        self.conn.delete(key)

    def get_lrange_value(self, k):
        """
        获取key对应的value值（value为列表形式）
        :param k:
        :return:
        """
        return self.conn.lrange(k, 0, -1)

    def setLpush(self, key, value):
        """
        设置key的值，value为列表形式
        :param key:
        :param value:
        :return:
        """
        self.conn.lpush(key, value)


if __name__ == '__main__':
    # r = redisUtil(host="10.8.8.117", db=11)
    r = redisUtil(host="10.8.8.117", db=0)
    # userList = [
    #     "17809090997",
    #     "18101031441",
    #     "17809090998",
    #     "18101031442",
    #     "17809090999",
    #     "17809090900",
    #     "18101031457",
    #     "18101031566",
    #     "18101031002",
    #     "18101031008",
    #     "18101031007"
    # ]
    # r = redisUtil(host="10.8.8.117", db=15)
    #db=15
    # r = redisUtil(host="test-redis4.yc345.tv", db=0)
    # print(r.getKeys())
    # caitest004 = "62f644f2be22910001698cda"
    # jianfengtest0092 = "62eb4a508e72b30001ae295e"
    # jianfengtest0090 = "62e3bddab357d80001a44d4c"
    # www = "62ecb530e86f4a000143852e"
    # aa="revenuexlab-result-{a}-d0f231e6f012c56e95ab291e9ee479ed".format(a=caitest004)
    # bb = "revenueblack-card-test-{a}".format(a=caitest004)
    # cc = "revenueranxia_activity_days_649e9b69220b230001eb95f4"
    # a = "6530d4a83c4f870001909460_timeline"
    # a = "revenuedecennial-user-record:6536120b3c4f87000190947a"
    # a = "growth-order-thirdparty-video-token{WECHAT_SHIPINHAO_SHOP_ID}"
    # a = "tmall_shop_session"
    # a = "growth-order-thirdparty-tiktok-token:133569024"
    a = "traffic-clue-xiaomixin-08e1f31fbf8650"
    a1 = "traffic:investment:lock:active:08e1f31fbf865008f1995df47566d5"
    a2 = "traffic:investment:retain:active:08f1995df47566d5"
    a4 = "traffic:investment:lock:register:69b3d011605bdb000119fc08"

    b = "traffic-revive-hw-5ca068a0-5905-4807-8f39-8b4ee1d1defd"
    b1 = "traffic:investment:lock:active:5ca068a0-5905-4807-8f39-8b4ee1d1defdc0d5e8fd83436954"
    # 勿在仓库中硬编码 access_token / refresh_token；从线上 Redis 同步后本地写入
    # aa = r.setKey(a,alu)
    b2=r.getKey(b1)
    print(b2)

    # # #
    r.deleKey(b1)
    # a = 155.52
    # print(180*24*60*60*0.00001)
    # print(r.getKeys())
    # u = "revenue-address-limit-65680abe1adadb0001ed97d5"
    # u = "revenue-address-limit-6683d1e1432827000130d19f"
    # u = "trackplanperiodslimit:120:i"
    # u1 = "trackplandaylimit:120:i:2025-08-21"
    # value = r.get_lrange_value(u1)
    # u = "trackplanperiodslimit:120:i"
    # u1 = "trackplandaylimit:120:i:2025-08-20"
    # print(value)
    # value = r.getKeys()
    # print(value)
    # r.deleKey(u)
    # r.setKey(a, '3')
    # d = [
    #      "userbigvipstatus:6530d4a83c4f870001909460"
    #     ]
    # for d1 in d:
    #     aa = r.getKey(d1)
    #     print(aa)

    # 补差价
    # cc = "revenuezhulang-diff-price-enter-new-${uid}".format(uid=jianfengtest0091)
    # dd = "revenuexlab-result-{a}-5290f29e52c7bcd719b09024f797f842".format(a=jianfengtest0091)
    # r.deleKey(cc)
    # r.deleKey(dd)
    # value1 = r.getKey("revenueblack-card-test-62d10eb0053ed300011293b8")
    # print(value1)
    # value = '617bb953fcd8420001ffae46∫jianfengtest∫https://cosplay.yangcong345.com/default_avatars/student_default_male.png∫1658831496000∫买2送2 立省976'
    # r.setLpush("revenuezhulang-bought-record",value)
    # a = 940*120 + 20*10000 + 50000 + 9200 + 30000 + 92500
    # print(a)
    # pass
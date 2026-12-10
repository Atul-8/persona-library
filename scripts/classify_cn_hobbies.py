"""Classify Chinese hobbies into life / tech / culture groups and rewrite the pool."""
import json

d = json.load(open("references/diversity-pools-cn.json", encoding="utf-8"))
hob = d["hobbies"]

TECH_KW = ["焊", "板", "3D", "CNC", "打印", "编程", "开源", "NAS", "路由", "智能", "ESP",
           "Zigbee", "树莓派", "PCB", "示波", "雕刻", "DIY", "电子", "嵌入", "机器人",
           "航模", "FPV", "无人机", "天文", "望远镜", "SDR", "无线电", "服务器", "Docker",
           "Linux", "集群", "传感器", "相机", "镜头", "穿越", "滑翔", "遥控", "音频",
           "音箱", "功放", "胆机", "耳机", "合成器", "采样", "录音", "混音", "编曲"]
CULTURE_KW = ["青花", "玉", "瓷", "窑", "碑", "篆", "戏", "京剧", "昆曲", "评剧", "木偶",
              "皮影", "绣", "锦", "缂丝", "拓", "古籍", "帖", "书法", "国画", "印", "茶道",
              "香道", "花道", "钟", "表", "票", "报", "器", "铜", "银", "金", "佛", "经",
              "曲", "剧", "琴", "箫", "笛", "埙", "陶", "漆", "佛像", "石窟", "古建",
              "家具", "漆器", "壁画", "唐卡", "贝叶", "经卷", "写经", "刻本", "活字",
              "画", "卷", "轴", "册", "页", "砚", "墨", "笔", "纸", "扇", "屏"]
LIFE_KW = ["咖啡", "茶", "跑", "骑", "钓", "露营", "徒步", "摄影", "电影", "音乐", "游戏",
           "健身", "游泳", "滑板", "滑雪", "养", "种", "做", "烘", "烤", "厨", "旅行",
           "爬山", "篮球", "足球", "乒乓", "羽毛", "台球", "飞盘", "桨板", "皮划艇",
           "漂流", "溯溪", "马拉松", "铁人", "瑜伽", "太极", "拳", "剑道", "射箭",
           "花", "菜", "果", "猫", "狗", "鸟", "鱼", "龟", "爬", "虫", "多肉", "盆景"]


def classify(h):
    if any(k in h for k in TECH_KW):
        return "tech"
    if any(k in h for k in LIFE_KW):
        return "life"
    # 未识别的默认归 culture：宁可少用，也不让文物/戏曲类漏进技术池
    return "culture"


groups = {"tech": [], "life": [], "culture": []}
for h in hob:
    groups[classify(h)].append(h)

print("分类结果：")
for k, v in groups.items():
    print(f"  {k}: {len(v)}")
    print(f"    例: {v[:8]}")

# 写回：保留 hobbies 原字段（向后兼容），新增分组字段
d["hobbies_by_category"] = groups
json.dump(d, open("references/diversity-pools-cn.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nsaved hobbies_by_category")
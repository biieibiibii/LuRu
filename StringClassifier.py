import re
import traceback


class StringClassifier:
    def __init__(self, page = None,rule_file="标题配置文件.txt"):
        self.page = page
        self.levels = {}
        self.load_rules(rule_file)



    def load_rules(self, rule_file):
        """从规则文件加载等级分类规则"""
        try:
            with open(rule_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue  # 跳过空行和注释

                    # 解析等级规则，格式：等级:关键词1,关键词2,...
                    match = re.match(r'^(.*?):(.*)$', line)
                    if match:
                        level = match.group(1).strip()
                        keywords = [kw.strip() for kw in match.group(2).split(',')]
                        self.levels[level] = keywords

        except FileNotFoundError:
            raise Exception(f"规则文件 {rule_file} 未找到")

    def classify(self, text):
        """根据文本内容进行分类"""
        if not self.levels:
            raise Exception("未加载任何等级规则")

        # 遍历所有等级规则
        for level, keywords in self.levels.items():
            # 检查文本中是否包含该等级的关键词
            for keyword in keywords:
                # if keyword in text:
                if re.match(f".*?{keyword}", text) is not None:
                    return level  # 返回匹配到的等级

        return "未分类"  # 没有匹配到任何等级

    def execute_level_action(self,text):
        """根据分类执行相应等级的代码"""

        level = self.classify(text)

        if level == "新建":
            self.crectNode(text)
        elif level == "一级":
            self.level_action(1,text)
        elif level == "二级":
            if re.match("^[一二三四五六七八九十]+、?",text):
                str = re.sub("^[一二三四五六七八九十]+、?", '', text)
                text = re.sub("。+(\(.*?\))*", '', str)
            self.level_action(2,text)
        elif level == "三级":
            self.level_action(3,text)
        elif level == "四级":
            self.level_action(4,text)
        elif level == "五级":
            self.level_action(5,text)
        elif level == "六级":
            self.level_action(6, text)
        else:
            self.level_action(7, text)
            print(f"未分类:{text}")
        return level

    def mdAnalysis(self, data):
        """txtAnalysis专用方法"""
        [(leve,text)] = data.items()
        if leve == "切片":
            self.crectNode(text)
        if leve == "标题":
            self.level_action(1, text)
        if leve == "正文":
            self.level_action(7,text)
        if leve == "图片":
            self.imgInput(text)

    # 下面是各级别的处理函数（示例）
    def crectNode(self, text):
        """创建节点"""
        print(f"执行创建节点:{text}")
        # 点击保存
        self.page.click(selector="//span[normalize-space()='保存']/ancestor::button",timeout=10000)
        self.page.wait_for_timeout(5000)
        # 点击返回
        self.page.go_back()
        # 创建标题
        self.enterLTPage(text)

    def enterLTPage(self,title = "测试小节"):
        """进入输入题目页面"""
        ziTitle = "//div[@class='tree-node-operation-wrap'][1]/button[3]"
        titleInput = "//input[@placeholder='请输入内容']"
        titleOk = "//input[@placeholder='请输入内容']/ancestor::div[3]/div[2]/button"
        xiaoTitle = f"//span[string(.) = '{title}']"

        # 点击标题，加载内容
        self.page.click(selector="//span[string(.) = '默认目录']", timeout=40000)

        # 点击新建子标题
        self.page.click(selector=ziTitle, timeout=40000)

        # 粘贴内容
        self.page.fill(selector=titleInput, value=title, timeout=4000)

        # 点击对勾
        self.page.click(selector=titleOk, timeout=40000)

        # 点击对应子标题
        self.page.click(selector=xiaoTitle, timeout=40000)

    def level_action(self, i,text):
        try:
            # print(f"执行一级代码处理: {text}")
            # 这里添加一级业务逻辑
            element = self.page.query_selector("//div[@class='w-full']/div[2]/div/div[3]/div/div")
            if element:
                element.click()
            else:
                self.page.click(selector="//div[@class='w-full']/div[2]/div/div[2]/div/div",timeout=10000)
            # 点击i级标题
            self.page.click(selector=f"//div[@class='n-popover__content']/div/div[{i+1}]/div",timeout=10000)
            if i == 7:# 粘贴内容 标题为textarea 正文为p
                self.page.fill(selector="//div[@class='w-full']/div[2]/div/div[2]/div[last()]/div/div[3]//p",value=text, timeout=10000)
            else:
                self.page.fill(selector="//div[@class='w-full']/div[2]/div/div[2]/div[last()]/div/div[3]//textarea", value=text,timeout=10000)
            # 点击空白处保存标题
            self.page.click(selector="//*[@id='editSlice']/section/section/section/div", timeout=10000)
        except Exception as e:
            # 点击保存
            self.page.click(selector="//span[normalize-space()='保存']/ancestor::button", timeout=10000)

    def imgInput(self,img):
        try:
            # 这里添加一级业务逻辑
            element = self.page.query_selector("//div[@class='w-full']/div[2]/div/div[3]/div/div")
            if element:
                element.click()
            else:
                self.page.click(selector="//div[@class='w-full']/div[2]/div/div[2]/div/div",timeout=10000)
            # 点击i级标题
            self.page.click(selector=f"//div[@class='n-popover__content']/div/div[8]/div",timeout=10000)

            # self.page.fill(selector="//div[@class='w-full']/div[2]/div/div[2]/div[last()]/div/div[3]//p",value=text, timeout=10000)

            # 上传本地图片
            # self.page.set_input_files("//div[@class='w-full']/div[2]/div/div[2]/div[last()]/div/div[3]//p", img)
            self.page.fill(selector="//div[@class='w-full']/div[2]/div/div[2]/div[last()]/div/div[3]//p",value="图片", timeout=10000)
            # 点击空白处保存标题
            self.page.click(selector="//*[@id='editSlice']/section/section/section/div", timeout=10000)
        except Exception as e:
            # 点击保存
            self.page.click(selector="//span[normalize-space()='保存']/ancestor::button", timeout=10000)
            print(traceback.format_exc())





# 示例用法
if __name__ == "__main__":
    # 创建分类器
    classifier = StringClassifier()

    # 测试数据
    test_cases = [
        "词汇测试是语言学习的基础",
        "英语填空题主要考察词汇量",
        "判断题是常见题型",
        "复杂的写作题目需要深度思考",
        "系统架构设计问题"
    ]

    # 处理每个测试用例
    for text in test_cases:
        level = classifier.execute_level_action(text)
        print(f"文本: '{text}' → 分类: {level}\n")
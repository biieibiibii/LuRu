import os
import json
import time
import traceback
from playwright.sync_api import sync_playwright
import threading
from clickEnglish import Click
from StringClassifier import StringClassifier
class pageJZT:
    # 存入的cookies信息
    COOKIE_FILE = "cookies.json"
    def __init__(self,url = None,user_agent = None,viewport=None , headless=False ,clickCallback = None ,mdAnalusis = False):
        self.url = url or "https://course-mgt.tianlieducation.com"
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0"
        self.viewport = viewport or {"width": 1300, "height": 600}
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.file_data = None
        self.mdAnalusis = mdAnalusis
        self.pause_requested = threading.Event()  # 添加暂停事件
        self.click = None
        self.clickCallback = clickCallback

    def __enter__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            channel="msedge",
            # headless=self.headless,
            headless=False,

            args=["--disable-blink-features=AutomationControlled"]
        )
        self.context = self.browser.new_context(
            user_agent=self.user_agent,
            viewport=self.viewport
        )
        self.page = self.context.new_page()
        #加载click
        self.click = Click(page=self.page,callback=self.clickCallback)

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def pause(self):
        """暂停解析"""
        self.pause_requested.set()
        # print("浏览器->暂停请求已发送")

    def resume(self):
        """继续解析"""
        self.pause_requested.clear()
        # print("浏览器->继续运行请求已发送")

    def _save_cookies(self):
        cookies = self.context.cookies()
        with open(self.COOKIE_FILE, "w") as f:
            json.dump(cookies, f)
        print("Cookies已保存！")

    def _load_cookies(self):
        with open(self.COOKIE_FILE, "r") as f:
            cookies = json.load(f)
        self.context.add_cookies(cookies)
        print("Cookies已加载！")

    def _monitor_api_main(self, callback):
        """监控 API 响应（简化版）"""
        self.callback = callback
        self.page.on("response", self.callback)
        self.page.goto(self.url, timeout=100000)
        self.page.wait_for_timeout(3000)

    def check_response(self, response):
        """响应处理逻辑（示例）"""
        if response.url.startswith("https://research-api.qimingdaren.com/teaching/research/platform/question/question/difficult/list"):
            print(f"捕获到 API 响应: {response.url}")
            self.click.usernamePasswort()
            self.page.remove_listener("response", self.callback)
        # 检测到成功登录(但是无法使用cookie)所以可以考虑放弃这个if
        if response.url.startswith("https://api-lida-course.qimingdaren.com/auth/account/login"):
            self._save_cookies()



    def run(self):
        try:
            self.sc = StringClassifier(page=self.page)
            self.pause_requested.clear()  # 清除停止标记
            if os.path.exists(self.COOKIE_FILE) and os.path.getsize(self.COOKIE_FILE) > 0: # 文件不为空时才会尝试加载Cookies
                self._load_cookies()
            self.page.wait_for_load_state("networkidle")
            self._monitor_api_main(self.check_response)
            self.pause()
            a = 0
            while self.pause_requested.is_set():
                # 浏览器主循环
                a+=1
                if a%10 == 0:
                    print("浏览器正在等待文档传入数据")
                self.page.wait_for_timeout(1000)
                if self.file_data is not None:
                    if self.mdAnalusis:
                        # print(f"数据以传入到page:{self.file_data}")
                        self.sc.mdAnalysis(self.file_data)
                        self.file_data = None
                        self.clickCallback()
                    else:
                        print(f"数据以传入到浏览器--->{self.file_data}")
                        # 传入数据给click
                        self.click.file_data = self.file_data
                        # click.run执行完成后直接返回None
                        self.file_data = self.click.run()
                        self.file_data = None
                        self.clickCallback()
                        print(f"{self.file_data}---------检查一下是否为空。")


        except Exception as e:
            print("发生错误:", e)
            print(traceback.format_exc())
        finally:
            pass

    def test(self):
        """测试方法"""
        for i in range(5):
            time.sleep(1)
            print(i)
        self.click.run(self.file_data)

    def testSC(self):
        for i in range(10):
            time.sleep(1)
            print(i)
        sc = StringClassifier(page=self.page)
        title = ["标题>>>一级标题", "标题>>>词汇测试", "标题>>>一.", "标题>>>第一张重点测试",
                 "标题>>>aeasrgrgrgrggerfuky", "标题>>>重点测试", "标题>>>1-3单元阶段自主测评"]
        for i in title:
            print(i[5::])
            sc.execute_level_action(i)

    def _标题输入(self):
        def line_generator(file_handle):
            """行生成器，可以添加特殊处理逻辑"""
            for line in file_handle:
                yield line

        for i in range(10):
            time.sleep(1)
            print(i)
        sc = StringClassifier(page=self.page)
        try:
            # 1.
            with open("题库/标题.txt", "r", encoding="utf-8") as f:
                # 2.
                for line in line_generator(f):
                    sc.execute_level_action(line.strip())
        except Exception as e:
            # print(e)
            print(traceback.format_exc())

    def getFileData(self,file_date):
        self.file_data = file_date

from typing import Dict
class TopicTest:

    def __init__(
            self,
            AllData: list,
            title:list = [],
            data: str = None,
            sort: int = None,
            qtype: str = "未知题型",
            options: Dict[str, str] = [],
            answer: Dict[str, str] = [],
            analysis: Dict[str, str] = [],
            tName: str = None

    ):
        self.data = data
        self.title = title
        self.qtype = qtype
        self.sort = sort
        self.options = options
        self.answer = answer
        self.analysis = analysis
        self.AllData = AllData
        self.tName = tName


if __name__ == "__main__":
    # page = pageJZT()
    # page.run()
    """
    options = {
        "A": "0.142857142857",
        "B": "0.285714285714",
        "C": "0.4285714285……",
        "D": "0.678905677456",
        "E": "0.872637589645",
    }
    t1_选择 = TopicTest(
        AllData=["1"],
        title=["标题>>>一级标题"],
        data="7是一个非常奇妙的数字：一个星期有7天，世界有7大洲，人有7窍，可见光有7色，诗歌有7言和7绝。下列选项中，(       )是\(\\frac{3}{7}\)化成小数的正确结果。",
        tName="单项选择",
        qtype="多选题",
        options=options,
        answer={1:"ACD"},
        analysis={1:"不知道"})
    t1_填空 = TopicTest(
        AllData=["1"],
        data="7是一个非常奇妙的数字：一个星期有7天，世界有7大洲，人有7窍，可见光有7色，诗歌有7言和7绝。下列选项中，(       )是\(\\frac{3}{7}\)化成小数的正确结果。",
        qtype="填空题",
        options={},
        answer={1: "0.4285714285……"},
        analysis={1: "不知道--->填空"})
    t1_解答1 = TopicTest(
        AllData=["1"],
        data="豆豆、乐乐和亮亮以同样的速度从家出发去公园，他们谁家离公园最近？",
        qtype="解答题",
        options={"(1)": "这个班视力正常的学生人数占全班总人数的几分之几？"},
        answer={1:"\(0.35=\\frac{7}{20}=\\frac{21}{60}\)，\(25÷60=\\frac{25}{60}\)，\(\\frac{7}{15}=\\frac{28}{60}\)，\(\\frac{21}{60}<\\frac{25}{60}<\\frac{28}{60}\)"},
        analysis={
            1: "答：豆豆家离公园最近。"})
    t1_解答2 = TopicTest(
        AllData=["1"],
        data="由于过多使用电子产品，小学生近视人数不断增加。亮亮班52名学生参加了体检，视力情况如图所示。",
        qtype="解答题",
        options={"(1)":"这个班视力正常的学生人数占全班总人数的几分之几？",
                 "(2)":"这个班重度近视的学生人数占近视人数的几分之几？"},
        answer={1: "\(24÷52=\\frac{6}{13}\)",2:"\(2÷(2 + 7 + 19)=\\frac{1}{14}\)"},
        analysis={1: "答：这个班视力正常的学生人数占全班总人数的\(\\frac{6}{13}\)。答：这个班重度近视的学生人数占近视人数的\(\\frac{1}{14}\)。"})

"""
    with pageJZT(
            headless=False
    ) as page:
        # page.getFileData(t1_选择)
        page.run()
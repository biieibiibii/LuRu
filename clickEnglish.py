import threading
import traceback
import time
import pyautogui
import pyperclip
from playwright.sync_api import sync_playwright , Page
from typing import List, Tuple , Optional
from StringClassifier import StringClassifier
import re
class Click:
    def __init__(self, page: Optional[Page] = None , callback = None):
        """

        """
        self.page = page
        self.file_data = None
        self.pause_requested = threading.Event()  # 添加暂停事件
        self.time = 500# 统一等待事件毫秒
        self.ti = True # 这个表示符在，就说明本题正确
        self.div = None # 判断该执行第几个div,常用于单选多选题
        self.qtype = None # 测试用
        self.StrClass = StringClassifier(page=page)
        self.divData()

    def divData(self):
        self.div1 = {
            "单项选择": 1,
            "书面表达": 2,
            "画图题": 3, # 不添加
            "翻译题": 4,
            "听力题": 5,
            "完成句字": 6,
            "仿写": 7,
            "改错题": 8,
            "连线题": 9, # 不添加
            "排序题": 10, # 不添加
            "字母题": 11, # 不添加
            "抄写题": 12, # 不添加
            "单词拼写": 13,
            "判断题": 14,
            "匹配题": 15,
            "阅读理解": 16,
            "完形填空": 17,
            "补全对话": 18
        }
        self.div2 = {
            "单选题": 1,
            "多选题": 2,
            "判断题": 3,
            "填空题": 5,
            "主观题": 5,
            "复合题": 6
        }
        self.sort = {
            "单选题": self._单选题LT,
            "多选题": self._多选题LT,
            "填空题": self._填空题LT,
            "主观题": self._主观题LT,
            "复合题": self._复合题LT
        }
        self.tNames = [
            "短语匹配" ,
            "选词填空",
            "按要求完成句子",
            "补全对话",
            "阅读理解",
            "书面表达",
            "连线题",
            "填空题"
        ]




    def run(self,topic = None) -> None:
        self.enterLTPage()
        self.page.wait_for_timeout(self.time)
        # 解析传输过来的题目数据
        self.analysisTopic(self.file_data)
        # 测试题目录入
        # self.topic = topic
        # self.inputLT_process(topic)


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

    def analysisTopic(self,root_lev1):
        """解析题目"""
        for idx, lev1 in enumerate(root_lev1):
            for j, lev2 in enumerate(lev1.lev2_list):
                for k, lev3 in enumerate(lev2.lev3_list):
                    for m, lev4 in enumerate(lev3.lev4_list):
                        for n, topic in enumerate(lev4.topics):
                            self.topic = topic
                            # 调用录入方法
                            try:
                                self.inputLT_process(self.topic)
                            except Exception as e:
                                # 点击返回题目
                                self.page.click(
                                    selector="//*[@id=\"editSlice\"]/section/section/section/main/div/div[1]/div/div/header/button",
                                    timeout=10000)
                                with open('题库/录入错题本.txt', 'a', encoding='utf-8') as file:
                                    file.write(f"###{self.topic.data}\n")
                                # print(e)
                                print(traceback.format_exc())
                            finally:
                                self.page.wait_for_timeout(self.time)
    def exceptStr(self,topic):
        if topic.analysis is None:
            return topic.data +'\n'+str(topic.answer)+'\n'.join(topic.AllData)
        if topic.answer is None:
            return topic.data +'\n'+'\n'.join(topic.AllData)
        if topic.data is None:
            return '\n'.join(topic.AllData)
    def inputLT_process(self,topic):
        # 根据tName来更改该type
        if topic.tName in self.tNames:
            topic.qtype = "主观题"
        # 判断是否需要新添加标题
        self.ifTitle(topic.title)
        # 1.基本信息录入(类型，题目)
        self.div = self.inputLT_base(topic.tName,topic.qtype,topic.data)
        # 2.分类录入(单选，多选，填空...)
        self.classifyLT(topic.qtype)
    def ifTitle(self,title):
        """判断是否需要添加标题"""
        if title == []:
            return
        else:
            for i,str in enumerate(title):
                self.StrClass.execute_level_action(str[5::])


    def inputLT_base(self,tName,qtype,data):
        """
            完成基本信息的录入,包含
            1.题型名称
            2.题型结构
                切换题型 1:单选 2:多选 3:判断 4:填空 5:主观 6:复合
            3.题干(题目)
        """
        div = 1
        # 点击手动录入
        self.page.click(selector="//div[normalize-space()='手动录题']/parent::div/div[2]",timeout=10000)
        print("以打开手动录题页面")
        self.page.wait_for_timeout(self.time)

        # 点击题目类型
        if tName in self.div1:
            i = self.div1[tName]
        else:
            i = 1
        self.page.click(selector=f"//form/div[{div}]/div/div/label[{i}]", timeout=10000)
        div += 1
        list = [3,9,10,11,12]
        if not i in list: div += 1  # 点击填空题会出现新一个div,所以得+1

        # 点击题目结构
        i = self.div2[qtype]
        if not i == 1:
            self.page.click(selector=f"//form/div[{div}]/div/div/div/div[2]", timeout=10000)
            self.page.click(selector=f"//span[normalize-space()='单选题']/ancestor::ul/li[{i}]", timeout=10000)
            self.page.click(selector="//span[normalize-space()='切换']/parent::button", timeout=10000)
        div+=1

        # 输入题干
        self.page.fill(selector=f"//form/div[{div}]/div[2]/div/div/p", value=data, timeout=10000)
        div+=1
        return div

    def classifyLT(self,type):
        """分类录题程序"""
        # 检查题型是否有效
        if type not in self.sort:
            raise ValueError(f"无效题型: {type}。支持的题型有: {', '.join(self.sort.keys())}")


        # 获取并执行对应的方法
        handler = self.sort[type]
        return handler()

    def 解答题区分(self):
        """解答题类型修改与确认"""
        if len(self.topic.options) == 1 or len(self.topic.options) == 0:
            self.topic.qtype = "解答主观题"
            return "解答主观题"
        else:
            self.topic.qtype = "解答复合题"
            return "解答复合题"
    def _单选题LT(self):
        """
        1.判断选项数量
        2.循环录入选项
        3.选择答案
        4.输入解析，如果没有则填无
        5.点击保存
        :return:
        """
        div = self.div
        # 1.判断选项数量
        options = len(self.topic.options)
        if not options == 4:
            if options > 4:
                # 新增:点击添加选项
                for i in range(options-4):
                    if div == 5:
                        self.page.click(selector=f"//form/div[{(i+1)+8}]/button",timeout=10000)
                        continue
                    self.page.click(selector=f"//form/div[{(i + 1) + 7}]/button", timeout=10000)
            else:
                # 删除:点击最后一个选项的x
                for i in range(4-options):
                    if div == 5:
                        self.page.click(selector=f"//form/div[{9-(i+1)}]/div[2]/button",timeout=10000)
                        continue
                    self.page.click(selector=f"//form/div[{8 - (i + 1)}]/div[2]/button", timeout=10000)

        # 添加选择题内容
        for key , value in self.topic.options.items():
            self.page.fill(selector=f"//form/div[{div}]/div[2]/div[2]/div/p",value=value,timeout=10000)
            div+=1
        # 跳过添加选项的div
        div+=1
        # 点击答案
        f = {
            "A":1,
            "B":2,
            "C":3,
            "D":4
        }
        self.page.click(selector=f"//form/div[{div}]/div/div/label[{f[self.topic.answer[1]]}]",timeout=10000)
        div+=1

        # 添加解析
        if 1 in self.topic.analysis:
            value = self.topic.analysis[1]
        else:
            value = "见答案"
        self.page.fill(selector=f"//form/div[{div}]/div[2]/div/div/p",value=value,timeout=10000)

        # 保存题目
        self.page.click(selector="//form/ancestor::div[3]/div[3]/button[2]",timeout=10000)
    def _多选题LT(self):
        """
        1.判断选项数量
        2.循环录入选项
        3.循环录入答案
        4.输入解析，如果没有则填无
        5.点击保存
        :return:
        """
        div = self.div
        # 1.判断选项数量
        options = len(self.topic.options)
        if not options == 4:
            if options > 4:
                # 新增:点击添加选项
                for i in range(options - 4):
                    if div == 5:
                        self.page.click(selector=f"//form/div[{(i+1)+8}]/button",timeout=10000)
                        continue
                    self.page.click(selector=f"//form/div[{i + 7}]/button", timeout=10000)
            else:
                # 删除:点击最后一个选项的x
                for i in range(4 - options):
                    if div == 5:
                        self.page.click(selector=f"//form/div[{9-(i+1)}]/div[2]/button",timeout=10000)
                        continue
                    self.page.click(selector=f"//form/div[{8 - i}]/div[2]/button", timeout=10000)

        # 2.循环录入选项
        for key, value in self.topic.options.items():
            self.page.fill(selector=f"//form/div[{div}]/div[2]/div[2]/div/p", value=value, timeout=10000)
            div += 1
        # 跳过添加选项的div
        div += 1
        # 3.循环录入答案
        f = {
            "A": 1,
            "B": 2,
            "C": 3,
            "D": 4
        }
        for char in self.topic.answer[1]:
            self.page.click(selector=f"//form/div[{div}]/div/div/label[{f[char]}]", timeout=10000)
        div += 1

        # 添加解析
        if 1 in self.topic.analysis:
            value = self.topic.analysis[1]
        else:
            value = "见答案"
        self.page.fill(selector=f"//form/div[{div}]/div[2]/div/div/p", value=value, timeout=10000)

        # 保存题目
        self.page.click(selector="//form/ancestor::div[3]/div[3]/button[2]", timeout=10000)
    def _填空题LT(self):
        """
        1.输入答案
        2.输入解析
        3.保存答案
        :return:
        """
        div = self.div
        # 1.输入答案
        self.page.fill(selector=f"//form/div[{div}]/div/div/div/p",value=self.topic.answer[1],timeout=10000)
        div+=1
        if 1 in self.topic.analysis:
            value = self.topic.analysis[1]
        else:
            value = "见答案"
        # 2.输入解析
        self.page.fill(selector=f"//form/div[{div}]/div/div/div/p",value=value,timeout=10000)
        # 3.保存题目
        self.page.click(selector="//form/ancestor::div[3]/div[3]/button[2]", timeout=10000)
    def _主观题LT(self):
        """
        1.输入答案
        2.输入解析
        3.保存答案
        :return:
        """
        div = self.div
        # 1.输入答案
        self.page.fill(selector=f"//form/div[{div}]/div/div/div/p", value=self.topic.answer[1], timeout=10000)
        div += 1
        if 1 in self.topic.analysis:
            value = self.topic.analysis[1]
        else:
            value = "见答案"
        # 2.输入解析
        self.page.fill(selector=f"//form/div[{div}]/div/div/div/p", value=value, timeout=10000)
        # 3.保存题目
        self.page.click(selector="//form/ancestor::div[3]/div[3]/button[2]", timeout=10000)
    def _复合题LT(self):
        """

        :return:
        """
        div = self.div
        i = 1
        for key in self.topic.options.keys():
            # 1.点击添加小题
            self.page.click(selector="//div[normalize-space()='添加小题']/button",timeout=10000)
            # 2.点击添加主观题
            self.page.click(selector="//span[normalize-space()='主观题']/parent::button",timeout=10000)
            # 3.点击确定
            self.page.click(selector="//span[normalize-space()='主观题']//parent::button/ancestor::div[3]//footer/div/button[2]",timeout=10000)
            # 4.题干
            self.page.fill(selector=f"//form/div[{div}]/div[2]/div[3]/div[{i}]/div[1]/div[2]/div/div/p",value=self.topic.options[key],timeout=10000)
            # 5.答案
            self.page.fill(selector=f"//form/div[{div}]/div[2]/div[3]/div[{i}]/div[2]/div[2]/div/div/p", value=self.topic.answer[i],timeout=10000)
            if i in self.topic.analysis:
                value = self.topic.analysis[i]
            else:
                value = "见答案"
            # 6.解析
            self.page.fill(selector=f"//form/div[{div}]/div[2]/div[3]/div[{i}]/div[3]/div[2]/div/div/p", value=value,timeout=10000)
            i = i+1
        # 7.保存
        self.page.click(selector="//form/ancestor::div[3]/div[3]/button[2]", timeout=10000)

    def usernamePasswort(self):
        """自动登录账户密码"""
        self.page.fill(selector="//input",value="13103552576",timeout=20000)
        self.page.fill(selector="//input/ancestor::div[3]/div[2]/div/input", value="123456", timeout=20000)
        self.page.click(selector="//input/ancestor::div[3]/button", timeout=20000)





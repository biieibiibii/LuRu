from __future__ import annotations  # 允许前向引用
from typing import Dict, List, Optional, Union

class BaseLevel:
    """所有级别节点的基类"""

    def __init__(self, data: str):
        self.data = data

    def full_path(self) -> str:
        return self.data

    def __str__(self):
        return self.data


# 定义类型别名便于类型提示
Lev2Type = "Lev2"
Lev3Type = "Lev3"
Lev4Type = "Lev4"


class Topic:
    """题目类"""

    def __init__(
            self,
            AllData: list,
            title:list = [],
            data: str = None,
            sort: int = None,
            tName: str = None,
            qtype: str = "未知题型",
            options: Dict[str,str] = [],
            answer: Dict[str,str] = [],
            analysis: Dict[str,str] = [],

    ):
        """
        :param title: 标题
        :param data: 题目名称
        :param qtype: 题目类型
        :param sort: 题号
        :param options: 选项
        :param answer: 答案
        :param analysis: 答案解析
        :param AllData: 完整的题目数据信息
        """
        self.title = title
        self.data = data
        self.tName = tName
        self.qtype = qtype
        self.sort = sort
        self.options = options
        self.answer = answer
        self.analysis = analysis
        self.AllData = AllData

    def __str__(self) -> str:
        return f"{self.sort}[{self.qtype}] {self.data[:30]}...选项{self.options}...->>>答案:{self.answer}; 解析:{self.analysis}"

    def setAll(self,data=None,sort=None,options=[],answer=[],qtype="未知题型",analysis=[],tName=None,title=[]):
        self.title = title
        self.data = data
        self.sort = sort
        self.options = options
        self.answer = answer
        self.qtype = qtype
        self.tName = tName
        self.analysis = analysis

    def setAllData(self,a:list):
        self.AllData.extend(a)

    def allData(self):
        return print(self.AllData)

    def topicSys(self):
        print(f">{self.title}")
        print(f"【{self.tName}】【{self.qtype}】{self.data}")
        for key in self.options:
            print(f"{key}-->{self.options.get(key)}")
        for key in self.answer:
            print(f"答案-->{key}-->{self.answer.get(key)}")
        for key in self.analysis:
            print(f"解析-->{key}-->{self.analysis.get(key)}")
        print("------------------------------------------------------")

class Lev1(BaseLevel):
    """一级标题"""

    def __init__(self, data: str):
        super().__init__(data)
        self.lev2_list: List[Lev2Type] = []

    def add_lev2(self, lev2: Lev2Type):
        self.lev2_list.append(lev2)


class Lev2(BaseLevel):
    """二级标题"""

    def __init__(self, data: str):
        super().__init__(data)
        self.lev3_list: List[Lev3Type] = []

    def add_lev3(self, lev3: Lev3Type):
        self.lev3_list.append(lev3)


class Lev3(BaseLevel):
    """三级标题"""

    def __init__(self, data: str):
        super().__init__(data)
        self.lev4_list: List[Lev4Type] = []

    def add_lev4(self, lev4: Lev4Type):
        self.lev4_list.append(lev4)


class Lev4(BaseLevel):
    """四级标题"""

    def __init__(self, data: str):
        super().__init__(data)
        self.topics: List[Topic] = []

    def add_topic(self, topic: Topic):
        self.topics.append(topic)
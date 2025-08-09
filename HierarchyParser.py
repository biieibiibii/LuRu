from typing import List, Optional
from models import Lev1,Lev2,Lev3,Lev4,Topic
from analysisTopic import analysisTopic
import re

class HierarchyParser:
    """此类用于解析具有层级结构的数据信息。"""
    # 预定义模式集
    PRESET_PATTERNS = {
        # 如果没有4级标题，就选择特殊正则表达式进行匹配跳过。比如:^\d{4}(\-|\/|.)\d{1,2}\1\d{1,2}
        "章节类": {
            "LEVEL1_PATTERN": re.compile(r"^第[一二三四五六七八九十零百千万\d]+章\s*\S.*"),
            "LEVEL2_PATTERN": re.compile(r"^\d+\.\d+\s*\S.*"),
            "LEVEL3_PATTERN": re.compile(r"^基础过关练|能力提升练"),
            "LEVEL4_PATTERN": re.compile(r"^题组[一二三四五六七八九十零百千万\d]+\s*\S.*")
        },
        "本章复习提升": {
            "LEVEL1_PATTERN": re.compile(r"^第[一二三四五六七八九十零百千万\d]+章\s*\S.*"),
            "LEVEL2_PATTERN": re.compile(r"^本章复习提升"),
            "LEVEL3_PATTERN": re.compile(r"^易混易错练|思想方法练"),
            "LEVEL4_PATTERN": re.compile(r"^易错点[\d+]|[一二三四五六七八九十零\、]+\s*\S.*")
        },
        "综合拔高练": {
            "LEVEL1_PATTERN": re.compile(r"^第[一二三四五六七八九十零百千万\d]+章\s*\S.*"),
            "LEVEL2_PATTERN": re.compile(r"^综合拔高练"),
            "LEVEL3_PATTERN": re.compile(r"^五年高考练|三年模拟练"),
            "LEVEL4_PATTERN": re.compile(r"^考点|应用实践|迁移创新[\d]+\s*\S.*")
        },
        "专题强化练": {
            "LEVEL1_PATTERN": re.compile(r"^第[一二三四五六七八九十零百千万\d]+章\s*\S.*"),
            "LEVEL2_PATTERN": re.compile(r"^专题强化练"),
            "LEVEL3_PATTERN": re.compile(r"^专题练习\d{1,2}"),
            "LEVEL4_PATTERN": re.compile(r"^\d{4}(\-|\/|.)\d{1,2}\1\d{1,2}")
        }
    }
    def __init__(self,folder: str , pattern_type:str = "章节类"):
        """必须传入文件夹名称"""
        self.folder = folder
        self.root_lev1: List[Lev1] = []  # 存储所有一级标题
        self.current_lev1: Optional[Lev1] = None
        self.current_lev2: Optional[Lev2] = None
        self.current_lev3: Optional[Lev3] = None
        self.current_lev4: Optional[Lev4] = None

        self.now_lev3 = None
        self.now_lev4 = None
        self.now_topic: Topic = None

        self.load_patterns(pattern_type)  # 加载指定类型的正则模式

    def load_patterns(self, pattern_type: str):
        """加载指定类型的正则表达式模式"""
        if pattern_type not in self.PRESET_PATTERNS:
            print(f"警告: 未知模式类型 '{pattern_type}'，使用默认 '章节类'")
            pattern_type = "章节类"

        patterns = self.PRESET_PATTERNS[pattern_type]
        self.LEVEL1_PATTERN = patterns["LEVEL1_PATTERN"]
        self.LEVEL2_PATTERN = patterns["LEVEL2_PATTERN"]
        self.LEVEL3_PATTERN = patterns["LEVEL3_PATTERN"]
        self.LEVEL4_PATTERN = patterns["LEVEL4_PATTERN"]

    def DelectAllData(self):

        self.root_lev1: List[Lev1] = []  # 存储所有一级标题
        self.current_lev1: Optional[Lev1] = None
        self.current_lev2: Optional[Lev2] = None
        self.current_lev3: Optional[Lev3] = None
        self.current_lev4: Optional[Lev4] = None

        self.now_lev3 = None
        self.now_lev4 = None
        self.now_topic: Topic = None


    def _is_level1(self, line: str) -> bool:
        return bool(self.LEVEL1_PATTERN.match(line))

    def _is_level2(self, line: str) -> bool:
        return bool(self.LEVEL2_PATTERN.match(line))

    def _is_level3(self, line: str) -> bool:
        return bool(self.LEVEL3_PATTERN.match(line))

    def _is_level4(self, line: str) -> bool:
        return bool(self.LEVEL4_PATTERN.match(line))

    def _is_level_who(self,line: str):
        if bool(self.LEVEL1_PATTERN.match(line)):
            return 1
        elif bool(self.LEVEL2_PATTERN.match(line)):
            return 2
        elif bool(self.LEVEL3_PATTERN.match(line)):
            return 3
        elif bool(self.LEVEL4_PATTERN.match(line)):
            return 4
        else:
            return False


    def handle_level1(self, line: str):
        """处理一级标题"""
        self.current_lev1 = Lev1(line)
        self.root_lev1.append(self.current_lev1)
        self.current_lev2 = None
        self.current_lev3 = None
        self.current_lev4 = None
        print(f"[L1] 新增一级标题: {line}")

    def handle_level2(self, line: str):
        """处理二级标题"""
        # 确保存在一级标题
        if not self.current_lev1:
            self.handle_level1(self.folder)

        lev2 = Lev2(line)
        self.current_lev1.add_lev2(lev2)
        self.current_lev2 = lev2
        self.current_lev3 = None
        self.current_lev4 = None
        print(f"[L2] 新增二级标题: {line}")

    def handle_level3(self, line: str):
        """处理三级标题"""
        # 确保存在二级标题
        if not self.current_lev2:
            self.handle_level2("临时节")

        lev3 = Lev3(line[0:].strip())
        self.current_lev2.add_lev3(lev3)
        self.current_lev3 = lev3
        self.current_lev4 = None
        print(f"[L3] 新增三级标题: {line}")

    def handle_level4(self, line: str):
        """处理四级标题"""
        # 确保存在三级标题
        if not self.current_lev3:
            self.handle_level3("临时练习")

        lev4 = Lev4(line)
        self.current_lev3.add_lev4(lev4)
        self.current_lev4 = lev4
        print(f"[L4] 新增四级标题: {line}")

    def handle_topic(self,operate:bool ,AllData:list= [],title:list=[]):
        """为四级标题添加题目
        :param operate:操作：创建True or 添加False
        """
        # 确保存在四级标题
        if not self.current_lev4:
            self.handle_level4("1459780649")
            print(f"[L4] 新增“特殊的”四级标题:将不录入目录.")

        if operate:
            # 题目和答案在一起的情况，直接创建
            topic = Topic(AllData=AllData+title)
            self.current_lev4.add_topic(topic)
        else:
            # 题目和答案分离的情况，在已经创建的题目中添加数据。
            # print(AllData[0])
            if re.match("[\d+\.]", AllData[0]) is not None:
                # 获取当前的题对象
                self.look_for_Topic(AllData[0])
                # print("------------------------")
                # print(AllData)
                # print("------------------------")
                self.now_topic.setAllData(AllData)
            else:
                self.now_topic.setAllData(AllData)

            # print(self.now_topic.AllData)

    def look_for_Topic(self,line):
        """
        定位当前的题目对象。--->self.now_topic
        :param line:
        :return:
        """
        for idx, lev1 in enumerate(self.root_lev1):
            for j, lev2 in enumerate(lev1.lev2_list):
                for k, lev3 in enumerate(lev2.lev3_list):
                    if self.now_lev3.replace(' ','') != lev3.data.replace(' ',''):# replace()替换字符，在这里表示忽略空格
                        continue
                    for m, lev4 in enumerate(lev3.lev4_list):
                        for n, topic in enumerate(lev4.topics):
                            if re.match("^\d+.",topic.AllData[0]).group() == re.match("^\d+.",line).group():
                                self.now_topic = topic
                                return

    def analysisTopic(self):
        """解析题目"""
        for idx, lev1 in enumerate(self.root_lev1):
            for j, lev2 in enumerate(lev1.lev2_list):
                for k, lev3 in enumerate(lev2.lev3_list):
                    for m, lev4 in enumerate(lev3.lev4_list):
                        for n, topic in enumerate(lev4.topics):
                            at = analysisTopic(topic)
                            at.analysisTopicMain()

        return self.root_lev1

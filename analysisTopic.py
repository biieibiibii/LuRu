import traceback

from models import Topic
import re
class analysisTopic:
    """此类用于解析题目"""
    def __init__(self,topic:Topic):
        self.newTopic: Topic = topic
        self.title = None # 标题
        self.titleAdd = []
        self.topSort = None  # 题号
        self.topData = None  # 题目
        self.topTname = None # 题型名称
        self.topQtype = None  # 题型结构
        self.topOptions: dict = {}  # 选项
        self.topAnswer = None  # 答案
        self.topAnalysis = None  # 解析
        self.allData = topic.AllData

    def analysisTopicMain(self):
        """解析题目主要方法:拆解题目类中的AllData，为其他属性添加内容"""
        # 解析题目数据
        try:
            self.analysisTopic()
            self.newTopic.setAll(
                data=self.topData,
                sort=self.topSort,
                options=self.topOptions,
                answer=self.topAnswer,
                qtype=self.topQtype,
                analysis=self.topAnalysis,
                tName=self.topTname,
                title=self.title)
            self.newTopic.topicSys()
        except Exception as e:
            with open('题库/解析错题本.txt', 'a', encoding='utf-8') as file:
                file.write(f"###\n{self.exceptStr()}")
            print(print(traceback.format_exc()))

    def exceptStr(self):
        if self.topAnalysis is None:
            return self.topData +'\n'+str(self.topAnswer)+'\n'.join(self.allData)
        if self.topAnswer is None:
            return self.topData +'\n'+'\n'.join(self.allData)
        if self.topData is None:
            return '\n'.join(self.allData)

    def analysisTopic(self, ):
        """拆解题目信息
        1.获取题号
        2.获取题目
        3.获取选项
        4.获取答案
        5.根据答案判断题目类型(单选，多选，填空，解答)
        6.根据答案获取解析
        """
        # self.topSort = self.topicSort(AllData)  # 题号
        self.topSort = 1  # 题号
        self.topTname = self.topicTname() # 题型名称
        self.topQtype = self.topicQtype()  # 题型结构
        self.topData = self.topicData()  # 题目
        self.topOptions = self.topicOptions()  # 选项
        # answer,analysis = self.splitAnswerAnalusis(AllData) # 拆解答案和解析
        self.topAnswer = self.topicAnswer()  # 答案
        self.topAnalysis = self.topicAnalysis()  # 解析
        self.title = self.topicTitle() # 获取标题



    def delentTopic(self):
        """清空题目数据"""
        self.topSort = None  # 题号
        self.topData = None  # 题目
        self.topQtype = None  # 类型
        self.topOptions: dict = {}  # 选项
        self.topAnswer = None  # 答案
        self.topAnalysis = None  # 解析

    def topicSort(self,AllData):
        """题号"""
        return re.match("^\d+",AllData[0]).group()

    def topicData(self,):
        """题目"""
        data = []
        delete = []
        for i,dt in enumerate(self.allData):
            # 下面if 用于处理题目中 需要将题目变为标题的实现
            # if re.match("^[一二三四五六七八九十]+、?",dt) is not None:
            #     self.titleAdd.append("标题>>>"+dt)
            #     delete.append(i)
            #     continue
            if i==0:
                data.append(re.sub(r"^(\d+\.\s*)([（(](.*?)[)）]){0,3}", "", dt))
                delete.append(i)
                continue
            if re.match("^答案|^解析",dt) is not None:
                self.delete(delete, self.allData)
                return '\n'.join(data)
            if self.topQtype == "单选题" or self.topQtype == "多选题":
                if re.match("^[A-G]+",dt) is not None:
                    self.delete(delete, self.allData)
                    return '\n'.join(data)
            if self.topQtype == "复合题":
                if re.match("^\(\d+\)",dt) is not None:
                    self.delete(delete, self.allData)
                    return '\n'.join(data)
            data.append(dt)
            delete.append(i)
        self.delete(delete, self.allData)
        return '\n'.join(data)
    def topicTname(self,):
        """题型名称"""
        topTname=re.sub("#","",
                             re.match("^#.*?#",self.allData[0]).group())
        self.allData[0]=re.sub("^#.*?#",'',self.allData[0])
        return topTname

    def topicQtype(self,):
        """题型结构"""
        topQtype = re.sub("#","",
                          re.match("^#.*?#",self.allData[0]).group())
        self.allData[0]=re.sub("^#.*?#", '', self.allData[0])
        return topQtype



    def 切割分号来判断填空解答题(self,answer) ->bool:
        list = answer.split("；")
        for i in list:
            if re.match(r"^\\",i) is not None:
                if len(i)>=70:return False
            elif len(i)>=20:return False
        return True


    def topicOptions(self,):
        """选项"""
        xuanXiang:dict = {}
        delete = []
        for i,hang in enumerate(self.allData):
            if re.match("^[A-D]\.", hang) is not None:
                select = re.split(r'\s{3,}', hang)  # 分割连续3个或更多空格
                delete.append(i)
                # 下面的程序是执行将按照空格拆分出来的字符串，分别以字典的形式放入题的选项中.topic--->options
                if len(select) <= 4:
                    for select in select:
                        key = select[0:1]
                        value = select[2:] if len(select) > 2 else "未知"
                        xuanXiang.update({key:value})
                continue

            if re.match("^\(\d+\)", hang) is not None:
                # 获取小题题号:(1),(2),(3)
                select = self.split_string_by_numbered_parentheses(hang)

                # 如果可以分割，则有可能出现同一行两道题情况
                if len(select) > 1:
                    for i,text in enumerate(select):
                        if re.match("^\(\d+\)", text) is not None:
                            strong = re.findall("^\(\d+\)", text)[0]
                            xuanXiang.update({strong:re.sub("^\(\d+\)[. ]*", "", text)})
                    delete.append(i)
                    continue

                strong = re.findall("^\(\d+\)", select[0])[0]
                # 查询字典中是否存在该题号，如果存在，说明这个题号对应的内容是答案，如果不存在，则添加到对应的属性中。
                if strong in xuanXiang:
                    continue
                else:
                    text = re.sub("^\(\d+\)[. ]*","",hang)
                    xuanXiang.update({strong:text})
                    delete.append(i)
                    continue
            if re.match("^答案|^解析",hang)is None:
                delete.append(i)
                # 获取最后一个键
                last_key = list(xuanXiang.keys())[-1]
                # 获取字典(xuanXiang)最后一个传入的数据，获取对应的value
                last_value = list(xuanXiang.values())[-1]
                # 将hang添加到value数据后面，最后成为一个字符串
                new_value = last_value+hang
                xuanXiang[last_key] = new_value
            else:
                self.delete(delete, self.allData)
                return xuanXiang


        self.delete(delete, self.allData)
        return xuanXiang

    def splitAnswerAnalusis(self, AllData):
        """拆解答案与解析"""
        answer_or_analysis:bool = True # True为答案内容，False为解析内容
        answer:list = []
        analysis:list = []
        for i,hang in enumerate(AllData):
            if i == 0:
                if re.sub("^\d+.\s?","",hang) == "": # 去掉题号后，假如为空，则跳过本次循环
                    continue
            #判断进入答案添加还是解析添加，默认添加为答案
            if re.match("^答案[;；:：\s]*", hang) is not None:
                answer_or_analysis = True
            elif re.match("^解析[;；:：\s]*",hang) is not None:
                answer_or_analysis = False

            if answer_or_analysis:
                # answer.append(re.sub("^答案[;；:：\s]*", "", hang))
                answer.append(hang)
            else:
                analysis.append(re.sub("^解析[;；:：\s]*","",hang))

        return answer,analysis

    def topicAnswer(self,):
        """答案"""
        dict:dict = {}
        delete = []
        a = 0
        for i,hang in enumerate(self.allData):
            if re.match(r"^(解析|标题>>>)",hang) is not None:
                self.delete(delete,self.allData)
                return dict
            else:
                if re.match("^答案",hang)is not None:
                    str = re.sub("^答案[;:；：]?\s*","",hang)
                    if str == '': # 删除答案后为空，直接跳过
                        delete.append(i)
                        continue
                    else: # 存在数据，储存数据
                        # 判断是否为下一题答案
                        if not self.topQtype == "主观题":
                            a = self._下一题(a=a, hang=str)
                        else:
                            a = 1
                        delete.append(i)
                        self._保存dict的data(dict,a,str)
                        continue
                else:
                    # 判断是否为下一题答案
                    if not self.topQtype == "主观题":
                        a = self._下一题(a=a, hang=hang)
                    else:
                        a = 1
                    delete.append(i)
                    self._保存dict的data(dict, a, hang)
                    continue
        self.delete(delete,self.allData)
        return dict

    def _下一题(self,a,hang):
        if re.match("^\d+.\s?", hang) is not None:
            a = a + 1
        if re.match("^\(\d+\)", hang) is not None:
            a = a + 1
        if a == 0:
            a = a+1
        return a

    def _保存dict的data(self,dict,key,value):
        if key in dict:
            str = dict[key] + '\n' + value
            dict[key] = str.strip()
            return
        dict.update({key:value})
        return

    def topicAnalysis(self,):
        """解析"""
        dict:dict = {}
        delete = []
        a = 1
        # 如果没有解析，返回空
        if self.allData == []:return {}

        # 如果有解析
        for i,hang in enumerate(self.allData):
            if re.match("^解析",hang) is not None:
                str = re.sub("^解析[;:；：]?", "", hang)
                if str == '':
                    delete.append(i)
                    continue
                else:
                    delete.append(i)
                    self._保存dict的data(dict,a,re.sub("^\(\d+\)", "", str))
                    # dict.update({a: re.sub("^\(\d+\)", "", str)})
                    a = a + 1
                    continue
            if re.match("^\(\d+\)", hang) is not None:
                # dict.update({a:re.sub("^\(\d+\)", "", hang)})
                self._保存dict的data(dict, a, re.sub("^\(\d+\)", "", hang))
                a = +1
                delete.append(i)
                continue
            # if re.match("^\d+.?\s*",hang)is not None:
            #     dict.update({a: re.sub("^\d+.?\s*", "", hang)})
            #     a = +1
            #     delete.append(i)
            #     continue
            if re.match("^标题>>>",hang) is not None:
                self.delete(delete,self.allData)
                return dict
            if dict=={}:
                # dict.update({a:hang})
                self._保存dict的data(dict, a, hang)
                a = +1
                delete.append(i)
            else:
                delete.append(i)
                # 获取最后一个键
                last_key = list(dict.keys())[-1]
                # 获取字典(xuanXiang)最后一个传入的数据，获取对应的value
                last_value = list(dict.values())[-1]
                # 将hang添加到value数据后面，最后成为一个字符串
                new_value = last_value + hang
                dict[last_key] = new_value
        self.delete(delete, self.allData)
        return dict

    def topicTitle(self):
        """获取等级标题"""
        lists : list = []
        for i,hang in enumerate(self.allData):
            if re.match("^标题>>>", hang) is not None:
                lists.append(hang)
            else:
                return lists
        if not self.titleAdd == []:
            lists = lists + self.titleAdd
        return lists


    def delete(self,delete:list,list:list|dict):
        """

        :param delete: 需要删除的序号
        :param list: 执行的数据
        :return:
        """
        j = 0
        for i in delete:
            del list[i-j]
            j+=1

    def split_string_by_numbered_parentheses(self,text: str) -> list:
        """
        按照 "(数字)" 格式拆分字符串，每个拆分项包含匹配到的 "(数字)" 部分

        参数:
            text: 要拆分的字符串，如 "(1)x-3=25;(2).x+2=122"

        返回:
            list: 拆分后的部分列表，如 ["(1)x-3=25;", "(2).x+2=122"]
        """
        # 查找所有符合 "(数字)" 格式的匹配项
        matches = list(re.finditer(r'\(\d+\)', text))

        if not matches:
            return [text]  # 如果没有匹配项，返回整个字符串

        # 收集所有拆分位置（匹配项的开始位置）
        split_positions = [match.start() for match in matches]

        # 添加最后一个拆分段（从最后一个匹配到字符串结尾）
        result = []
        for i in range(len(split_positions)):
            if i == len(split_positions) - 1:
                # 最后一段：从当前匹配到字符串结尾
                result.append(text[split_positions[i]:])
            else:
                # 中间段：从当前匹配到下一个匹配之前
                end_pos = split_positions[i + 1]
                result.append(text[split_positions[i]:end_pos])

        return result


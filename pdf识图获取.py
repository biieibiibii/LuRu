import traceback
from pathlib import Path
from docx import Document
import re
from HierarchyParser import HierarchyParser
from typing import Dict, List, Tuple, Optional, Union
import threading
import time
class pdf:

    TOPIC_PATTERN = re.compile(r"#.*?##.*?#")  # 题目行，如: "1. 题目内容..."

    def __init__(self,folder,document_prefix = None ,root_path = r"C:\Users\韩宇\OneDrive\桌面\题",callback = None,zt = None):
        self.document_prefix = document_prefix # 指定开头前缀
        self.hr = HierarchyParser(folder=folder)
        self.root_path = root_path
        self.folder = None # 文件名所在的文件夹名称
        self.file = None # 文件名
        self.enterAnswer = False
        self.topic: List[str] = [] # 题目:保存的完整题目数据
        self.title = []
        self.dispatchDict()
        self.callback = callback  # 统一使用一个回调数据函数
        self.zt = zt # 暂停继续的回调函数控制
        self.pause_requested = threading.Event()  # 添加暂停事件

    def dispatchDict(self):
        """调度:创建级别 字典"""
        self.handlers = {
            1: self.hr.handle_level1,
            2: self.hr.handle_level2,
            3: self.hr.handle_level3,
            4: self.hr.handle_level4,
        }

    def pause(self):
        """暂停解析,is_set()为Ture时,为 暂停 状态"""
        self.pause_requested.set()
        print("暂停请求已发送")

    def _检查线程状态(self):
        while 1:
            if self.pause_requested.is_set():
                print("这里是True的程序")
                time.sleep(2)
            else:
                print("这里是False的程序")
                time.sleep(2)

    def resume(self):
        """继续解析,is_set()为False时,为 运行 状态"""
        self.pause_requested.clear()
        print("继续解析请求已发送")

    def ThreadPause(self):
        """
        暂停文档解析，等待下一次请求发出后在次解析
        :return:
        """
        self.zt()
        a = 0
        print("进入暂停程序")
        while self.pause_requested.is_set():
            a += 1
            if a % 10 == 0:
                print("浏览器正在等待文档传入数据")
            time.sleep(1)


    def removeSpeaiclSymbol(self,doc,special_chars=['{', '\\']):
        """去除特殊符号：
            1.在文档生成数学公式时，数学公式之间会出现换行符，这个函数会去掉哪些换行符
            2.去除开头为"###..."特殊字符，常见于Ai生成的情况
            3.为选择填空题的括号内添加空格
            4.将“解析”的字符前加上换行符
        """
        # 处理后的内容
        processed_lines = []
        current_line = ""

        # 处理每一段落
        for para in doc.paragraphs:
            text = para.text.strip()
            # 处理特殊开头
            # text = re.sub(r"^[# ]+","",text)
            # 处理特殊括号
            text = re.sub(r"(\([ ]+\))|(（[ ]+）)","(       )",text)
            # 跳过空段落
            if not text:
                continue
            # 给解析换行
            # if re.match("解析",text) is None:
            #     # text = re.sub("解析","\s解析",text)
            #     if  re.match("^答案与分层", text) is None:
            #         text = re.sub(r'(?<!\n)解析', '\n解析', text)


            # 检查是否以特殊字符开头
            if text and text[0] in special_chars:
                # 删除换行符，与上一行连接
                if current_line and current_line[-1] not in ' \t':
                    current_line += ""  # 添加空格避免粘连
                current_line += text
            else:
                # 完成当前行并开始新行
                if current_line:
                    processed_lines.append(current_line)
                current_line = text

        # 添加最后一行
        if current_line:
            processed_lines.append(current_line)
        return processed_lines
    def analyze_folder_structure(self,root_path,there_folder = 0):
        """
        递归遍历文件夹结构，处理以特定前缀开头的Word文档
        参数:
            root_path: 要遍历的根文件夹路径
            target_prefix: 需要处理的文档前缀（如"x.x.x"）
        """
        # 获取当前目录中的所有内容
        all_items = list(Path(root_path).iterdir())
        # 定义当前进入第几层文件夹内容
        there_folder = 1 + there_folder

        # 检查当前文件夹是否包含子文件夹
        subfolders = [item for item in all_items if item.is_dir()]
        files = [item for item in all_items if item.is_file()]
        # 这是章节目录
        current_folder = Path(root_path).name
        if not subfolders:  # 如果没有子文件夹，说明这是最后一层
                self.process_documents(files,there_folder)  # 处理文档文件
        else:  # 如果还有子文件夹，继续向下遍历
            for folder in subfolders:
                self.analyze_folder_structure(str(folder),there_folder)  # 递归遍历

    def analysisRowAttribute(self):
        """
        1.拆分题目
        2.循环行生成器内容
        3.执行判断行类型
        :return:
        """
        try:
            # 1.
            with open(f"题库/{self.file}.txt", "r", encoding="utf-8") as f:
                # 2.
                for line in self.line_generator(f):
                    # 3.
                    self.process_line(line.strip())
                # 添加最后一题
                self.topicInputHr(not self.enterAnswer)
            # 2.全部输入完成，开始解析题目

        except Exception as e:
            # print(e)
            print(traceback.format_exc())

    def process_line(self, line: str):
        """
        处理题目信息读取
        1.跳过空行
        2.处理答案分离情况
        3.处理题目情况
        """
        # 1.
        if not line:
            return
        # 如果存在标题
        if re.match('^>',line) is not None:
            self.dataInputTopic(line)
            return
        # 2.
        if re.match("答案与分层", line) is not None or self.enterAnswer:
            """
            if not self.enterAnswer :
                print("进入答案添加程序")
                self.topicInputHr(True)
                # 进入答案部分的添加信息
                self.enterAnswer = True
                return

            # 1.判断标题等级,并将现在获取到的信息传入给hr类
            fanHuiZhi = self.hr._is_level_who(line)
            if fanHuiZhi == 1 or fanHuiZhi == 2:
                return
            if fanHuiZhi == 3:
                self.hr.now_lev3 = line
                return
            elif fanHuiZhi == 4:
                self.hr.now_lev4 = line
                return
            self.dataInputTopic(line)
            """
            pass
            # self.hr.handle_topic(line=line)
        # 3.
        else:
            # 3.1判断标题等级
            handler = self.handlers.get(self.hr._is_level_who(line))
            # 3.2创建标题等级
            if handler:
                handler(line)
                return
            # 3.3
            else:
                # 3.判断是否是需要的题目内容
                self.dataInputTopic(line)

    def dataInputTopic(self,line):
        """数据输入self.topic"""
        # 1.跳过空行
        if not line:
            return
        # 2.跳过标题内容并传入题目
        if re.match("^>[\s]*", line) is not None:
            self.topicInputHr(not self.enterAnswer)
            # 传入上一题数据后在往title中添加新数据
            self.title.append(re.sub("^>","标题>>>",line))
            return

        # 3.内容判断:如果这个内容的开头是题目，说明进入新题中，将题发送到hr类解析，在刷新数据，重新获取新的题目内容。
        else:

            if self.TOPIC_PATTERN.match(line):
                # 将上一题传入
                if not self.topic == []:
                    self.topicInputHr(not self.enterAnswer)

                self.topic.append(line)
            else:
                self.topic.append(line)

    def topicInputHr(self,operate:bool):
        """将题目数据发送到hr类解析"""
        if self.topic != []:
            self.hr.handle_topic(AllData=self.topic, operate=operate ,title=self.title)
            self.topic = []
            self.title = []

    def line_generator(self, file_handle):
        """行生成器，可以添加特殊处理逻辑"""
        for line in file_handle:
            yield line
    def process_documents(self,files,there_folder):
        """
        处理Word文档
        参数:
            files: 包含文件路径的列表
            current_dir: 当前目录路径
            prefix: 文档名前缀，默认为True，也就是遍历需要录入的文档
        """
        # 只处理Word文档
        doc_files = [file for file in files if file.suffix.lower() in ('.docx', '.doc')]
        for file_path in doc_files:
            # 重置状态
            self.enterAnswer = False
            self.hr.DelectAllData()
            file_name = file_path.stem  # 文件名(无后缀)
            full_name = file_path.name  # 文件名(有后缀)
            chapter_dir = file_path.parent # 获取上一层文件夹名称
            # 获取根目录下的子级文件夹名称，C:\\书(根目录文件夹)\第几章...(子级文件夹)
            for i in range(there_folder-2):
                chapter_dir = chapter_dir.parent
            # 修改点：获取章节级别的目录（而不是小章节）parent获取父级目录
            # chapter_dir = file_path.parent  # 获取章节目录

            # 检查路径是否存在
            if chapter_dir.exists():
                self.folder = chapter_dir.name[1:]  # 使用章节目录名称
            else:
                # 如果章节目录不存在，获取上一级文件夹
                self.folder = file_path.parent.name[1:]
                # print(f"⚠️ 警告: 未找到章节目录，使用小章节目录: {self.folder}")

            self.file = file_name
            # 跳过名称为"考前必备"的文档
            if "考前必备" in file_name:
                print(f"🚫 跳过文档: {full_name} (跳过规则)")
                continue

            # 检查文件名是否以指定前缀开头
            if self.document_prefix == None or file_name.startswith(self.document_prefix):
                print(f"🔍 找到目标文档: {full_name}")

                # 读取Word文档内容
                try:
                    doc = Document(file_path)
                    text = self.removeSpeaiclSymbol(doc)
                    output_path = f"D:\ePan\PyCharm 2024.1.2\pythonProject\StAi\项目\自动输入题库2\题库\\{file_name}.txt"
                    with open(output_path, 'w', encoding='utf-8') as txt_file:
                        for i in text:
                            txt_file.write(i + '\n')
                    print(f"💾 内容已保存到: {output_path}\n")
                    # 以下要开始解析题目了

                    # 进行类型判断
                    # self.hr.load_patterns(self.pattern_type_判断(self.file))
                    # 解析文件内容
                    self.analysisRowAttribute()
                    # 解析题目
                    topData = self.hr.analysisTopic()

                    # 调用回调时统一参数
                    try:
                        if self.callback:
                            self.callback(topData)  # 只传递一个参数
                            self.ThreadPause()
                    except Exception as e:
                        print(e)
                except Exception as e:
                    print(f"❌ 处理文档 {full_name} 时出错: {str(e)}")
                    print(traceback.format_exc())
            # 这里进行暂停文档
            # self.ThreadPause()
    def pattern_type_判断(self,file):
        if re.match("本章复习提升",file):
            return "本章复习提升"
        elif re.match("综合拔高练",file):
            return  "综合拔高练"
        elif re.match("专题强化练",file):
            return "专题强化练"
        else:
            return "章节类"

    def run(self,):
        self.analyze_folder_structure(self.root_path)

if __name__ == '__main__':
    root_path = r"C:\Users\韩宇\OneDrive\桌面\题"
    test = pdf(folder="第一章",document_prefix="听力")
    # test = pdf(folder="第四章", document_prefix="4.1.1")
    test.run()
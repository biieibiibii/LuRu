import time
import traceback
import re
from queue import Queue
import threading

class Controller:
    def __init__(self):
        self.command_queue = Queue()  # 线程安全的指令队列
        self.running = threading.Event()  # 运行状态标志
        self.stop_requested = threading.Event()  # 停止请求标志

class mdAnalysis:
    """解析txt文件，用法是将md文件改后缀，识别txt文件后，将内容处理，并发送到page类，进行录入内容的自动化操作"""
    def __init__(self,fileLocation=r'C:\Users\韩宇\OneDrive\桌面\full.txt',callback = None,zt = None):
        self.fileLocation = fileLocation
        self.elements = []  # 存储解析后的元素
        self.current_paragraph = []  # 当前正在构建的段落
        self.in_table = False  # 标记是否在表格中
        self._单元重点测试 = False
        self.table_content = []  # 存储表格内容
        self.新建小节 = ["单元目标导学", "教材内容全解", "单元重点归纳", "话题拓展阅读", "主题延伸写作", "单元重点测试","阶段自主测评","教材知识清单","听力材料切片"]
        self.zt = zt
        self.callback = callback
        self.pause_requested = threading.Event()  # 添加暂停事件

    def analysisRowAttribute(self):
        """
        循环行生成器内容
        :return:
        """
        """循环行生成器内容并解析不同类型元素"""
        try:
            with open(self.fileLocation, "r", encoding="utf-8") as f:
                for line in self.line_generator(f):
                    if not line:continue
                    stripped_line = line.strip()
                    if stripped_line == "# 单元重点测试答案":break
                    self.content(stripped_line)
                self.completion()
        except Exception as e:
            print(traceback.format_exc())

    def line_generator(self, file_handle):
        """行生成器，可以添加特殊处理逻辑"""
        for line in file_handle:
            yield line

    def content(self,stripped_line):
        """内容"""
        # 跳过单元测试
        if self._单元重点测试:
            if stripped_line.startswith("# 单元目标导学"):
                self._单元重点测试 = False
            else:
                return



        # 处理表格开始/结束
        if self.in_table:
            if stripped_line.endswith("</table>"):
                self.in_table = False
                self.inputData({"正文": "表格"})
            return

        # 检测元素类型
        if stripped_line.startswith("# "):
            self.finalize_paragraph()  # 结束前一个段落
            str = re.sub("^# ", "", stripped_line)

            for title in self.新建小节:
                if str.startswith(title):
                    if str == "单元重点测试" or str == "阶段自主测评":
                        self._单元重点测试 = True
                        return
                    self.inputData({"切片":str})
                    return
            if re.match("^爱国Unit|^爱国Recycle", str):
                self.inputData({"切片": str})
            self.inputData({"标题": str})

        elif stripped_line.startswith("![]"):
            self.finalize_paragraph()  # 结束前一个段落
            str = re.sub(r"!\[]", "", stripped_line)
            str = re.sub("/",r"\\",str)
            img = "C:\\Users\\韩宇\\MinerU\\小学教材全解五年级下册英语人教PEP版.pdf-64c92798-fdb1-4e3c-b487-ceecd14e3f9b\\"+re.sub("[()]","",str)
            self.inputData({"图片": img})
        elif stripped_line.startswith("<table>"):
            self.in_table = True
            if stripped_line.endswith("</table>"):
                self.in_table = False
                return
            self.finalize_paragraph()  # 结束前一个段落
            return

        else:
            # 普通文本行，添加到当前段落
            if stripped_line:
                self.current_paragraph.append(stripped_line)

    def completion(self,):
        """结束执行"""
        self.finalize_paragraph()
        if self.in_table:  # 处理未闭合的表格
            print("表格完成")

    def finalize_paragraph(self):
        """将当前段落添加到元素列表"""
        if self.current_paragraph:
            paragraph_text = "\n".join(self.current_paragraph)
            self.current_paragraph = []
            self.inputData({"正文":paragraph_text})

    def inputData(self,data):
        self.callback(data)
        self.ThreadPause()

    def ThreadPause(self):
        """
        暂停文档解析，等待下一次请求发出后在次解析
        :return:
        """
        self.zt()
        a = 0
        # print("进入暂停程序")
        while self.pause_requested.is_set():
            a += 1
            if a % 10 == 0:
                print("浏览器正在等待文档传入数据")
            time.sleep(1)

    def pause(self):
        """暂停解析,is_set()为Ture时,为 暂停 状态"""
        self.pause_requested.set()
        # print("暂停请求已发送")

    def resume(self):
        """继续解析,is_set()为False时,为 运行 状态"""
        self.pause_requested.clear()
        # print("继续解析请求已发送")


    def run(self):
        """执行解析并打印结果"""
        self.analysisRowAttribute()

if __name__ == "__main__":
    a = mdAnalysis()
    a.run()

import traceback
from queue import Queue
import threading
from StAi.项目.自动输入题库2.page import pageJZT
from pdf识图获取 import pdf
from mdAnalysis import mdAnalysis


class Controller:
    def __init__(self):
        self.command_queue = Queue()  # 线程安全的指令队列
        self.running = threading.Event()  # 运行状态标志
        self.stop_requested = threading.Event()  # 停止请求标志

class pageButtonAchieve:
    """浏览器类按钮实现"""
    def __init__(self,root):
        self.root = root
        self.file_data = None
        self.auto_mode = False  # 自动化模式标志
        self.auto_mdFile = False # 自动解析md文件标志
        self.fillButt = None  # 新增：保存文档处理实例的引用
        self.mdButt = None
        self.fill_md = None


    def 手动录入题目(self):
        """修改click参数，使其停止自动录入，全面开启手动录入"""
        # 这里需要启动关于手动录题的相关按钮
        if hasattr(self, 'page') and self.page: # hasattr()判断一个对象是否具有指定属性
            self.page.click.手动录入 = True
            print("手动录入题目")

    def 自动录入题目(self):
        # 自动处理题目暂停/执行请求
        self.auto_mode = True  # 开启自动化模式

        # 启动文档解析线程
        if self.fillButt and not hasattr(self.fillButt, 'file_thread'):
            self.start_file_parsing()
        # 自动处理文档解析请求

    def 自动解析md文件(self):
        self.auto_mdFile = True  # 开启自动化模式

        # 启动md解析线程
        if self.mdButt and not hasattr(self.mdButt, 'md_thread'):
            self.start_md_parsing()


    def start_file_parsing(self):
        """启动文档解析线程"""
        self.file_thread = threading.Thread(
            target=self.fillButt.run_file_in_thread,
            daemon=True
        )
        self.file_thread.start()
        print("文档解析线程已启动")
        self.fill_md = "fill"

    def start_md_parsing(self):
        self.md_thread = threading.Thread(
            target=self.mdButt.run_md_in_thread,
            daemon=True
        )
        self.md_thread.start()
        print("md解析线程已启动")
        if hasattr(self, 'page') and self.page:
            self.page.mdAnalusis = True
            self.fill_md = "md"
            print("以修改page.mdAnalusis为True")


    def on_data_parsed(self, file_data):
        """文档解析完成回调"""
        if not self.auto_mode:
            return

        print(f"文档解析完成，准备传递数据")
        self.stop_browser(file_data)  # 传递数据给浏览器

    def md_data_parsed(self, file_data):
        """md解析完成回调"""
        if not self.auto_mdFile:
            return

        # print(f"md解析完成，准备传递数据")
        self.stop_browser(file_data)  # 传递数据给浏览器



    def stop_browser(self,file_data=None):
        """启动浏览器运行"""
        """继续文档解析"""
        if file_data is not None:
            self.file_data = file_data  # 接收传入的数据

        if hasattr(self, 'page') and self.page:
            if self.file_data is not None:
                self.page.file_data = self.file_data


    def run_browser_in_thread(self):
        """在新线程中运行浏览器的实际函数"""
        try:
            with pageJZT(clickCallback=self.click_callback) as self.page:
                self.page.run()
        except Exception as e:
            print("发生错误:", e)
            print(traceback.format_exc())
        finally:
            self.root.after(0, self.browser_stopped)

    def browser_stopped(self):
        """浏览器线程结束后的回调"""
        self.browser_running = False

    def click_callback(self,data = None):
        """click的回调函数，用于显示在小窗口上"""
        # print("进入浏览器回调函数")
        if "数据已录入完成" == data:
            # self.resume_file()
            if hasattr(self, 'dp') and self.dp:
                self.dp.pause_requested.clear()
                self.dp.resume()
            print("文档开始解析下一篇内容。")
            return

        if self.fill_md == 'fill':
            print("成功执行page的file回调函数，开始解析下一篇文档")
            self.fillButt.file_continueOrStop()
        if self.fill_md == 'md':
            # print("成功执行page的md回调函数,开始解析下一行")
            self.mdButt.md_continueOrStop()

class topicButtonAchieve:
    """题目类按钮实现"""
    def __init__(self,page):
        self.page = page
    def 判断题(self):
        if hasattr(self, 'page') and self.page:
            self.page.click._判断题 = True
            self.click_resume()
            print("1")

    def 解答题(self):
        if hasattr(self, 'page') and self.page:
            self.page.click._解答题 = True
            self.click_resume()
            print("2")

    def 中文作文(self):
        if hasattr(self, 'page') and self.page:
            self.page.click._中文作文 = True
            self.click_resume()
            print("3")

    def 英文作文(self):
        if hasattr(self, 'page') and self.page:
            self.page.click._英文作文 = True
            self.click_resume()
            print("4")

    def 下一题(self):
        if hasattr(self, 'page') and self.page:
            self.click_resume()
            print("3")

    def click_resume(self):
        """click的启动线程函数"""
        if hasattr(self, 'page') and self.page:
            self.page.click.resume()

class fileButtonAchieve:
    """文档类按钮实现"""

    def __init__(self):
        self.file_data = None   # 文档程序所传过来的对象
        self.file_state = False
        self.callback = None

    def get_file_data(self):
        """新增方法：获取分析完成的数据"""
        return self.file_data

    def run_file_in_thread(self):
        """在新线程中运行文档的实际函数"""
        try:
            self.dp = pdf(folder="",document_prefix="听力",callback=self.on_parse_complete,zt=self.file_continueOrStop)
            self.file_state = True
            self.dp.run()
        except Exception as e:
            print(f"{str(e)}")
            print(traceback.format_exc())

    def file_continueOrStop(self):
        if self.file_state:
            # 实现暂停
            print("------------实现暂停-----------------")
            self.dp.pause()
            # 改变数据
            self.file_state = False
        else:
            # 实现继续
            print("------------实现继续-----------------")
            self.dp.resume()
            # 改变数据
            self.file_state = True
        return self.file_state
    def on_parse_complete(self,data):
        """文档解析的回调函数，解析完成回调，用于传输数据"""
        self.file_data = data
        if self.callback:  # 使用self.callback属性
            self.callback(data)  # 调用注册的回调函数

    def 分析暂停继续(self):
        pass

class mdButtonAchieve:
    """txt文本解析"""
    def __init__(self,):
        self.data = None # 传过来的数据
        self.md_state = False
        self.callback = None

    def md_callback(self,data):
        self.data = data
        if self.callback:
            self.callback(data)

    def run_md_in_thread(self):
        """在新线程中运行文档的实际函数"""
        try:
            self.md = mdAnalysis(callback=self.md_callback , zt=self.md_continueOrStop)
            self.md_state = True
            self.md.run()
        except Exception as e:
            print(f"{str(e)}")
            print(traceback.format_exc())

    def md_continueOrStop(self):
        if self.md_state:
            # 实现暂停
            # print("------------实现暂停-----------------")
            self.md.pause()
            # 改变数据
            self.md_state = False
        else:
            # 实现继续
            # print("------------实现继续-----------------")
            self.md.resume()
            # 改变数据
            self.md_state = True
        return self.md_state




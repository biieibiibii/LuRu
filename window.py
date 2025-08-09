import tkinter as tk
from tkinter import ttk, scrolledtext
from buttonAchieve import pageButtonAchieve,topicButtonAchieve,fileButtonAchieve,mdButtonAchieve
from queue import Queue
import threading

class Controller:
    def __init__(self):
        self.command_queue = Queue()  # 线程安全的指令队列
        self.running = threading.Event()  # 运行状态标志
        self.stop_requested = threading.Event()  # 停止请求标志
class CustomWindow:
    def __init__(self, button_count=11 , root=None):
        self.root = root
        self.pageButt = pageButtonAchieve(root=root)
        self.fillButt = fileButtonAchieve()
        self.mdButt = mdButtonAchieve()
        # 设置双向关联
        self.pageButt.fillButt = self.fillButt
        self.fillButt.callback = self.pageButt.on_data_parsed  # 设置回调

        self.pageButt.mdButt = self.mdButt
        self.mdButt.callback = self.pageButt.md_data_parsed

        # self.topButt = topicButtonAchieve()
        self.root.title("可配置窗口")
        self.root.geometry("600x400")

        # 按钮配置字典（用户可自定义）
        self.buttons_config = {
            0: {"text": "数据传入浏览器", "command": self.transfer_data_to_browser},
            1: {"text": "文档分析", "command": self.start_file},
            2: {"text": "分析暂停/继续", "command": self.fillButt.file_continueOrStop},
            3: {"text": "手动录入题目", "command": self.pageButt.手动录入题目},
            4: {"text": "自动录入题目", "command": self.pageButt.自动录入题目},
            5: {"text": "判断题", "command": lambda: print("判断题功能尚未就绪")},
            6: {"text": "解答题", "command": lambda: print("解答题功能尚未就绪")},
            7: {"text": "中文作文", "command": lambda: print("中文作文功能尚未就绪")},
            8: {"text": "英文作文", "command": lambda: print("英文作文题功能尚未就绪")},
            9: {"text": "下一题", "command": lambda: print("下一题作文功能尚未就绪")},
            10: {"text": "自动解析md文件", "command":self.pageButt.自动解析md文件},
            12: {"text": "退出", "command": lambda: print("按钮10点击")},
        }


        # 创建布局框架
        self.top_frame = ttk.Frame(self.root)
        self.mid_frame = ttk.Frame(self.root)
        self.btn_frame = ttk.Frame(self.root)

        self.top_frame.pack(pady=10, fill='x', padx=10)
        self.mid_frame.pack(pady=10, fill='both', expand=True, padx=10)
        self.btn_frame.pack(pady=10, fill='x', padx=10)

        # 标题区域（可复制）
        ttk.Label(self.top_frame, text="标题:").pack(side='left')
        self.title_var = tk.StringVar(value="初始标题")
        self.title_entry = ttk.Entry(self.top_frame, textvariable=self.title_var,
                                     state='readonly', width=50)
        self.title_entry.pack(side='left', fill='x', expand=True)

        # 内容区域（可复制）
        ttk.Label(self.mid_frame, text="内容:").pack(anchor='nw')
        self.content_text = scrolledtext.ScrolledText(self.mid_frame, wrap=tk.WORD,
                                                      height=10, state='normal')
        self.content_text.pack(fill='both', expand=True)
        self.content_text.insert('1.0', "初始内容")
        self.content_text.config(state='disabled')  # 设为只读


        # 按钮区域
        self.buttons = []
        self._create_buttons(button_count)

        # 初始化方法
        self.start_browser()# 创建浏览器对象
        self.check_page_ready()

    def _create_buttons(self, button_count):
        # 创建按钮网格（每行最多5个）
        for widget in self.btn_frame.winfo_children():
            widget.destroy()

        self.buttons = []
        row, col = 0, 0
        for i in range(button_count):
            config = self.buttons_config.get(i, {"text": f"按钮{i + 1}", "command": None})
            btn = ttk.Button(
                self.btn_frame,
                text=config["text"],
                command=config["command"]
            )
            btn.grid(row=row, column=col, padx=5, pady=5)
            self.buttons.append(btn)

            col += 1
            if col >= 5:  # 每行5个按钮
                col = 0
                row += 1

    def disable_buttons(self, indices):
        """禁用指定索引的按钮"""
        for i in indices:
            if 0 <= i < len(self.buttons):
                self.buttons[i].config(state=tk.DISABLED)

    def enable_buttons(self, indices):
        """启用指定索引的按钮"""
        for i in indices:
            if 0 <= i < len(self.buttons):
                self.buttons[i].config(state=tk.NORMAL)

    def set_title(self, text):
        """设置标题文本"""
        self.title_entry.config(state='normal')
        self.title_var.set(text)
        self.title_entry.config(state='readonly')

    def set_content(self, text):
        """设置内容文本"""
        self.content_text.config(state='normal')
        self.content_text.delete('1.0', tk.END)
        self.content_text.insert('1.0', text)
        self.content_text.config(state='disabled')

    def check_page_ready(self):
        """定期检查page是否就绪"""
        if hasattr(self.pageButt, 'page') and self.pageButt.page:
            # page已创建，初始化topicButtonAchieve
            self.topButt = topicButtonAchieve(self.pageButt.page)
            self.bind_topic_buttons()
            # self.enable_topic_buttons()
        else:
            # 继续检查
            self.root.after(500, self.check_page_ready)

    def bind_topic_buttons(self):
        """绑定题目按钮的实际功能"""
        if not self.topButt:
            return

        self.buttons[5].config(command=self.topButt.判断题)
        self.buttons[6].config(command=self.topButt.解答题)
        self.buttons[7].config(command=self.topButt.中文作文)
        self.buttons[8].config(command=self.topButt.英文作文)
        self.buttons[9].config(command=self.topButt.下一题)

    def start_browser(self):
        # 创建并启动新线程
        self.browser_thread = threading.Thread(
            target=self.pageButt.run_browser_in_thread,
            daemon=True  # 设置为守护线程，主程序退出时自动结束
        )
        self.browser_thread.start()  # 表示已经启用线程，只能调用一次

        # 新增方法：处理数据传递

    def transfer_data_to_browser(self):
        """获取文档数据并传递给浏览器"""
        # 1. 获取文档分析数据
        file_data = self.fillButt.get_file_data()

        if file_data is None:
            print("没有可用的文档分析数据！")
            self.set_content("错误：请先进行文档分析获取数据")
            return

        print(f"正在将文档数据传递给浏览器: {type(file_data)}")

        # 2. 传递数据给pageButtonAchieve
        self.pageButt.stop_browser(file_data)
        # 3. 更新UI状态
        self.set_content("文档数据已成功传入浏览器，开始自动化录入...")


    def start_file(self):
        # 创建并启动新线程
        self.file_thread = threading.Thread(
            target=self.fillButt.run_file_in_thread,
            daemon=True  # 设置为守护线程，主程序退出时自动结束
        )
        self.file_running = True
        self.file_thread.start()  # 表示已经启用线程，只能调用一次
        # 添加 绑定分析继续/暂停的按钮实际程序

    def run(self):
        self.root.mainloop()


# 示例使用
if __name__ == "__main__":
    root = tk.Tk()
    window = CustomWindow(root=root)
    window.run()